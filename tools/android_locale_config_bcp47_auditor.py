#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_locale_config_bcp47_auditor.py — Android 13+ Per-App Language `locales_config.xml` BCP-47 Validator (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #43):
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
BCP47_RE = re.compile(r"^[a-z]{2,3}(?:-[A-Z][a-z]{3})?(?:-(?:[A-Z]{2}|\d{3}))?$")


def audit_locales_config(xml_text: str) -> dict:
    issues = []
    locales = []
    root = ET.fromstring(xml_text)
    for loc in root.findall("locale"):
        tag = loc.attrib.get(ANDROID_NS + "name", "")
        if not BCP47_RE.match(tag):
            issues.append({"locale": tag, "rule": "INVALID_BCP47_TAG", "severity": "ERROR", "detail": f"Invalid BCP-47 locale tag '{tag}' (use e.g. 'en-US', 'vi', 'pt-BR', not 'en_US')."})
        elif tag in locales:
            issues.append({"locale": tag, "rule": "DUPLICATE_LOCALE_TAG", "severity": "WARNING", "detail": f"Duplicate locale '{tag}'."})
        else:
            locales.append(tag)
    ok = len(locales) > 0 and not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "locales": locales, "issues": issues}


def run_self_test() -> int:
    good = '<locale-config xmlns:android="http://schemas.android.com/apk/res/android"><locale android:name="en-US"/><locale android:name="vi"/></locale-config>'
    assert audit_locales_config(good)["ok"]
    bad = '<locale-config xmlns:android="http://schemas.android.com/apk/res/android"><locale android:name="en_US"/></locale-config>'
    assert not audit_locales_config(bad)["ok"]
    print("SELF_TEST_OK", json.dumps({"cli": 43, "locales": 2}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate Android 13+ res/xml/locales_config.xml BCP-47 tags.")
    ap.add_argument("--input", type=Path, help="Path to locales_config.xml")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to locales_config.xml (or pass --self-test)")
    rep = audit_locales_config(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
