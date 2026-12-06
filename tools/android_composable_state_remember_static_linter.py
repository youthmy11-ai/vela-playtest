#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_composable_state_remember_static_linter.py — Jetpack Compose Unremembered `mutableStateOf` Static Linter (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #48):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
from pathlib import Path

STATE_CALL_RE = re.compile(r"\b(?:mutableStateOf|mutableIntStateOf|mutableStateListOf)\s*\(")
REMEMBER_RE = re.compile(r"\bremember(?:Saveable)?\b")


def lint_compose_kotlin(kt_text: str) -> dict:
    issues = []
    in_composable = False
    brace_depth = 0
    for line_no, line in enumerate(kt_text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("@Composable"):
            in_composable = True
            brace_depth = 0
            continue
        if in_composable:
            brace_depth += line.count("{") - line.count("}")
            if STATE_CALL_RE.search(line) and not REMEMBER_RE.search(line):
                issues.append({
                    "line": line_no,
                    "rule": "UNREMEMBERED_MUTABLE_STATE_IN_COMPOSABLE",
                    "severity": "ERROR",
                    "detail": f"mutableStateOf allocated directly inside @Composable without remember {{ ... }}: '{stripped[:72]}'",
                })
            if brace_depth <= 0 and "}" in line:
                in_composable = False
    return {"ok": len(issues) == 0, "issues": issues}


def run_self_test() -> int:
    good = "@Composable\nfun Counter() {\n  var n by remember { mutableStateOf(0) }\n}\n"
    assert lint_compose_kotlin(good)["ok"]
    bad = "@Composable\nfun Broken() {\n  val n = mutableStateOf(0)\n}\n"
    assert not lint_compose_kotlin(bad)["ok"]
    print("SELF_TEST_OK", json.dumps({"cli": 48}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint Jetpack Compose Kotlin files for unremembered mutableStateOf.")
    ap.add_argument("--input", type=Path, help="Path to .kt file")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to .kt file (or pass --self-test)")
    rep = lint_compose_kotlin(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
