#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gradle_libs_versions_toml_auditor.py — Zero-Dependency Gradle Version Catalog (`libs.versions.toml`) Auditor (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite:
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Checks `gradle/libs.versions.toml` without external TOML dependencies:
  1. Missing `version.ref` targets in `[libraries]` and `[plugins]`.
  2. Unused keys in `[versions]`.
  3. Non-reproducible dynamic `+` or `-SNAPSHOT` versions.
  4. Duplicate Maven `group:name` (`module`) coordinates across `[libraries]`.
"""

import argparse
import json
import re
import sys
from pathlib import Path

SECTION_RE = re.compile(r"^\s*\[([A-Za-z0-9_.-]+)\]\s*(?:#.*)?$")
KV_RE = re.compile(r"^\s*([A-Za-z0-9_-]+)\s*=\s*(.+?)\s*$")


def strip_inline_comment(val: str) -> str:
    in_quote = False
    q_char = ""
    for i, ch in enumerate(val):
        if ch in ('"', "'") and (i == 0 or val[i - 1] != "\\"):
            if not in_quote:
                in_quote = True
                q_char = ch
            elif ch == q_char:
                in_quote = False
        elif ch == "#" and not in_quote:
            return val[:i].strip()
    return val.strip()


def audit_version_catalog_text(toml_text: str) -> dict:
    section = ""
    versions: dict[str, tuple[int, str]] = {}
    used_refs: set[str] = set()
    seen_modules: dict[str, str] = {}
    issues: list[dict] = []

    for line_no, raw in enumerate(toml_text.splitlines(), start=1):
        clean = raw.strip()
        if not clean or clean.startswith("#"):
            continue
        sm = SECTION_RE.match(clean)
        if sm:
            section = sm.group(1).lower()
            continue
        km = KV_RE.match(raw)
        if not km:
            continue
        key, rhs = km.group(1), strip_inline_comment(km.group(2))

        if section == "versions":
            val = rhs.strip('"\'')
            if key in versions:
                issues.append({"line": line_no, "rule": "DUPLICATE_VERSION_KEY", "severity": "ERROR", "detail": f"Duplicate version key '{key}'"})
            versions[key] = (line_no, val)
            if "+" in val or "SNAPSHOT" in val.upper():
                issues.append({"line": line_no, "rule": "DYNAMIC_VERSION", "severity": "WARN", "detail": f"Dynamic/non-reproducible version '{key} = {val}'"})

        elif section in ("libraries", "plugins"):
            ref_m = re.search(r'version\.ref\s*=\s*["\']([^"\']+)["\']', rhs)
            if ref_m:
                ref_name = ref_m.group(1)
                used_refs.add(ref_name)
                if ref_name not in versions:
                    issues.append({
                        "line": line_no,
                        "rule": "MISSING_VERSION_REF",
                        "severity": "ERROR",
                        "detail": f"[{section}] '{key}' references undefined version.ref '{ref_name}'",
                    })
            ver_m = re.search(r'(?<!\.)version\s*=\s*["\']([^"\']+)["\']', rhs)
            if ver_m and ("+" in ver_m.group(1) or "SNAPSHOT" in ver_m.group(1).upper()):
                issues.append({
                    "line": line_no,
                    "rule": "DYNAMIC_INLINE_VERSION",
                    "severity": "WARN",
                    "detail": f"[{section}] '{key}' uses dynamic inline version '{ver_m.group(1)}'",
                })

            mod_m = re.search(r'module\s*=\s*["\']([^"\']+)["\']', rhs)
            grp_m = re.search(r'group\s*=\s*["\']([^"\']+)["\']', rhs)
            nam_m = re.search(r'name\s*=\s*["\']([^"\']+)["\']', rhs)
            coord = mod_m.group(1) if mod_m else (f"{grp_m.group(1)}:{nam_m.group(1)}" if grp_m and nam_m else "")
            if coord:
                if coord in seen_modules:
                    issues.append({
                        "line": line_no,
                        "rule": "DUPLICATE_MODULE_COORD",
                        "severity": "WARN",
                        "detail": f"Duplicate Maven coordinate '{coord}' in '{key}' (already in '{seen_modules[coord]}')",
                    })
                else:
                    seen_modules[coord] = key

    for v_key, (v_line, _v_val) in versions.items():
        if v_key not in used_refs:
            issues.append({
                "line": v_line,
                "rule": "UNUSED_VERSION_KEY",
                "severity": "INFO",
                "detail": f"Version key '{v_key}' is never referenced via version.ref",
            })

    has_errors = any(i["severity"] == "ERROR" for i in issues)
    return {
        "ok": not has_errors,
        "versions_count": len(versions),
        "modules_count": len(seen_modules),
        "issues": issues,
    }


def run_self_test() -> int:
    good = """
[versions]
agp = "9.0.1"
androidxCore = "1.15.0"

[libraries]
androidx-core = { module = "androidx.core:core-ktx", version.ref = "androidxCore" }

[plugins]
android-app = { id = "com.android.application", version.ref = "agp" }
"""
    r_good = audit_version_catalog_text(good)
    assert r_good["ok"] and len(r_good["issues"]) == 0, f"Unexpected issues on clean catalog: {r_good}"

    bad = """
[versions]
agp = "9.0.+"
unusedKey = "1.0.0"

[libraries]
lib-a = { module = "com.example:demo", version.ref = "missingRef" }
lib-b = { group = "com.example", name = "demo", version.ref = "agp" }
"""
    r_bad = audit_version_catalog_text(bad)
    rules = {i["rule"] for i in r_bad["issues"]}
    assert not r_bad["ok"], "Expected ok=False when MISSING_VERSION_REF is present"
    assert {"DYNAMIC_VERSION", "MISSING_VERSION_REF", "DUPLICATE_MODULE_COORD", "UNUSED_VERSION_KEY"}.issubset(rules), f"Missing rules: {rules}"
    print("SELF_TEST_OK", json.dumps({"good_ok": r_good["ok"], "bad_rules_caught": sorted(rules)}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Gradle libs.versions.toml offline.")
    ap.add_argument("--input", type=Path, help="Path to gradle/libs.versions.toml")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to an existing libs.versions.toml file (or pass --self-test)")
    res = audit_version_catalog_text(args.input.read_text(encoding="utf-8"))
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
