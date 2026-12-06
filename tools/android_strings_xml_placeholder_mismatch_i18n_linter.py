#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_strings_xml_placeholder_mismatch_i18n_linter.py — Android strings.xml Format Placeholder & i18n Linter (MIT)
Prevents MissingFormatArgumentException crashes by verifying that every localized values-*/strings.xml key preserves
exact %1$s / %d printf placeholders from default values/strings.xml.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"%(?:\d+\$)?[-#+ 0,(]*\d*(?:\.\d+)?[bBhHsScCdoxXeEfgGaAtT%]")


def extract_placeholders(xml_text: str) -> dict[str, tuple[list[str], bool]]:
    root = ET.fromstring(xml_text)
    res = {}
    for elem in root.findall("string"):
        name = elem.attrib.get("name", "")
        translatable = elem.attrib.get("translatable", "true").lower() != "false"
        text = "".join(elem.itertext())
        toks = sorted(t for t in PLACEHOLDER_RE.findall(text) if t != "%%")
        res[name] = (toks, translatable)
    return res


def lint_strings_pair(base_xml: str, locale_xml: str) -> dict:
    base_map = extract_placeholders(base_xml)
    loc_map = extract_placeholders(locale_xml)
    mismatches = []
    missing_translations = []

    for key, (base_toks, translatable) in base_map.items():
        if not translatable:
            continue
        if key not in loc_map:
            missing_translations.append(key)
            continue
        loc_toks, _ = loc_map[key]
        if base_toks != loc_toks:
            mismatches.append({"key": key, "expected": base_toks, "found": loc_toks})

    return {
        "ok": len(mismatches) == 0,
        "placeholder_mismatches": mismatches,
        "missing_keys": missing_translations,
    }


def run_self_test() -> int:
    base = '<resources><string name="score">Score: %1$d / %2$s</string></resources>'
    good_vi = '<resources><string name="score">Điểm: %1$d trên %2$s</string></resources>'
    bad_vi = '<resources><string name="score">Điểm: %1$s</string></resources>'
    assert lint_strings_pair(base, good_vi)["ok"] is True
    r_bad = lint_strings_pair(base, bad_vi)
    assert not r_bad["ok"] and len(r_bad["placeholder_mismatches"]) == 1, r_bad
    print("SELF_TEST_OK", json.dumps({"cli": 59, "strings_i18n_placeholders_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint base values/strings.xml vs localized values-XX/strings.xml placeholders.")
    ap.add_argument("--base", type=Path)
    ap.add_argument("--locale", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.base or not args.locale:
        ap.print_help()
        return 0
    rep = lint_strings_pair(args.base.read_text(encoding="utf-8"), args.locale.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
