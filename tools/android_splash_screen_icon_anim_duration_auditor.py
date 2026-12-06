#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_splash_screen_icon_anim_duration_auditor.py — Android 12–16 Core SplashScreen Theme Auditor (MIT)
Audits res/values/themes.xml Theme.SplashScreen definitions: verifies postSplashScreenTheme handoff and ensures
windowSplashScreenAnimationDuration <= 1000ms per Android Core SplashScreen guidelines.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def audit_splashscreen_theme(themes_xml: str) -> dict:
    root = ET.fromstring(themes_xml)
    issues = []
    splash_styles = 0
    for style in root.findall("style"):
        parent = style.attrib.get("parent", "")
        if "SplashScreen" not in parent and "Splash" not in style.attrib.get("name", ""):
            continue
        splash_styles += 1
        items = {it.attrib.get("name", ""): (it.text or "").strip() for it in style.findall("item")}
        if "postSplashScreenTheme" not in items and "android:windowSplashScreenAnimatedIcon" not in items:
            issues.append(f"Style {style.attrib.get('name')} missing postSplashScreenTheme handoff.")
        dur = items.get("windowSplashScreenAnimationDuration") or items.get("android:windowSplashScreenAnimationDuration")
        if dur:
            m = re.search(r"\d+", dur)
            if m and int(m.group(0)) > 1000:
                issues.append(f"Splash animation duration {dur}ms exceeds Android's 1000ms maximum.")
    return {"ok": len(issues) == 0, "splash_styles_checked": splash_styles, "issues": issues}


def run_self_test() -> int:
    good = '<resources><style name="Theme.App.Starting" parent="Theme.SplashScreen"><item name="postSplashScreenTheme">@style/Theme.App</item><item name="windowSplashScreenAnimationDuration">600</item></style></resources>'
    bad = '<resources><style name="Theme.App.Starting" parent="Theme.SplashScreen"><item name="windowSplashScreenAnimationDuration">2500</item></style></resources>'
    assert audit_splashscreen_theme(good)["ok"] is True
    assert audit_splashscreen_theme(bad)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 74, "splashscreen_theme_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Android 12+ SplashScreen theme duration & postSplashScreenTheme.")
    ap.add_argument("--themes", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.themes:
        ap.print_help()
        return 0
    rep = audit_splashscreen_theme(args.themes.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
