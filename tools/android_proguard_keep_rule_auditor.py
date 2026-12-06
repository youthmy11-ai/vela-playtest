#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_proguard_keep_rule_auditor.py — Zero-Dependency Android R8 / ProGuard Rule Auditor (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite:
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Audits `proguard-rules.pro` files offline for:
  1. Overbroad `-keep class ** { *; }` rules that silently defeat R8 shrinking and bloat `.aab` size.
  2. Global `-dontshrink` / `-dontoptimize` flags left over from debug troubleshooting.
  3. Unbalanced `{` / `}` braces in class member specifications.
  4. Missing `SourceFile,LineNumberTable` attribute preservation when obfuscating Play Console builds.
"""

import argparse
import json
import re
import sys
from pathlib import Path


def audit_proguard_rules(text: str) -> dict:
    issues = []
    brace_depth = 0
    has_line_table = False

    for line_no, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        brace_depth += line.count("{") - line.count("}")
        if brace_depth < 0:
            issues.append({"line": line_no, "rule": "UNBALANCED_BRACES", "severity": "ERROR", "detail": "Closing '}' without matching '{'"})
            brace_depth = 0

        if re.search(r"^-dontshrink\b", line):
            issues.append({"line": line_no, "rule": "GLOBAL_DONTSHRINK", "severity": "WARN", "detail": "'-dontshrink' disables R8 dead-code elimination across the entire app"})
        if re.search(r"^-dontoptimize\b", line):
            issues.append({"line": line_no, "rule": "GLOBAL_DONTOPTIMIZE", "severity": "INFO", "detail": "'-dontoptimize' disables R8 bytecode inlining/optimizations"})
        if re.search(r"^-keep\s+class\s+\*\*(\s*\{|\s*$)", line):
            issues.append({"line": line_no, "rule": "OVERBROAD_KEEP_ALL", "severity": "ERROR", "detail": "Overbroad '-keep class **' retains every class and bloats DEX/AAB size"})
        if "LineNumberTable" in line and "-keepattributes" in line:
            has_line_table = True

    if brace_depth != 0:
        issues.append({"line": len(text.splitlines()), "rule": "UNCLOSED_BRACE", "severity": "ERROR", "detail": f"Unclosed '{{' block at EOF (depth={brace_depth})"})

    has_errors = any(i["severity"] == "ERROR" for i in issues)
    return {
        "ok": not has_errors,
        "preserves_line_numbers": has_line_table,
        "issues": issues,
    }


def run_self_test() -> int:
    clean = """
# Preserve crash stack trace line numbers for Play Console
-keepattributes SourceFile,LineNumberTable
-keep class com.vela.arcade.bridge.JsBridge {
    public void onScore(int);
}
"""
    r1 = audit_proguard_rules(clean)
    assert r1["ok"] and r1["preserves_line_numbers"] and len(r1["issues"]) == 0, f"Unexpected r1: {r1}"

    bad = """
-dontshrink
-keep class ** { *; }
-keep class com.example.Broken {
"""
    r2 = audit_proguard_rules(bad)
    rules = {i["rule"] for i in r2["issues"]}
    assert not r2["ok"] and {"GLOBAL_DONTSHRINK", "OVERBROAD_KEEP_ALL", "UNCLOSED_BRACE"}.issubset(rules), f"Unexpected r2: {r2}"
    print("SELF_TEST_OK", json.dumps({"clean_ok": r1["ok"], "caught": sorted(rules)}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Android R8 / ProGuard rules offline.")
    ap.add_argument("--input", type=Path, help="Path to proguard-rules.pro")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to an existing proguard-rules.pro file (or pass --self-test)")
    rep = audit_proguard_rules(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
