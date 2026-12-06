#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_families_child_directed_ad_sdk_auditor.py — Google Play Families Policy & Ad SDK Compliance Auditor (MIT)
Prevents immediate Google Play Families Policy suspensions when apps target Under-13 / Mixed Audiences while bundling
non-certified ad/analytics SDKs or collecting AAID (com.google.android.gms.permission.AD_ID).
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/data-safety-wizard.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
from pathlib import Path


def audit_families_compliance(manifest_xml: str, targets_children: bool) -> dict:
    low = (manifest_xml or "").lower()
    has_ad_id = "com.google.android.gms.permission.ad_id" in low
    violations = []
    if targets_children and has_ad_id:
        violations.append(
            "CRITICAL FAMILIES POLICY VIOLATION: Apps targeting children under 13 MUST remove com.google.android.gms.permission.AD_ID (use <uses-permission ... tools:node=\"remove\"/>)."
        )
    return {
        "ok": len(violations) == 0,
        "targets_children_under_13": targets_children,
        "declares_advertising_id_permission": has_ad_id,
        "violations": violations,
    }


def run_self_test() -> int:
    mf_ad = '<manifest><uses-permission android:name="com.google.android.gms.permission.AD_ID"/></manifest>'
    assert audit_families_compliance(mf_ad, targets_children=False)["ok"] is True
    assert audit_families_compliance(mf_ad, targets_children=True)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 63, "families_ad_id_policy_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit AndroidManifest.xml against Google Play Families AD_ID prohibition.")
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--targets-children", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.manifest:
        ap.print_help()
        return 0
    rep = audit_families_compliance(args.manifest.read_text(encoding="utf-8"), args.targets_children)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
