#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_permission_foreground_location_policy_linter.py — Android 12+ Coarse/Fine & Play Background Location Policy Auditor (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #46):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


def audit_location_permissions(xml_text: str, allow_background_location: bool = False) -> dict:
    issues = []
    root = ET.fromstring(xml_text)
    perms = {el.attrib.get(ANDROID_NS + "name", "") for el in root.findall("uses-permission")}

    has_fine = "android.permission.ACCESS_FINE_LOCATION" in perms
    has_coarse = "android.permission.ACCESS_COARSE_LOCATION" in perms
    has_bg = "android.permission.ACCESS_BACKGROUND_LOCATION" in perms

    if has_fine and not has_coarse:
        issues.append({
            "rule": "FINE_WITHOUT_COARSE_ANDROID12",
            "severity": "ERROR",
            "detail": "Android 12+ throws SecurityException if ACCESS_FINE_LOCATION is requested without ACCESS_COARSE_LOCATION in AndroidManifest.xml.",
        })
    if has_bg and not allow_background_location:
        issues.append({
            "rule": "PLAY_RESTRICTED_BACKGROUND_LOCATION",
            "severity": "ERROR",
            "detail": "ACCESS_BACKGROUND_LOCATION triggers Google Play Location Policy rejection without Prominent Disclosure & video review approval.",
        })
    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "permissions_found": sorted(p for p in perms if "LOCATION" in p), "issues": issues}


def run_self_test() -> int:
    good = """<manifest xmlns:android="http://schemas.android.com/apk/res/android">
      <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION"/>
      <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>
      <application/>
    </manifest>"""
    assert audit_location_permissions(good)["ok"]

    bad = """<manifest xmlns:android="http://schemas.android.com/apk/res/android">
      <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>
      <uses-permission android:name="android.permission.ACCESS_BACKGROUND_LOCATION"/>
      <application/>
    </manifest>"""
    r_bad = audit_location_permissions(bad)
    assert not r_bad["ok"] and len(r_bad["issues"]) == 2
    print("SELF_TEST_OK", json.dumps({"cli": 46, "caught": 2}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit AndroidManifest.xml location permissions for Android 12+ & Play Policy.")
    ap.add_argument("--input", type=Path, help="Path to AndroidManifest.xml")
    ap.add_argument("--allow-background", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to AndroidManifest.xml (or pass --self-test)")
    rep = audit_location_permissions(args.input.read_text(encoding="utf-8"), allow_background_location=args.allow_background)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
