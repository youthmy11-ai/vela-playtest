#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_workmanager_boot_receiver_linter.py — Android `RECEIVE_BOOT_COMPLETED` & `directBootAware` Security Linter (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #44):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


def audit_boot_receivers(xml_text: str) -> dict:
    issues = []
    root = ET.fromstring(xml_text)
    perms = {el.attrib.get(ANDROID_NS + "name", "") for el in root.findall("uses-permission")}
    has_boot_perm = "android.permission.RECEIVE_BOOT_COMPLETED" in perms
    app = root.find("application")
    receivers = 0

    if app is not None:
        for rx in app.findall("receiver"):
            receivers += 1
            rname = rx.attrib.get(ANDROID_NS + "name", "<receiver>")
            actions = {
                act.attrib.get(ANDROID_NS + "name", "")
                for flt in rx.findall("intent-filter")
                for act in flt.findall("action")
            }
            if "android.intent.action.BOOT_COMPLETED" in actions and not has_boot_perm:
                issues.append({
                    "receiver": rname,
                    "rule": "BOOT_RECEIVER_WITHOUT_PERMISSION",
                    "severity": "ERROR",
                    "detail": f"{rname} listens for BOOT_COMPLETED without <uses-permission android:name='android.permission.RECEIVE_BOOT_COMPLETED'/>.",
                })
            if "android.intent.action.LOCKED_BOOT_COMPLETED" in actions and rx.attrib.get(ANDROID_NS + "directBootAware") != "true":
                issues.append({
                    "receiver": rname,
                    "rule": "LOCKED_BOOT_WITHOUT_DIRECT_BOOT_AWARE",
                    "severity": "ERROR",
                    "detail": f"{rname} listens for LOCKED_BOOT_COMPLETED without android:directBootAware='true'.",
                })
    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "receivers_checked": receivers, "issues": issues}


def run_self_test() -> int:
    good = """<manifest xmlns:android="http://schemas.android.com/apk/res/android">
      <uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED"/>
      <application>
        <receiver android:name=".BootRx" android:exported="false"><intent-filter><action android:name="android.intent.action.BOOT_COMPLETED"/></intent-filter></receiver>
      </application>
    </manifest>"""
    assert audit_boot_receivers(good)["ok"]

    bad = """<manifest xmlns:android="http://schemas.android.com/apk/res/android">
      <application>
        <receiver android:name=".BootRx" android:exported="false"><intent-filter><action android:name="android.intent.action.BOOT_COMPLETED"/></intent-filter></receiver>
      </application>
    </manifest>"""
    assert not audit_boot_receivers(bad)["ok"]
    print("SELF_TEST_OK", json.dumps({"cli": 44}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Android BOOT_COMPLETED & directBootAware receivers.")
    ap.add_argument("--input", type=Path, help="Path to AndroidManifest.xml")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to AndroidManifest.xml (or pass --self-test)")
    rep = audit_boot_receivers(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
