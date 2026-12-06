#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_16_notification_trampoline_restriction_linter.py — Android 12–16 Notification Trampoline Block Linter (MIT)
Detects notification tap actions wired to PendingIntent.getBroadcast() / PendingIntent.getService() that launch an Activity
indirectly—silently blocked by Android 12+ Notification Trampoline restrictions!
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
from pathlib import Path


def lint_notification_trampolines(code: str) -> dict:
    txt = code or ""
    sets_content = "setContentIntent(" in txt
    indirect_pi = "PendingIntent.getBroadcast(" in txt or "PendingIntent.getService(" in txt
    trampoline_risk = sets_content and indirect_pi
    return {
        "ok": not trampoline_risk,
        "trampoline_risk_detected": trampoline_risk,
        "advice": (
            "Safe PendingIntent.getActivity() notification tap target."
            if not trampoline_risk
            else "Android 12+ blocks starting Activities from BroadcastReceiver/Service notification taps; wire setContentIntent directly to PendingIntent.getActivity()!"
        ),
    }


def run_self_test() -> int:
    assert lint_notification_trampolines("builder.setContentIntent(PendingIntent.getActivity(ctx, 0, i, FLAG_IMMUTABLE));")["ok"] is True
    assert lint_notification_trampolines("builder.setContentIntent(PendingIntent.getBroadcast(ctx, 0, i, FLAG_IMMUTABLE));")["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 76, "notification_trampoline_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint Android notification code for Android 12+ trampoline blocks.")
    ap.add_argument("--file", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.file:
        ap.print_help()
        return 0
    rep = lint_notification_trampolines(args.file.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
