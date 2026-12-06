#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_compose_lazycolumn_missing_key_linter.py — Jetpack Compose LazyColumn / LazyRow Stable Key Linter (MIT)
Scans Kotlin Compose files for items(list) / itemsIndexed(list) calls missing `key =` parameters, preventing full-list
recomposition jank and corrupted item state on insertions/deletions.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
from pathlib import Path

ITEMS_CALL_RE = re.compile(r"\b(?:items|itemsIndexed)\s*\(([^)]*)\)")


def lint_lazy_keys(kotlin_code: str) -> dict:
    missing = []
    keyed = 0
    for m in ITEMS_CALL_RE.finditer(kotlin_code or ""):
        params = m.group(1)
        ln = kotlin_code.count("\n", 0, m.start()) + 1
        if "key" in params:
            keyed += 1
        else:
            missing.append({"line": ln, "params": params.strip()[:80]})
    return {"ok": len(missing) == 0, "keyed_calls": keyed, "missing_key_calls": missing}


def run_self_test() -> int:
    assert lint_lazy_keys("LazyColumn { items(users, key = { it.id }) { UserRow(it) } }")["ok"] is True
    assert lint_lazy_keys("LazyColumn { items(users) { UserRow(it) } }")["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 84, "compose_lazy_key_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint Kotlin Jetpack Compose LazyColumn items() for stable keys.")
    ap.add_argument("--file", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.file:
        ap.print_help()
        return 0
    rep = lint_lazy_keys(args.file.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
