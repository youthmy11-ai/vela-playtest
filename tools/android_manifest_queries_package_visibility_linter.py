#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_manifest_queries_package_visibility_linter.py — Android 11–16 Package Visibility <queries> Linter (MIT)
Catches null resolveActivity() bugs on API 30+ when code calls getPackageManager().resolveActivity / getPackageInfo
without a scoped <queries> block, and flags overbroad QUERY_ALL_PACKAGES Play Store rejections!
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def lint_package_visibility(manifest_xml: str, queries_external_apps_in_code: bool = False) -> dict:
    root = ET.fromstring(manifest_xml)
    has_queries_tag = root.find("queries") is not None
    has_query_all = "android.permission.QUERY_ALL_PACKAGES" in manifest_xml
    issues = []
    if has_query_all:
        issues.append("Google Play rejects QUERY_ALL_PACKAGES without core launcher/antivirus justification; replace with scoped <queries>!")
    if queries_external_apps_in_code and not has_queries_tag:
        issues.append("Code queries external packages/intents on API 30+ without <queries> in AndroidManifest.xml (resolveActivity returns null).")
    return {"ok": len(issues) == 0, "has_scoped_queries": has_queries_tag, "has_query_all_packages": has_query_all, "issues": issues}


def run_self_test() -> int:
    good = '<manifest xmlns:android="http://schemas.android.com/apk/res/android"><queries><intent><action android:name="android.intent.action.VIEW"/></intent></queries></manifest>'
    assert lint_package_visibility(good, True)["ok"] is True
    assert lint_package_visibility("<manifest/>", True)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 79, "package_visibility_queries_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint AndroidManifest.xml <queries> vs QUERY_ALL_PACKAGES.")
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--queries-external", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.manifest:
        ap.print_help()
        return 0
    rep = lint_package_visibility(args.manifest.read_text(encoding="utf-8"), args.queries_external)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
