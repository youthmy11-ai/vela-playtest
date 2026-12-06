#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_foreground_service_type_auditor.py — Android 14–16 `foregroundServiceType` & Permission Pair Auditor (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #37):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Audits `AndroidManifest.xml` for Android 14+ (`targetSdk >= 34`) compliance:
  1. `<service>` declaring or using foreground execution without explicit `android:foregroundServiceType` (or using `none`).
  2. Missing `android.permission.FOREGROUND_SERVICE_<TYPE>` matching each declared `foregroundServiceType` (e.g. `location`, `camera`, `microphone`, `dataSync`, `mediaPlayback`).
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"

FGS_TYPE_TO_PERMISSION = {
    "camera": "android.permission.FOREGROUND_SERVICE_CAMERA",
    "connectedDevice": "android.permission.FOREGROUND_SERVICE_CONNECTED_DEVICE",
    "dataSync": "android.permission.FOREGROUND_SERVICE_DATA_SYNC",
    "health": "android.permission.FOREGROUND_SERVICE_HEALTH",
    "location": "android.permission.FOREGROUND_SERVICE_LOCATION",
    "mediaPlayback": "android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK",
    "mediaProjection": "android.permission.FOREGROUND_SERVICE_MEDIA_PROJECTION",
    "microphone": "android.permission.FOREGROUND_SERVICE_MICROPHONE",
    "phoneCall": "android.permission.FOREGROUND_SERVICE_PHONE_CALL",
    "remoteMessaging": "android.permission.FOREGROUND_SERVICE_REMOTE_MESSAGING",
    "shortService": None,
    "specialUse": "android.permission.FOREGROUND_SERVICE_SPECIAL_USE",
    "systemExempted": "android.permission.FOREGROUND_SERVICE_SYSTEM_EXEMPTED",
}


def audit_foreground_services(xml_text: str) -> dict:
    issues = []
    root = ET.fromstring(xml_text)
    declared_perms = {
        el.attrib.get(ANDROID_NS + "name", "")
        for el in root.findall("uses-permission")
    }
    has_base_fgs = "android.permission.FOREGROUND_SERVICE" in declared_perms
    app = root.find("application")
    services_checked = 0

    if app is not None:
        for svc in app.findall("service"):
            services_checked += 1
            sname = svc.attrib.get(ANDROID_NS + "name", "<service>")
            fgs_raw = svc.attrib.get(ANDROID_NS + "foregroundServiceType")
            if fgs_raw is None and has_base_fgs:
                issues.append({
                    "service": sname,
                    "rule": "MISSING_FOREGROUND_SERVICE_TYPE",
                    "severity": "WARNING",
                    "detail": f"{sname} has no explicit android:foregroundServiceType while FOREGROUND_SERVICE is declared (crashes startForeground on Android 14+).",
                })
                continue
            if fgs_raw is not None:
                if not fgs_raw.strip() or fgs_raw.strip() == "none":
                    issues.append({
                        "service": sname,
                        "rule": "INVALID_FGS_TYPE_NONE",
                        "severity": "ERROR",
                        "detail": f"{sname} sets foregroundServiceType='{fgs_raw}' which throws MissingForegroundServiceTypeException on Android 14+.",
                    })
                    continue
                for part in (p.strip() for p in fgs_raw.split("|") if p.strip()):
                    if part not in FGS_TYPE_TO_PERMISSION:
                        issues.append({
                            "service": sname,
                            "rule": "UNKNOWN_FGS_TYPE",
                            "severity": "ERROR",
                            "detail": f"Unknown foregroundServiceType '{part}' on {sname}.",
                        })
                        continue
                    req_perm = FGS_TYPE_TO_PERMISSION[part]
                    if req_perm and req_perm not in declared_perms:
                        issues.append({
                            "service": sname,
                            "rule": "MISSING_FGS_SUBTYPE_PERMISSION",
                            "severity": "ERROR",
                            "detail": f"{sname} declares foregroundServiceType='{part}' without <uses-permission android:name='{req_perm}'/>.",
                        })

    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "services_checked": services_checked, "issues": issues}


def run_self_test() -> int:
    good = """<manifest xmlns:android="http://schemas.android.com/apk/res/android">
      <uses-permission android:name="android.permission.FOREGROUND_SERVICE"/>
      <uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK"/>
      <application>
        <service android:name=".AudioSvc" android:exported="false" android:foregroundServiceType="mediaPlayback"/>
      </application>
    </manifest>"""
    assert audit_foreground_services(good)["ok"]

    bad = """<manifest xmlns:android="http://schemas.android.com/apk/res/android">
      <uses-permission android:name="android.permission.FOREGROUND_SERVICE"/>
      <application>
        <service android:name=".SyncSvc" android:exported="false" android:foregroundServiceType="dataSync"/>
      </application>
    </manifest>"""
    r_bad = audit_foreground_services(bad)
    assert not r_bad["ok"] and r_bad["issues"][0]["rule"] == "MISSING_FGS_SUBTYPE_PERMISSION"
    print("SELF_TEST_OK", json.dumps({"caught": r_bad["issues"][0]["rule"]}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Android 14+ foregroundServiceType & subtype permissions.")
    ap.add_argument("--input", type=Path, help="Path to AndroidManifest.xml")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to AndroidManifest.xml (or pass --self-test)")
    rep = audit_foreground_services(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
