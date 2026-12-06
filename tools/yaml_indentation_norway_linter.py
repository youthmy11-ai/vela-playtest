#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
yaml_indentation_norway_linter.py — Zero-Dependency YAML Indentation, Tab & "Norway Problem" Bare-Boolean Auditor CLI
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Catches subtle CI-breaking bugs in GitHub Actions (.github/workflows/*.yml), Fastlane, and Docker Compose files
using Python 3.9+ standard library only:
  1. Hard TAB ('\\t') indentation (illegal in YAML 1.2).
  2. Duplicate sibling keys at root indentation.
  3. Unquoted YAML 1.1 "Norway Problem" country/toggle scalars (NO, OFF, ON, YES) that silently parse as booleans!

Usage:
  python3 yaml_indentation_norway_linter.py --self-test
  python3 yaml_indentation_norway_linter.py --input .github/workflows/android.yml
"""

import argparse
import json
import re
from pathlib import Path

NORWAY_SCALARS = {"no", "off", "on", "yes", "y", "n"}
KV_RE = re.compile(r"^([ ]*)([A-Za-z0-9_.-]+)\s*:\s*(.*)$")


def lint_yaml_text(text: str) -> dict:
    errors = []
    warnings = []
    root_keys = set()

    for ln_no, raw in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        leading = raw[: len(raw) - len(raw.lstrip("\t "))]
        if "\t" in leading:
            errors.append(f"Line {ln_no}: Hard TAB character in indentation (YAML requires spaces)")
        m = KV_RE.match(raw)
        if not m:
            continue
        indent, key, val = len(m.group(1)), m.group(2), m.group(3).strip()
        if indent % 2 != 0:
            warnings.append(f"Line {ln_no}: Odd indentation ({indent} spaces) on '{key}'")
        if indent == 0:
            if key in root_keys:
                errors.append(f"Line {ln_no}: Duplicate root key '{key}'")
            root_keys.add(key)
        # Strip inline comment if unquoted
        if val and val[0] not in ("'", '"') and " #" in val:
            val = val.split(" #", 1)[0].strip()
        if val.lower() in NORWAY_SCALARS:
            warnings.append(f"Line {ln_no}: Unquoted '{val}' on '{key}' triggers YAML 1.1 Norway boolean coercion — quote as \"{val}\"")

    return {"ok": len(errors) == 0, "errors": errors, "warnings": warnings}


def self_test() -> int:
    clean = 'name: Android CI\non_push: "on"\njobs:\n  build:\n    runs-on: ubuntu-latest\n'
    r_ok = lint_yaml_text(clean)
    assert r_ok["ok"] and not r_ok["warnings"], r_ok

    bad = "name: Broken\n\tsteps: bad_tab\ncountry: NO\nname: Duplicate\n"
    r_bad = lint_yaml_text(bad)
    assert not r_bad["ok"] and len(r_bad["errors"]) == 2 and len(r_bad["warnings"]) == 1, r_bad
    print(json.dumps({"self_test": "PASS", "caught_tabs_and_duplicates": len(r_bad["errors"]), "caught_norway_scalar": True}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Zero-dependency YAML tab, duplicate-key & Norway-boolean linter")
    ap.add_argument("--input", help="Path to .yml / .yaml file")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.input:
        ap.error("Provide --input or --self-test")
    res = lint_yaml_text(Path(args.input).read_text(encoding="utf-8"))
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
