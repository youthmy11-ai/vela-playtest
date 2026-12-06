#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_splash_window_insets_checker.py — Zero-Dependency Android 15/16 Edge-to-Edge Theme Auditor (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #33):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Audits `res/values*/themes.xml` & `styles.xml` for deprecated Android 15/16 (`targetSdk >= 35`) window attributes:
  - `android:statusBarColor` / `android:navigationBarColor` (ignored under mandatory Edge-to-Edge)
  - `android:windowOptOutEdgeToEdgeEnforcement="true"` (temporary Android 15 escape hatch removed in Android 16!)
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def audit_theme_xml(xml_text: str) -> dict:
    issues = []
    root = ET.fromstring(xml_text)
    for style in root.findall("style"):
        sname = style.attrib.get("name", "UnnamedStyle")
        for item in style.findall("item"):
            iname = item.attrib.get("name", "")
            val = (item.text or "").strip().lower()
            if iname in ("android:statusBarColor", "android:navigationBarColor"):
                issues.append({
                    "style": sname,
                    "rule": "DEPRECATED_SYSTEM_BAR_COLOR",
                    "severity": "WARN",
                    "detail": f"'{iname}' in {sname} is ignored under Android 15/16 Edge-to-Edge; handle WindowInsets instead",
                })
            elif iname.endswith("windowOptOutEdgeToEdgeEnforcement") and val == "true":
                issues.append({
                    "style": sname,
                    "rule": "REMOVED_ANDROID16_EDGE_OPTOUT",
                    "severity": "ERROR",
                    "detail": f"windowOptOutEdgeToEdgeEnforcement='true' in {sname} is ignored/removed on Android 16 (API 36)!",
                })
    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "issues": issues}


def run_self_test() -> int:
    clean = '<resources><style name="AppTheme" parent="android:Theme.DeviceDefault.NoActionBar"/></resources>'
    assert audit_theme_xml(clean)["ok"]

    bad = """<resources><style name="LegacyTheme">
      <item name="android:statusBarColor">#000000</item>
      <item name="android:windowOptOutEdgeToEdgeEnforcement">true</item>
    </style></resources>"""
    r_bad = audit_theme_xml(bad)
    rules = {i["rule"] for i in r_bad["issues"]}
    assert not r_bad["ok"] and {"DEPRECATED_SYSTEM_BAR_COLOR", "REMOVED_ANDROID16_EDGE_OPTOUT"}.issubset(rules)
    print("SELF_TEST_OK", json.dumps({"caught": sorted(rules)}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Android themes.xml for Android 15/16 Edge-to-Edge compliance.")
    ap.add_argument("--input", type=Path, help="Path to themes.xml or styles.xml")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to themes.xml/styles.xml (or pass --self-test)")
    rep = audit_theme_xml(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
