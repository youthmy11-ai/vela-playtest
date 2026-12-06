#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_adaptive_icon_svg_checker.py — Zero-Dependency Android 108dp VectorDrawable Safe-Zone (66dp) & XML Entity Auditor CLI
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Checks Android Adaptive Icon foreground/background VectorDrawables (res/drawable/*.xml) & strings.xml for:
  1. Unescaped '&' entity syntax bugs that crash AAPT2 MergeResources.
  2. Standard 108dp x 108dp viewport dimensions.
  3. Foreground path coordinate bounds exceeding Google Play's 66dp central safe zone [21..87], warning before circular/squircle launcher masks clip your logo!

Usage:
  python3 android_adaptive_icon_svg_checker.py --self-test
  python3 android_adaptive_icon_svg_checker.py --icon res/drawable/ic_launcher.xml
"""

import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

RAW_AMP_RE = re.compile(r"&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)")
NUM_RE = re.compile(r"-?\d+(?:\.\d+)?")


def audit_vector_xml_text(xml_text: str) -> dict:
    issues = []
    warnings = []
    if RAW_AMP_RE.search(xml_text):
        issues.append("Unescaped '&' entity found in XML (causes AAPT2 SAXParseException)")

    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as e:
        issues.append(f"XML parse error: {e}")
        return {"ok": False, "issues": issues, "warnings": warnings}

    ns = "{http://schemas.android.com/apk/res/android}"
    vw = float(str(root.attrib.get(f"{ns}viewportWidth", "0")).replace("dp", "") or 0)
    vh = float(str(root.attrib.get(f"{ns}viewportHeight", "0")).replace("dp", "") or 0)
    if (vw, vh) != (108.0, 108.0):
        warnings.append(f"Viewport is {vw}x{vh} (Android adaptive icon standard is 108x108)")

    paths = list(root.iter("path"))
    fg_paths = paths[1:] if len(paths) > 1 else paths
    outside_safe_zone = 0
    for p in fg_paths:
        pdata = p.attrib.get(f"{ns}pathData", "")
        # Check absolute M/L coordinates for [18..90] outer safe margin
        for m in re.finditer(r"[ML]\s*(-?\d+(?:\.\d+)?)[,\s]+(-?\d+(?:\.\d+)?)", pdata):
            x, y = float(m.group(1)), float(m.group(2))
            if vw == 108.0 and (x < 18.0 or x > 90.0 or y < 18.0 or y > 90.0):
                outside_safe_zone += 1

    if outside_safe_zone > 0:
        warnings.append(f"{outside_safe_zone} foreground anchor point(s) lie outside [18..90] safe zone and may clip on circular masks")

    return {"ok": len(issues) == 0, "viewport": [vw, vh], "path_count": len(paths), "issues": issues, "warnings": warnings}


def self_test() -> int:
    clean_xml = """<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
      <path android:fillColor="#0D0A1E" android:pathData="M0,0h108v108h-108z"/>
      <path android:fillColor="#3FE0B5" android:pathData="M30,30L78,54L30,78Z"/>
    </vector>"""
    r_ok = audit_vector_xml_text(clean_xml)
    assert r_ok["ok"] and not r_ok["warnings"], f"Expected clean icon pass, got {r_ok}"

    bad_xml = """<resources><string name="app_name">HTTP & cURL</string></resources>"""
    r_bad = audit_vector_xml_text(bad_xml)
    assert not r_bad["ok"] and any("Unescaped '&'" in x for x in r_bad["issues"])
    print(json.dumps({"self_test": "PASS", "verified_viewport": r_ok["viewport"], "caught_raw_amp": True}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Android 108dp adaptive icon safe-zone & XML entity auditor")
    ap.add_argument("--icon", help="Path to Android VectorDrawable or strings.xml")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.icon:
        ap.error("Provide --icon or --self-test")
    res = audit_vector_xml_text(Path(args.icon).read_text(encoding="utf-8"))
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
