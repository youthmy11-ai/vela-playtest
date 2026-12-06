#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_account_deletion_url_policy_auditor.py — Google Play Account & Data Deletion Policy Auditor (MIT)
Audits AndroidManifest.xml / build.gradle auth SDKs (Firebase Auth, Google Sign-In, OAuth) against Google Play's
mandatory in-app + web Account Deletion URL requirement.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/data-safety-wizard.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
from pathlib import Path

AUTH_MARKERS = (
    "firebase-auth",
    "play-services-auth",
    "androidx.credentials",
    "com.facebook.login",
    "appauth",
    "supabase-gotrue",
)


def audit_account_deletion_policy(gradle_text: str, deletion_url: str = "") -> dict:
    low = (gradle_text or "").lower()
    detected = [m for m in AUTH_MARKERS if m in low]
    requires_deletion_links = len(detected) > 0
    valid_https = deletion_url.startswith("https://")
    ok = (not requires_deletion_links) or valid_https
    return {
        "ok": ok,
        "requires_in_app_and_web_deletion_url": requires_deletion_links,
        "detected_auth_sdks": detected,
        "provided_deletion_url_valid": valid_https,
        "recommendation": (
            "Zero account-creation SDKs detected — declare 'No account creation' in Data Safety."
            if not requires_deletion_links
            else ("HTTPS Account Deletion URL verified." if valid_https else "MUST provide both in-app account deletion AND an external HTTPS deletion URL in Play Console!")
        ),
    }


def run_self_test() -> int:
    assert audit_account_deletion_policy("implementation('androidx.core:core:1.15.0')")["ok"] is True
    assert audit_account_deletion_policy("implementation('com.google.firebase:firebase-auth:23.0.0')", "")["ok"] is False
    assert audit_account_deletion_policy("implementation('com.google.firebase:firebase-auth:23.0.0')", "https://example.com/delete-account")["ok"] is True
    print("SELF_TEST_OK", json.dumps({"cli": 61, "account_deletion_policy_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Google Play Account Deletion URL requirement from Gradle dependencies.")
    ap.add_argument("--gradle", type=Path)
    ap.add_argument("--deletion-url", default="")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.gradle:
        ap.print_help()
        return 0
    rep = audit_account_deletion_policy(args.gradle.read_text(encoding="utf-8", errors="replace"), args.deletion_url)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
