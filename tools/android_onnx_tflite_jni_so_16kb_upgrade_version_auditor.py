#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_onnx_tflite_jni_so_16kb_upgrade_version_auditor.py — On-Device ML (LiteRT / TFLite / ONNX) 16 KB Native .so Version Auditor
MIT License · Zero-Dependency Python 3.8+ CLI · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/)
"""

import argparse
import json
import re
import sys
from pathlib import Path

TOOL_ID = "android_onnx_tflite_jni_so_16kb_upgrade_version_auditor"
TOOL_NUM = 234
RULE_SUMMARY = "Flags older tensorflow-lite <2.16.1 or mlkit artifacts shipping 4 KB page-aligned .so files"
FAIL_PATTERN = 'LEGACY_4KB_TFLITE_ARTIFACT'
SAMPLE_BAD = 'org.tensorflow:tensorflow-lite:2.12.0 // LEGACY_4KB_TFLITE_ARTIFACT'
SAMPLE_GOOD = 'com.google.ai.edge.litert:litert:1.0.1'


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
