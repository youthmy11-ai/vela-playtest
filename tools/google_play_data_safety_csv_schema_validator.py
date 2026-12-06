#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_data_safety_csv_schema_validator.py — Play Console Data Safety Bulk-Import CSV Validator (MIT)
Validates Google Play Console Data Safety CSV files before upload: checks mandatory PSL_DATA_COLLECTION_COLLECTS_PERSONAL_DATA
boolean headers and ensures no contradictory answers when 'FALSE' is declared for root collection.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/data-safety-wizard.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import csv
import io
import json
import sys
from pathlib import Path


def validate_data_safety_csv(csv_text: str) -> dict:
    reader = csv.DictReader(io.StringIO(csv_text.strip()))
    rows = {r.get("Question ID", "").strip(): r.get("Response Value", "").strip().upper() for r in reader if r.get("Question ID")}
    root_q = "PSL_DATA_COLLECTION_COLLECTS_PERSONAL_DATA"
    issues = []
    if root_q not in rows:
        issues.append(f"Missing mandatory root Question ID: {root_q}")
    elif rows[root_q] not in {"TRUE", "FALSE"}:
        issues.append(f"{root_q} must be TRUE or FALSE, found '{rows[root_q]}'")
    elif rows[root_q] == "FALSE":
        for k, v in rows.items():
            if k != root_q and k.startswith("PSL_DATA_TYPES_") and v == "TRUE":
                issues.append(f"Contradiction: root collection is FALSE, but {k}=TRUE.")
    return {"ok": len(issues) == 0, "questions_parsed": len(rows), "issues": issues}


def run_self_test() -> int:
    good = "Question ID,Response Value\nPSL_DATA_COLLECTION_COLLECTS_PERSONAL_DATA,FALSE\n"
    bad = "Question ID,Response Value\nPSL_DATA_COLLECTION_COLLECTS_PERSONAL_DATA,FALSE\nPSL_DATA_TYPES_LOCATION,TRUE\n"
    assert validate_data_safety_csv(good)["ok"] is True
    assert validate_data_safety_csv(bad)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 82, "data_safety_csv_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate Google Play Console Data Safety CSV export.")
    ap.add_argument("--csv", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.csv:
        ap.print_help()
        return 0
    rep = validate_data_safety_csv(args.csv.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
