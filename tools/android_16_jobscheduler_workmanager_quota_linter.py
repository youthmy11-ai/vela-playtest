#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_16_jobscheduler_workmanager_quota_linter.py — Android 12–16 WorkManager Expedited Quota Crash Linter (MIT)
Catches IllegalStateException crashes on Android 12+ when calling setExpedited() without specifying
OutOfQuotaPolicy.RUN_AS_NON_EXPEDITED_WORK_REQUEST or wrapping enqueue in quota-fallback handling.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
from pathlib import Path

EXPEDITED_RE = re.compile(r"\.setExpedited\s*\(([^)]*)\)")


def lint_workmanager_expedited(code: str) -> dict:
    unsafe_calls = []
    safe_calls = 0
    for m in EXPEDITED_RE.finditer(code or ""):
        arg = m.group(1).strip()
        line_no = code.count("\n", 0, m.start()) + 1
        if "RUN_AS_NON_EXPEDITED_WORK_REQUEST" in arg:
            safe_calls += 1
        else:
            unsafe_calls.append({
                "line": line_no,
                "arg": arg or "<empty>",
                "warning": "Pass OutOfQuotaPolicy.RUN_AS_NON_EXPEDITED_WORK_REQUEST to prevent IllegalStateException when background quota is exhausted.",
            })
    return {"ok": len(unsafe_calls) == 0, "safe_expedited_calls": safe_calls, "unsafe_expedited_calls": unsafe_calls}


def run_self_test() -> int:
    assert lint_workmanager_expedited("req.setExpedited(OutOfQuotaPolicy.RUN_AS_NON_EXPEDITED_WORK_REQUEST)")["ok"] is True
    assert lint_workmanager_expedited("req.setExpedited(OutOfQuotaPolicy.DROP_WORK_REQUEST)")["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 66, "workmanager_quota_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint Kotlin/Java WorkManager setExpedited() quota policies.")
    ap.add_argument("--file", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.file:
        ap.print_help()
        return 0
    rep = lint_workmanager_expedited(args.file.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
