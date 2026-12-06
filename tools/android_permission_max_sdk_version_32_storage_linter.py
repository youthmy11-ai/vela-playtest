#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_permission_max_sdk_version_32_storage_linter.py — Legacy Storage Permission maxSdkVersion="32" Linter (MIT)
Audits AndroidManifest.xml declaring READ_EXTERNAL_STORAGE / WRITE_EXTERNAL_STORAGE without android:maxSdkVersion="32" / "29".
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


def lint_legacy_storage_max_sdk(manifest_xml: str) -> dict:
    root = ET.fromstring(manifest_xml)
    unbounded = []
    for perm in root.findall("uses-permission"):
        nm = perm.attrib.get(f"{ANDROID_NS}name", "")
        max_sdk = perm.attrib.get(f"{ANDROID_NS}maxSdkVersion")
        if nm in ("android.permission.READ_EXTERNAL_STORAGE", "android.permission.WRITE_EXTERNAL_STORAGE"):
            if not max_sdk or int(max_sdk) > 32:
                unbounded.append({"permission": nm, "maxSdkVersion": max_sdk})
    return {"ok": len(unbounded) == 0, "unbounded_legacy_storage": unbounded}


def run_self_test() -> int:
    good = '<manifest xmlns:android="http://schemas.android.com/apk/res/android"><uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32"/></manifest>'
    bad = '<manifest xmlns:android="http://schemas.android.com/apk/res/android"><uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE"/></manifest>'
    assert lint_legacy_storage_max_sdk(good)["ok"] is True
    assert lint_legacy_storage_max_sdk(bad)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 98}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.manifest:
        ap.print_help()
        return 0
    rep = lint_legacy_storage_max_sdk(args.manifest.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
