#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_jetpack_datastore_protobuf_corruption_linter.py — Jetpack DataStore CorruptionHandler Crash Linter (MIT)
Audits Kotlin/Java DataStore builders (PreferenceDataStoreFactory.create / preferencesDataStore) to ensure
ReplaceFileCorruptionHandler is configured so corrupted disk blocks never trap users in startup crash loops.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
from pathlib import Path


def lint_datastore_code(code: str) -> dict:
    txt = code or ""
    uses_ds = any(k in txt for k in ("PreferenceDataStoreFactory.create", "DataStoreFactory.create", "preferencesDataStore("))
    has_handler = "ReplaceFileCorruptionHandler" in txt or "corruptionHandler" in txt
    ok = (not uses_ds) or has_handler
    return {"ok": ok, "uses_datastore": uses_ds, "has_corruption_handler": has_handler}


def run_self_test() -> int:
    assert lint_datastore_code("PreferenceDataStoreFactory.create(corruptionHandler = ReplaceFileCorruptionHandler { emptyPreferences() })")["ok"] is True
    assert lint_datastore_code("PreferenceDataStoreFactory.create { File('a') }")["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 73, "datastore_corruption_handler_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint Kotlin/Java Jetpack DataStore initialization for ReplaceFileCorruptionHandler.")
    ap.add_argument("--file", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.file:
        ap.print_help()
        return 0
    rep = lint_datastore_code(args.file.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
