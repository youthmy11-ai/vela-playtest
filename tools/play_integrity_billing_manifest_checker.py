#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
play_integrity_billing_manifest_checker.py — Zero-Dependency Google Play Billing v7+ Manifest Auditor (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #32):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Checks merged `AndroidManifest.xml` for Google Play Billing Library compliance:
  - Verifies `com.google.android.play.billingclient.version` >= 7.0.0 if `com.android.vending.BILLING` is present.
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


def parse_major(ver: str) -> int:
    try:
        return int((ver or "0").strip().split(".")[0])
    except ValueError:
        return 0


def audit_billing_manifest(xml_text: str) -> dict:
    issues = []
    root = ET.fromstring(xml_text)
    perms = {u.attrib.get(ANDROID_NS + "name", "") for u in root.findall("uses-permission")}
    has_billing_perm = "com.android.vending.BILLING" in perms
    billing_ver = ""
    for md in root.iter("meta-data"):
        if md.attrib.get(ANDROID_NS + "name") == "com.google.android.play.billingclient.version":
            billing_ver = md.attrib.get(ANDROID_NS + "value", "")

    if has_billing_perm or billing_ver:
        maj = parse_major(billing_ver)
        if maj < 7:
            issues.append({
                "rule": "DEPRECATED_PLAY_BILLING_VERSION",
                "severity": "ERROR",
                "detail": f"Play Billing version '{billing_ver or 'missing'}' is below mandatory Google Play Billing Library v7.0.0+",
            })

    return {"ok": len(issues) == 0, "has_billing": has_billing_perm, "billing_version": billing_ver, "issues": issues}


def run_self_test() -> int:
    clean_no_billing = '<manifest xmlns:android="http://schemas.android.com/apk/res/android"><application/></manifest>'
    assert audit_billing_manifest(clean_no_billing)["ok"]

    good_v7 = """<manifest xmlns:android="http://schemas.android.com/apk/res/android">
      <uses-permission android:name="com.android.vending.BILLING"/>
      <application><meta-data android:name="com.google.android.play.billingclient.version" android:value="7.1.1"/></application>
    </manifest>"""
    assert audit_billing_manifest(good_v7)["ok"]

    old_v5 = good_v7.replace("7.1.1", "5.2.0")
    r_bad = audit_billing_manifest(old_v5)
    assert not r_bad["ok"] and r_bad["issues"][0]["rule"] == "DEPRECATED_PLAY_BILLING_VERSION"
    print("SELF_TEST_OK", json.dumps({"v7_ok": True, "caught": r_bad["issues"][0]["rule"]}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit AndroidManifest.xml for Play Billing Library v7+ compliance.")
    ap.add_argument("--input", type=Path, help="Path to AndroidManifest.xml")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to AndroidManifest.xml (or pass --self-test)")
    rep = audit_billing_manifest(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
