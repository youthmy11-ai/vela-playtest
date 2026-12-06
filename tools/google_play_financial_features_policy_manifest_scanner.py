#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_financial_features_policy_manifest_scanner.py — Google Play Financial Features & Sensitive Permission Scanner (MIT)
Scans AndroidManifest.xml for high-risk permissions prohibited in personal loan / financial apps (READ_SMS, READ_CALL_LOG,
READ_CONTACTS, QUERY_ALL_PACKAGES) before submitting Google Play's Financial Features Declaration.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/data-safety-wizard.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
from pathlib import Path

BANNED_FINANCE_PERMS = (
    "android.permission.READ_SMS",
    "android.permission.READ_CALL_LOG",
    "android.permission.READ_CONTACTS",
    "android.permission.QUERY_ALL_PACKAGES",
)


def scan_financial_manifest(manifest_xml: str, is_financial_app: bool = True) -> dict:
    txt = manifest_xml or ""
    found = [p for p in BANNED_FINANCE_PERMS if p in txt]
    ok = (not is_financial_app) or (len(found) == 0)
    return {"ok": ok, "prohibited_permissions_found": found}


def run_self_test() -> int:
    assert scan_financial_manifest("<manifest/>", True)["ok"] is True
    assert scan_financial_manifest('<manifest><uses-permission android:name="android.permission.READ_SMS"/></manifest>', True)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 72, "financial_policy_scanner_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Scan AndroidManifest.xml for Play Financial Features prohibited permissions.")
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.manifest:
        ap.print_help()
        return 0
    rep = scan_financial_manifest(args.manifest.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
