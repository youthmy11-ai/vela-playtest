#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_16_health_connect_granular_permissions_auditor.py — Android 14–16 Health Connect Policy Auditor (MIT)
Audits AndroidManifest.xml using android.permission.health.* for mandatory ACTION_SHOW_PERMISSIONS_RATIONALE
and VIEW_PERMISSION_USAGE activity intent-filters required by Google Play Health Connect policy.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
from pathlib import Path


def audit_health_connect_manifest(manifest_xml: str) -> dict:
    txt = manifest_xml or ""
    uses_health = "android.permission.health." in txt
    has_rationale = "androidx.health.ACTION_SHOW_PERMISSIONS_RATIONALE" in txt
    has_usage = "android.intent.action.VIEW_PERMISSION_USAGE" in txt
    ok = (not uses_health) or (has_rationale and has_usage)
    return {
        "ok": ok,
        "uses_health_connect": uses_health,
        "has_rationale_intent": has_rationale,
        "has_view_permission_usage": has_usage,
    }


def run_self_test() -> int:
    assert audit_health_connect_manifest("<manifest/>")["ok"] is True
    bad = '<manifest><uses-permission android:name="android.permission.health.READ_STEPS"/></manifest>'
    assert audit_health_connect_manifest(bad)["ok"] is False
    good = (
        '<manifest><uses-permission android:name="android.permission.health.READ_STEPS"/>'
        '<application><activity><intent-filter><action android:name="androidx.health.ACTION_SHOW_PERMISSIONS_RATIONALE"/></intent-filter></activity>'
        '<activity-alias><intent-filter><action android:name="android.intent.action.VIEW_PERMISSION_USAGE"/></intent-filter></activity-alias></application></manifest>'
    )
    assert audit_health_connect_manifest(good)["ok"] is True
    print("SELF_TEST_OK", json.dumps({"cli": 71, "health_connect_manifest_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit AndroidManifest.xml for Play Health Connect rationale intent-filters.")
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.manifest:
        ap.print_help()
        return 0
    rep = audit_health_connect_manifest(args.manifest.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
