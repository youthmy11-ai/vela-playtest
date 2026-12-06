#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_15_predictive_back_gesture_auditor.py — Android 14/15/16 Predictive Back Readiness Auditor (MIT)
Audits AndroidManifest.xml and Activity source files for android:enableOnBackInvokedCallback="true"
and flags deprecated Activity.onBackPressed() overrides blocking smooth Predictive Back animations.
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
ON_BACK_PRESSED_RE = re.compile(r"\bvoid\s+onBackPressed\s*\(|\bfun\s+onBackPressed\s*\(")


def audit_predictive_back(manifest_xml: str, source_code: str = "") -> dict:
    findings = []
    root = ET.fromstring(manifest_xml)
    app = root.find("application")
    app_flag = None
    if app is not None:
        app_flag = app.attrib.get(f"{ANDROID_NS}enableOnBackInvokedCallback")

    activity_overrides = []
    if app is not None:
        for act in app.findall("activity"):
            name = act.attrib.get(f"{ANDROID_NS}name", "<unnamed>")
            act_flag = act.attrib.get(f"{ANDROID_NS}enableOnBackInvokedCallback")
            if act_flag == "false":
                activity_overrides.append(name)

    if app_flag != "true":
        findings.append({
            "severity": "WARNING",
            "rule": "MISSING_ENABLE_ON_BACK_INVOKED_CALLBACK",
            "detail": 'Set android:enableOnBackInvokedCallback="true" on <application> for Android 14/15+ Predictive Back.',
        })
    if activity_overrides:
        findings.append({
            "severity": "INFO",
            "rule": "ACTIVITY_OPTED_OUT_PREDICTIVE_BACK",
            "detail": f"Activities explicitly opting out: {', '.join(activity_overrides)}",
        })
    if source_code and ON_BACK_PRESSED_RE.search(source_code):
        findings.append({
            "severity": "ERROR",
            "rule": "DEPRECATED_ON_BACK_PRESSED_OVERRIDE",
            "detail": "Deprecated onBackPressed() override detected; migrate to OnBackInvokedDispatcher or OnBackPressedDispatcher.",
        })

    has_err = any(f["severity"] == "ERROR" for f in findings)
    return {
        "ok": not has_err and app_flag == "true",
        "application_enable_predictive_back": app_flag,
        "opted_out_activities": activity_overrides,
        "findings": findings,
    }


def run_self_test() -> int:
    good_manifest = (
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android">'
        '<application android:enableOnBackInvokedCallback="true">'
        '<activity android:name=".MainActivity" android:exported="true"/>'
        '</application></manifest>'
    )
    res_good = audit_predictive_back(good_manifest, "public class MainActivity {}")
    assert res_good["ok"] is True, res_good

    bad_src = "public class LegacyAct { @Override public void onBackPressed() { super.onBackPressed(); } }"
    res_bad = audit_predictive_back('<manifest xmlns:android="http://schemas.android.com/apk/res/android"><application/></manifest>', bad_src)
    assert res_bad["ok"] is False and len(res_bad["findings"]) == 2, res_bad
    print("SELF_TEST_OK", json.dumps({"cli": 51, "predictive_back_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit AndroidManifest.xml & code for Android 15+ Predictive Back readiness.")
    ap.add_argument("--manifest", type=Path, help="Path to AndroidManifest.xml")
    ap.add_argument("--source", type=Path, help="Optional Java/Kotlin Activity file to scan")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.manifest:
        ap.print_help()
        return 0
    src_txt = args.source.read_text(encoding="utf-8", errors="replace") if args.source else ""
    rep = audit_predictive_back(args.manifest.read_text(encoding="utf-8"), src_txt)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
