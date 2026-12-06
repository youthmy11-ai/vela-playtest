#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_16_large_screen_orientation_resizability_auditor.py — Android 16 Large-Screen Adaptive Layout Auditor (MIT)
Audits AndroidManifest.xml for fixed portrait/landscape screenOrientation locks and resizeableActivity="false"
that Android 16 (API 36) overrides on foldables, tablets, and ChromeOS (sw >= 600dp).
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
RESTRICTED_ORIENTATIONS = {
    "portrait", "reversePortrait", "sensorPortrait", "userPortrait",
    "landscape", "reverseLandscape", "sensorLandscape", "userLandscape",
}


def audit_large_screen_manifest(manifest_xml: str) -> dict:
    root = ET.fromstring(manifest_xml)
    app = root.find("application")
    issues = []
    locked_activities = []

    if app is not None:
        if app.attrib.get(f"{ANDROID_NS}resizeableActivity") == "false":
            issues.append('<application android:resizeableActivity="false"> is ignored on Android 16 sw>=600dp displays.')
        for act in app.findall("activity"):
            name = act.attrib.get(f"{ANDROID_NS}name", "<unnamed>")
            orient = act.attrib.get(f"{ANDROID_NS}screenOrientation")
            resiz = act.attrib.get(f"{ANDROID_NS}resizeableActivity")
            if orient in RESTRICTED_ORIENTATIONS:
                locked_activities.append({"activity": name, "screenOrientation": orient})
                issues.append(f'Activity {name} locks screenOrientation="{orient}" (overridden on Android 16 tablets/foldables).')
            if resiz == "false":
                issues.append(f'Activity {name} sets resizeableActivity="false" (overridden on Android 16 large screens).')

    return {
        "ok": len(issues) == 0,
        "locked_activities": locked_activities,
        "issues": issues,
    }


def run_self_test() -> int:
    adaptive = (
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android">'
        '<application><activity android:name=".MainActivity" android:exported="true"/></application></manifest>'
    )
    assert audit_large_screen_manifest(adaptive)["ok"] is True

    locked = (
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android">'
        '<application android:resizeableActivity="false">'
        '<activity android:name=".GameAct" android:screenOrientation="portrait"/>'
        '</application></manifest>'
    )
    r_bad = audit_large_screen_manifest(locked)
    assert not r_bad["ok"] and len(r_bad["issues"]) == 2, r_bad
    print("SELF_TEST_OK", json.dumps({"cli": 56, "android16_large_screen_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit AndroidManifest.xml for Android 16 foldable/tablet adaptive readiness.")
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.manifest:
        ap.print_help()
        return 0
    rep = audit_large_screen_manifest(args.manifest.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
