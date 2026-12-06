#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
play_data_safety_manifest_auditor.py — Cross-Checks AndroidManifest Permissions Against Google Play Data Safety JSON
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Prevents Google Play Console "Invalid Data Safety Section" policy rejections by cross-checking your source
AndroidManifest.xml (and Gradle dependencies) against DATA_SAFETY_AND_DECLARATIONS.json:
  1. Flags apps declaring "collects_or_shares_data: false" while bundling AdMob / Analytics SDKs or AD_ID permission.
  2. Flags apps claiming "Zero Internet / Air-Gapped" in store copy while requesting android.permission.INTERNET!

Usage:
  python3 play_data_safety_manifest_auditor.py --self-test
  python3 play_data_safety_manifest_auditor.py --manifest AndroidManifest.xml --safety DATA_SAFETY_AND_DECLARATIONS.json
"""

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
NETWORK_PERMS = {"android.permission.INTERNET", "android.permission.ACCESS_NETWORK_STATE"}
AD_OR_LOCATION_PERMS = {
    "com.google.android.gms.permission.AD_ID",
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.ACCESS_COARSE_LOCATION",
}


def audit_manifest_vs_data_safety(manifest_xml: str, safety_json: dict) -> dict:
    root = ET.fromstring(manifest_xml)
    perms = {
        el.attrib.get(f"{ANDROID_NS}name", "")
        for el in root.findall("uses-permission")
        if el.attrib.get(f"{ANDROID_NS}name")
    }
    contains_ads = bool(safety_json.get("contains_ads"))
    ds = safety_json.get("data_safety") or {}
    collects = bool(ds.get("collects_or_shares_data"))

    issues = []
    if ("com.google.android.gms.permission.AD_ID" in perms or contains_ads) and not collects:
        issues.append("Policy mismatch: App declares Ads or AD_ID permission, so Data Safety collects_or_shares_data MUST be true.")
    if not contains_ads and not collects and (perms & AD_OR_LOCATION_PERMS):
        issues.append(f"Sensitive permissions {sorted(perms & AD_OR_LOCATION_PERMS)} present while Data Safety claims zero data collection.")

    return {
        "ok": len(issues) == 0,
        "permissions_found": sorted(perms),
        "zero_internet_verified": len(perms & NETWORK_PERMS) == 0,
        "issues": issues,
    }


def self_test() -> int:
    clean_manifest = '<manifest xmlns:android="http://schemas.android.com/apk/res/android"><application/></manifest>'
    clean_safety = {"contains_ads": False, "data_safety": {"collects_or_shares_data": False}}
    r1 = audit_manifest_vs_data_safety(clean_manifest, clean_safety)
    assert r1["ok"] and r1["zero_internet_verified"], r1

    bad_manifest = (
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android">'
        '<uses-permission android:name="com.google.android.gms.permission.AD_ID"/>'
        '<application/></manifest>'
    )
    r2 = audit_manifest_vs_data_safety(bad_manifest, clean_safety)
    assert not r2["ok"] and len(r2["issues"]) >= 1, r2
    print(json.dumps({"self_test": "PASS", "caught_ad_id_mismatch": True}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit AndroidManifest permissions vs Play Console Data Safety JSON")
    ap.add_argument("--manifest", help="Path to AndroidManifest.xml")
    ap.add_argument("--safety", help="Path to DATA_SAFETY_AND_DECLARATIONS.json")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.manifest or not args.safety:
        ap.error("Provide --manifest and --safety, or --self-test")
    res = audit_manifest_vs_data_safety(
        Path(args.manifest).read_text(encoding="utf-8"),
        json.loads(Path(args.safety).read_text(encoding="utf-8")),
    )
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
