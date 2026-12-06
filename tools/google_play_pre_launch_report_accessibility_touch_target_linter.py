#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_pre_launch_report_accessibility_touch_target_linter.py — Play Console Pre-Launch Accessibility Touch Target Linter (MIT)
Audits Android XML layouts (res/layout/*.xml) for clickable controls (Button, ImageButton, CheckBox, android:clickable="true")
whose hardcoded width/height are below Google Play Pre-Launch Report's 48dp x 48dp WCAG touch target threshold.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
DP_RE = re.compile(r"^(\d+(?:\.\d+)?)dp$")
INTERACTIVE_TAGS = {"Button", "ImageButton", "CheckBox", "Switch", "RadioButton", "ToggleButton"}


def parse_fixed_dp(val: str | None) -> float | None:
    if not val:
        return None
    m = DP_RE.match(val.strip())
    return float(m.group(1)) if m else None


def lint_layout_touch_targets(layout_xml: str, min_dp: float = 48.0) -> dict:
    root = ET.fromstring(layout_xml)
    undersized = []
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        clickable = elem.attrib.get(f"{ANDROID_NS}clickable") == "true" or tag in INTERACTIVE_TAGS
        if not clickable:
            continue
        vid = elem.attrib.get(f"{ANDROID_NS}id", f"<{tag}>")
        w = parse_fixed_dp(elem.attrib.get(f"{ANDROID_NS}layout_width"))
        h = parse_fixed_dp(elem.attrib.get(f"{ANDROID_NS}layout_height"))
        if (w is not None and w < min_dp) or (h is not None and h < min_dp):
            undersized.append({"view": vid, "tag": tag, "width_dp": w, "height_dp": h, "min_required_dp": min_dp})

    return {
        "ok": len(undersized) == 0,
        "undersized_touch_targets": undersized,
    }


def run_self_test() -> int:
    good = '<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"><ImageButton android:layout_width="48dp" android:layout_height="48dp"/></LinearLayout>'
    bad = '<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"><ImageButton android:id="@+id/btnClose" android:layout_width="32dp" android:layout_height="32dp"/></LinearLayout>'
    assert lint_layout_touch_targets(good)["ok"] is True
    r_bad = lint_layout_touch_targets(bad)
    assert not r_bad["ok"] and len(r_bad["undersized_touch_targets"]) == 1, r_bad
    print("SELF_TEST_OK", json.dumps({"cli": 65, "plr_48dp_touch_target_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint Android XML layouts for <48dp touch target warnings in Play Pre-Launch Report.")
    ap.add_argument("--layout", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.layout:
        ap.print_help()
        return 0
    rep = lint_layout_touch_targets(args.layout.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
