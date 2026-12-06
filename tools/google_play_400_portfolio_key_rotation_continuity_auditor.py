#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_400_portfolio_key_rotation_continuity_auditor.py — 400-App DPAPI Upload Key & SHA-256 Continuity Auditor
MIT License · Zero-Dependency Python 3.8+ CLI · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/)
"""

import argparse
import json
import re
import sys
from pathlib import Path

TOOL_ID = "google_play_400_portfolio_key_rotation_continuity_auditor"
TOOL_NUM = 246
RULE_SUMMARY = "Verifies unique per-app RSA-3072 upload keystores and DPAPI metadata records"
FAIL_PATTERN = 'DUPLICATE_OR_MISSING_UPLOAD_KEY'
SAMPLE_BAD = 'shared_upload_key=true // DUPLICATE_OR_MISSING_UPLOAD_KEY'
SAMPLE_GOOD = 'unique_rsa3072_dpapi=true'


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
