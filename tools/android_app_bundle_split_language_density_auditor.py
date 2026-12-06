#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_app_bundle_split_language_density_auditor.py — Android App Bundle In-App Locale Split Auditor (MIT)
Catches the notorious Play Store AAB bug where runtime in-app language switching (setApplicationLocales) fails in production
because bundle.language.enableSplit defaults to true, stripping non-device locales from base.apk!
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
from pathlib import Path


def audit_aab_locale_splits(gradle_text: str, uses_in_app_language_picker: bool = True) -> dict:
    txt = gradle_text or ""
    disables_lang_split = bool(re.search(r"language\s*\{[^}]*enableSplit\s*=?\s*false", txt, re.DOTALL))
    uses_play_core_lang = "feature-delivery" in txt or "SplitInstallManager" in txt
    ok = (not uses_in_app_language_picker) or disables_lang_split or uses_play_core_lang
    return {
        "ok": ok,
        "disables_language_split": disables_lang_split,
        "advice": (
            "Safe AAB locale configuration verified."
            if ok
            else "Add `bundle { language { enableSplit = false } }` inside `android {}` so in-app language switching works after Play Store AAB delivery!"
        ),
    }


def run_self_test() -> int:
    good = "android { bundle { language { enableSplit = false } } }"
    assert audit_aab_locale_splits(good, True)["ok"] is True
    assert audit_aab_locale_splits("android { compileSdk = 36 }", True)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 69, "aab_language_split_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit build.gradle(.kts) for Play Store AAB language split bugs.")
    ap.add_argument("--gradle", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.gradle:
        ap.print_help()
        return 0
    rep = audit_aab_locale_splits(args.gradle.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
