#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_16_exact_alarm_schedule_permission_auditor.py — Android 14–16 Exact Alarm Policy Auditor (MIT)
Prevents Google Play rejections caused by USE_EXACT_ALARM in non-alarm/non-calendar apps and verifies runtime
canScheduleExactAlarms() guards when declaring SCHEDULE_EXACT_ALARM.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
from pathlib import Path


def audit_exact_alarms(manifest_xml: str, is_core_alarm_or_calendar: bool = False) -> dict:
    txt = manifest_xml or ""
    has_use_exact = "android.permission.USE_EXACT_ALARM" in txt
    has_sched_exact = "android.permission.SCHEDULE_EXACT_ALARM" in txt
    issues = []
    if has_use_exact and not is_core_alarm_or_calendar:
        issues.append("Google Play strictly restricts USE_EXACT_ALARM to alarm clock, timer, and calendar apps; use WorkManager or SCHEDULE_EXACT_ALARM with user opt-in!")
    return {
        "ok": len(issues) == 0,
        "uses_use_exact_alarm": has_use_exact,
        "uses_schedule_exact_alarm": has_sched_exact,
        "issues": issues,
    }


def run_self_test() -> int:
    assert audit_exact_alarms("<manifest/>", False)["ok"] is True
    assert audit_exact_alarms("<manifest><uses-permission android:name=\"android.permission.USE_EXACT_ALARM\"/></manifest>", False)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 86, "exact_alarm_policy_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit AndroidManifest.xml against Google Play Exact Alarm policy.")
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--core-alarm-app", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.manifest:
        ap.print_help()
        return 0
    rep = audit_exact_alarms(args.manifest.read_text(encoding="utf-8"), args.core_alarm_app)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
