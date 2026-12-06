#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_photo_picker_permission_auditor.py — Google Play Photo & Video Permissions Policy Linter (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #39):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Audits `AndroidManifest.xml` against Google Play's strict Photo and Video Permissions policy:
  - Flags `READ_MEDIA_IMAGES` and `READ_MEDIA_VIDEO` (which trigger automatic Play Console rejection for one-time or infrequent media selection unless broad gallery access is the core app purpose) and recommends Android Photo Picker (`ActivityResultContracts.PickVisualMedia`).
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
RESTRICTED_MEDIA_PERMS = {
    "android.permission.READ_MEDIA_IMAGES",
    "android.permission.READ_MEDIA_VIDEO",
    "android.permission.MANAGE_EXTERNAL_STORAGE",
}


def audit_photo_video_permissions(xml_text: str, allow_broad_gallery: bool = False) -> dict:
    issues = []
    root = ET.fromstring(xml_text)
    for el in root.findall("uses-permission"):
        pname = el.attrib.get(ANDROID_NS + "name", "")
        max_sdk = el.attrib.get(ANDROID_NS + "maxSdkVersion")
        if pname in RESTRICTED_MEDIA_PERMS and not allow_broad_gallery:
            issues.append({
                "permission": pname,
                "rule": "PLAY_RESTRICTED_BROAD_MEDIA_PERMISSION",
                "severity": "ERROR",
                "detail": f"{pname} triggers Google Play Photo/Video Policy rejection for non-gallery apps; migrate to Android Photo Picker (PickVisualMedia)!",
            })
        if pname == "android.permission.READ_EXTERNAL_STORAGE" and (max_sdk is None or int(max_sdk) > 32):
            issues.append({
                "permission": pname,
                "rule": "UNBOUNDED_READ_EXTERNAL_STORAGE",
                "severity": "WARNING",
                "detail": "Pin android:maxSdkVersion='32' on READ_EXTERNAL_STORAGE or replace with SAF / Photo Picker.",
            })

    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "issues": issues}


def run_self_test() -> int:
    clean = '<manifest xmlns:android="http://schemas.android.com/apk/res/android"><application/></manifest>'
    assert audit_photo_video_permissions(clean)["ok"]

    bad = '<manifest xmlns:android="http://schemas.android.com/apk/res/android"><uses-permission android:name="android.permission.READ_MEDIA_IMAGES"/><application/></manifest>'
    r_bad = audit_photo_video_permissions(bad)
    assert not r_bad["ok"] and r_bad["issues"][0]["rule"] == "PLAY_RESTRICTED_BROAD_MEDIA_PERMISSION"
    print("SELF_TEST_OK", json.dumps({"caught": r_bad["issues"][0]["permission"]}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit AndroidManifest.xml against Google Play Photo/Video permissions policy.")
    ap.add_argument("--input", type=Path, help="Path to AndroidManifest.xml")
    ap.add_argument("--allow-broad-gallery", action="store_true", help="Allow broad media access for dedicated gallery/editor apps")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to AndroidManifest.xml (or pass --self-test)")
    rep = audit_photo_video_permissions(args.input.read_text(encoding="utf-8"), allow_broad_gallery=args.allow_broad_gallery)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
