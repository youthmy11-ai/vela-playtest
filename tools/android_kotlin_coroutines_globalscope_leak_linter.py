#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_kotlin_coroutines_globalscope_leak_linter.py — Kotlin Coroutines GlobalScope Memory Leak Linter (MIT)
Scans Kotlin files for unstructured GlobalScope.launch / GlobalScope.async anti-patterns that leak Activities/ViewModels
and recommends structured viewModelScope or lifecycleScope replacements.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
from pathlib import Path

GLOBALSCOPE_RE = re.compile(r"\bGlobalScope\s*\.\s*(launch|async)\b")


def lint_globalscope(kotlin_code: str) -> dict:
    leaks = []
    for m in GLOBALSCOPE_RE.finditer(kotlin_code or ""):
        ln = kotlin_code.count("\n", 0, m.start()) + 1
        leaks.append({"line": ln, "builder": m.group(1), "fix": "Use viewModelScope, lifecycleScope, or an injected application CoroutineScope."})
    return {"ok": len(leaks) == 0, "globalscope_leaks": leaks}


def run_self_test() -> int:
    assert lint_globalscope("viewModelScope.launch { loadData() }")["ok"] is True
    assert lint_globalscope("GlobalScope.launch { leakActivity() }")["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 89, "coroutines_globalscope_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint Kotlin source files for GlobalScope.launch/async leaks.")
    ap.add_argument("--file", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.file:
        ap.print_help()
        return 0
    rep = lint_globalscope(args.file.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
