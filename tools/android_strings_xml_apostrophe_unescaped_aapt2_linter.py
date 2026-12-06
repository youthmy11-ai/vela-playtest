#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_strings_xml_apostrophe_unescaped_aapt2_linter.py — Android strings.xml Unescaped Apostrophe AAPT2 Crash Linter (MIT)
Catches unescaped single quotes (`What's New` instead of `What\'s New`) in res/values*/strings.xml before AAPT2 fails!
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

UNESCAPED_APOS_RE = re.compile(r"(?<!\\)'")


def lint_strings_apostrophes(xml_text: str) -> dict:
    root = ET.fromstring(xml_text)
    offenders = []
    for elem in root.findall("string"):
        nm = elem.attrib.get("name", "")
        val = (elem.text or "").strip()
        if len(val) >= 2 and val.startswith('"') and val.endswith('"'):
            continue
        if UNESCAPED_APOS_RE.search(val):
            offenders.append({"name": nm, "value": val[:60]})
    return {"ok": len(offenders) == 0, "unescaped_apostrophes": offenders}


def run_self_test() -> int:
    good = r"<resources><string name='ok'>What\'s New</string></resources>"
    bad = "<resources><string name='bad'>What's New</string></resources>"
    assert lint_strings_apostrophes(good)["ok"] is True
    assert lint_strings_apostrophes(bad)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 99}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--xml", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.xml:
        ap.print_help()
        return 0
    rep = lint_strings_apostrophes(args.xml.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
