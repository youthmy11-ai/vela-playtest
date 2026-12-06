#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_data_safety_csv_validator.py — Google Play Console Data Safety CSV Consistency Validator (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #38):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Validates Google Play Console Data Safety CSV exports/templates:
  - Ensures `PSL_DATA_COLLECTION_COLLECTS_PERSONAL_DATA` matches whether any `PSL_DATA_TYPES_*` rows are `TRUE`.
  - Flags collected data types missing encryption-in-transit (`PSL_SECURITY_PRACTICES_ENCRYPTED_IN_TRANSIT`) declaration.
"""

import argparse
import csv
import io
import json
import sys
from pathlib import Path


def validate_data_safety_csv(csv_text: str) -> dict:
    issues = []
    answers = {}
    reader = csv.reader(io.StringIO(csv_text))
    for row_idx, row in enumerate(reader, start=1):
        if not row or row[0].startswith("#") or row[0] == "Question ID":
            continue
        qid = row[0].strip()
        val = (row[-1] if len(row) >= 2 else "").strip().upper()
        answers[qid] = val

    collects_flag = answers.get("PSL_DATA_COLLECTION_COLLECTS_PERSONAL_DATA")
    active_types = [k for k, v in answers.items() if k.startswith("PSL_DATA_TYPES_") and v == "TRUE"]

    if collects_flag == "FALSE" and active_types:
        issues.append({
            "rule": "CONTRADICTORY_NO_COLLECTION_WITH_DATA_TYPES",
            "severity": "ERROR",
            "detail": f"Collects personal data is FALSE, yet {len(active_types)} data types are marked TRUE: {active_types[:3]}",
        })
    if collects_flag == "TRUE" and not active_types:
        issues.append({
            "rule": "COLLECTS_TRUE_WITHOUT_DECLARED_TYPES",
            "severity": "ERROR",
            "detail": "Collects personal data is TRUE, but zero PSL_DATA_TYPES_* entries are marked TRUE.",
        })
    if collects_flag == "TRUE" and "PSL_SECURITY_PRACTICES_ENCRYPTED_IN_TRANSIT" not in answers:
        issues.append({
            "rule": "MISSING_TRANSIT_ENCRYPTION_ANSWER",
            "severity": "ERROR",
            "detail": "Apps collecting data must explicitly answer PSL_SECURITY_PRACTICES_ENCRYPTED_IN_TRANSIT.",
        })

    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "questions_parsed": len(answers), "active_data_types": len(active_types), "issues": issues}


def run_self_test() -> int:
    air_gapped_csv = "Question ID,Response Value\nPSL_DATA_COLLECTION_COLLECTS_PERSONAL_DATA,FALSE\n"
    assert validate_data_safety_csv(air_gapped_csv)["ok"]

    contradictory = (
        "Question ID,Response Value\n"
        "PSL_DATA_COLLECTION_COLLECTS_PERSONAL_DATA,FALSE\n"
        "PSL_DATA_TYPES_LOCATION_APPROX_LOCATION,TRUE\n"
    )
    r_bad = validate_data_safety_csv(contradictory)
    assert not r_bad["ok"] and r_bad["issues"][0]["rule"] == "CONTRADICTORY_NO_COLLECTION_WITH_DATA_TYPES"
    print("SELF_TEST_OK", json.dumps({"caught": r_bad["issues"][0]["rule"]}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate Google Play Console Data Safety CSV consistency.")
    ap.add_argument("--input", type=Path, help="Path to Play Console data_safety.csv")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to CSV file (or pass --self-test)")
    rep = validate_data_safety_csv(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
