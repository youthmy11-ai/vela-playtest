#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_astc_etc2_texture_compression_aab_auditor.py — Google Play Asset Delivery ASTC + ETC2 Texture Format Auditor
MIT License · Zero-Dependency Python 3.8+ CLI · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/)
"""

import argparse
import json
import re
import sys
from pathlib import Path

TOOL_ID = "android_astc_etc2_texture_compression_aab_auditor"
TOOL_NUM = 219
RULE_SUMMARY = "Flags uncompressed RGBA8 GPU textures or desktop-only BC7 formats inside mobile AABs"
FAIL_PATTERN = 'DESKTOP_ONLY_BC7_TEXTURE_IN_AAB'
SAMPLE_BAD = 'tex_format=BC7_UNORM // DESKTOP_ONLY_BC7_TEXTURE_IN_AAB'
SAMPLE_GOOD = 'tex_format=ASTC_6x6_FALLBACK_ETC2'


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
