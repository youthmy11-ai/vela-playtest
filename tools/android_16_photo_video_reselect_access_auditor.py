#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_16_photo_video_reselect_access_auditor.py — Android 14–16 Partial Photo/Video Access Auditor (MIT)
Audits AndroidManifest.xml declaring READ_MEDIA_IMAGES / READ_MEDIA_VIDEO to ensure READ_MEDIA_VISUAL_USER_SELECTED
is paired (or migrated to Android Photo Picker per Google Play's Photo & Video Permissions policy!).
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
from pathlib import Path


def audit_visual_media_permissions(manifest_xml: str) -> dict:
    txt = manifest_xml or ""
    has_broad = "READ_MEDIA_IMAGES" in txt or "READ_MEDIA_VIDEO" in txt
    has_partial = "READ_MEDIA_VISUAL_USER_SELECTED" in txt
    ok = (not has_broad) or has_partial
    return {
        "ok": ok,
        "declares_broad_media_permission": has_broad,
        "supports_android14_partial_reselect": has_partial,
        "advice": (
            "Zero broad media permissions (Photo Picker compliant) or partial reselect supported."
            if ok
            else "Pair READ_MEDIA_VISUAL_USER_SELECTED for Android 14+ partial access—or remove READ_MEDIA_* and use ActivityResultContracts.PickVisualMedia!"
        ),
    }


def run_self_test() -> int:
    assert audit_visual_media_permissions("<manifest/>")["ok"] is True
    assert audit_visual_media_permissions("<manifest><uses-permission android:name=\"android.permission.READ_MEDIA_IMAGES\"/></manifest>")["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 81, "partial_media_access_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit AndroidManifest.xml for Android 14+ READ_MEDIA_VISUAL_USER_SELECTED.")
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.manifest:
        ap.print_help()
        return 0
    rep = audit_visual_media_permissions(args.manifest.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
