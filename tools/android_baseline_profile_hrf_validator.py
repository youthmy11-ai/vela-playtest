#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_baseline_profile_hrf_validator.py — Zero-Dependency Android Baseline Profile (`baseline-prof.txt`) Linter (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #34):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Validates Human-Readable Format (HRF) ART Baseline Profile rules (`src/main/baseline-prof.txt`):
  - Method rules: `[HSP]+Lpackage/Class;->methodName(Args)ReturnType`
  - Class rules: `Lpackage/Class;` (or wildcard `**`)
"""

import argparse
import json
import re
import sys
from pathlib import Path

CLASS_RULE_RE = re.compile(r"^\[?[HSP]*\]?L[A-Za-z0-9_/$*]+;$")
METHOD_RULE_RE = re.compile(r"^[HSP]+L[A-Za-z0-9_/$*]+;->[A-Za-z0-9_<>$*]+\([^)]*\)[A-Za-z0-9_/$;\[\]*]+$")


def validate_baseline_prof(text: str) -> dict:
    issues = []
    class_rules = 0
    method_rules = 0

    for line_no, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if "->" in line:
            if METHOD_RULE_RE.match(line):
                method_rules += 1
            else:
                issues.append({"line": line_no, "rule": "INVALID_METHOD_PROFILE_RULE", "severity": "ERROR", "detail": f"Malformed ART method rule: '{line}'"})
        else:
            if CLASS_RULE_RE.match(line):
                class_rules += 1
            else:
                issues.append({"line": line_no, "rule": "INVALID_CLASS_PROFILE_RULE", "severity": "ERROR", "detail": f"Malformed ART class descriptor: '{line}'"})

    return {
        "ok": len(issues) == 0,
        "class_rules": class_rules,
        "method_rules": method_rules,
        "issues": issues,
    }


def run_self_test() -> int:
    good = """# Vela cold-start baseline profile
Lcom/vela/arcade/MainActivity;
HSPLcom/vela/arcade/MainActivity;->onCreate(Landroid/os/Bundle;)V
PLcom/vela/arcade/engine/**;->*(*)V
"""
    r1 = validate_baseline_prof(good)
    assert r1["ok"] and r1["class_rules"] == 1 and r1["method_rules"] == 2, f"Unexpected r1: {r1}"

    bad = "XYZLcom/vela/Broken;->run()V\ncom.java.DotNotationNotAllowed"
    r2 = validate_baseline_prof(bad)
    assert not r2["ok"] and len(r2["issues"]) == 2, f"Unexpected r2: {r2}"
    print("SELF_TEST_OK", json.dumps({"methods": r1["method_rules"], "caught": len(r2["issues"])}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate Android ART baseline-prof.txt rules.")
    ap.add_argument("--input", type=Path, help="Path to baseline-prof.txt")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to baseline-prof.txt (or pass --self-test)")
    rep = validate_baseline_prof(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
