#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_app_ads_txt_iab_validator.py — IAB Tech Lab `app-ads.txt` Specification Validator for AdMob & Play Store (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #42):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
from pathlib import Path

DOMAIN_RE = re.compile(r"^[a-z0-9.-]+\.[a-z]{2,}$")


def validate_app_ads_txt(text: str) -> dict:
    issues = []
    seen = set()
    records = 0
    for idx, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line or "=" in line:
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) not in (3, 4):
            issues.append({"line": idx, "rule": "INVALID_FIELD_COUNT", "severity": "ERROR", "detail": f"Expected 3 or 4 comma-separated fields, got {len(parts)}."})
            continue
        dom, pub_id, rel = parts[0].lower(), parts[1], parts[2].upper()
        if not DOMAIN_RE.match(dom):
            issues.append({"line": idx, "rule": "INVALID_AD_DOMAIN", "severity": "ERROR", "detail": f"Invalid ad system domain '{dom}'."})
        if rel not in {"DIRECT", "RESELLER"}:
            issues.append({"line": idx, "rule": "INVALID_RELATIONSHIP", "severity": "ERROR", "detail": f"Relationship must be DIRECT or RESELLER, got '{rel}'."})
        key = (dom, pub_id, rel)
        if key in seen:
            issues.append({"line": idx, "rule": "DUPLICATE_RECORD", "severity": "WARNING", "detail": f"Duplicate app-ads.txt entry {key}."})
        seen.add(key)
        records += 1
    ok = records > 0 and not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "records": records, "issues": issues}


def run_self_test() -> int:
    good = "google.com, pub-6777854913199706, DIRECT, f08c47fec0942fa0\n"
    assert validate_app_ads_txt(good)["ok"]
    bad = "google.com, pub-123, PARTNER\n"
    assert not validate_app_ads_txt(bad)["ok"]
    print("SELF_TEST_OK", json.dumps({"cli": 42, "iab_spec": "1.0.3"}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate IAB Tech Lab app-ads.txt files.")
    ap.add_argument("--input", type=Path, help="Path to app-ads.txt")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to app-ads.txt (or pass --self-test)")
    rep = validate_app_ads_txt(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
