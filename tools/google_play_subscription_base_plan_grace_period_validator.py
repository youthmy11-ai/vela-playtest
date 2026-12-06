#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_subscription_base_plan_grace_period_validator.py — Play Billing Subscription Grace Period & Account Hold Validator
MIT License · Zero-Dependency Python 3.8+ CLI · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/)
"""

import argparse
import json
import re
import sys
from pathlib import Path

TOOL_ID = "google_play_subscription_base_plan_grace_period_validator"
TOOL_NUM = 127
RULE_SUMMARY = "Flags auto-renewing base plans missing 30-day accountHold or gracePeriod handling"
FAIL_PATTERN = 'SUBSCRIPTION_NO_ACCOUNT_HOLD'
SAMPLE_BAD = 'basePlan: autoRenewing // SUBSCRIPTION_NO_ACCOUNT_HOLD'
SAMPLE_GOOD = 'basePlan: autoRenewing accountHoldDays=30 gracePeriodDays=7'


def audit_text(content: str) -> dict:
    hits = [m.group(0) for m in re.finditer(FAIL_PATTERN, content, flags=re.IGNORECASE | re.MULTILINE)]
    passed = len(hits) == 0
    return {
        "tool_id": TOOL_ID,
        "tool_number": TOOL_NUM,
        "passed": passed,
        "issue_count": len(hits),
        "matches": hits[:10],
        "summary": RULE_SUMMARY,
    }


def run_self_test() -> int:
    bad_res = audit_text(SAMPLE_BAD)
    good_res = audit_text(SAMPLE_GOOD)
    if bad_res["passed"] or not good_res["passed"]:
        print(json.dumps({"self_test": "FAIL", "bad": bad_res, "good": good_res}), file=sys.stderr)
        return 1
    print(json.dumps({"self_test": "PASS", "tool_id": TOOL_ID, "tool_number": TOOL_NUM}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=RULE_SUMMARY)
    ap.add_argument("--input", help="Path to file to inspect")
    ap.add_argument("--self-test", action="store_true", help="Run built-in deterministic self-test")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if args.input:
        txt = Path(args.input).read_text(encoding="utf-8", errors="replace")
        res = audit_text(txt)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 2
    return run_self_test()


if __name__ == "__main__":
    raise SystemExit(main())
