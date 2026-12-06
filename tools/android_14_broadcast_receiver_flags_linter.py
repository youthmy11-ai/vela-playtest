#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_14_broadcast_receiver_flags_linter.py — Android 14+ Dynamic BroadcastReceiver Export Flag Linter (MIT)
Prevents runtime SecurityException on API 34+ ("One of RECEIVER_EXPORTED or RECEIVER_NOT_EXPORTED should be specified")
by statically auditing Java/Kotlin registerReceiver(...) calls.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
from pathlib import Path

REGISTER_CALL_RE = re.compile(r"\bregisterReceiver\s*\(([^;]+?)\)", re.DOTALL)
SAFE_FLAGS = ("RECEIVER_NOT_EXPORTED", "RECEIVER_EXPORTED")


def lint_receiver_registrations(code: str) -> dict:
    violations = []
    safe_calls = 0
    for m in REGISTER_CALL_RE.finditer(code):
        args_blob = m.group(1)
        line_no = code.count("\n", 0, m.start()) + 1
        if any(flag in args_blob for flag in SAFE_FLAGS):
            safe_calls += 1
        else:
            violations.append({
                "line": line_no,
                "call_excerpt": " ".join(args_blob.split())[:120],
                "fix": "Pass Context.RECEIVER_NOT_EXPORTED or ContextCompat.RECEIVER_NOT_EXPORTED for Android 14+ (API 34+).",
            })
    return {
        "ok": len(violations) == 0,
        "safe_registrations": safe_calls,
        "unflagged_violations": violations,
    }


def run_self_test() -> int:
    bad = 'context.registerReceiver(myReceiver, new IntentFilter("com.example.PING"));'
    good = 'ContextCompat.registerReceiver(ctx, myReceiver, filter, ContextCompat.RECEIVER_NOT_EXPORTED);'
    r_bad = lint_receiver_registrations(bad)
    r_good = lint_receiver_registrations(good)
    assert not r_bad["ok"] and len(r_bad["unflagged_violations"]) == 1, r_bad
    assert r_good["ok"] and r_good["safe_registrations"] == 1, r_good
    print("SELF_TEST_OK", json.dumps({"cli": 52, "receiver_flags_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint Java/Kotlin dynamic registerReceiver() calls for Android 14+ flags.")
    ap.add_argument("--file", type=Path, help="Java or Kotlin source file")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.file:
        ap.print_help()
        return 0
    rep = lint_receiver_registrations(args.file.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
