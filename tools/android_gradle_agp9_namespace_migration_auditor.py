#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_gradle_agp9_namespace_migration_auditor.py — Android Gradle Plugin 8/9 Namespace & Manifest Migration Auditor (MIT)
Catches AGP 8.0+/9.0+ build failures caused by legacy package="..." attributes in AndroidManifest.xml
or missing namespace declarations in module build.gradle / build.gradle.kts.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NAMESPACE_RE = re.compile(r"""\bnamespace\s*(?:=|\s)\s*['"]([^'"]+)['"]""")


def audit_agp9_namespace(manifest_xml: str, gradle_text: str) -> dict:
    root = ET.fromstring(manifest_xml)
    legacy_pkg = root.attrib.get("package")
    ns_match = NAMESPACE_RE.search(gradle_text)
    gradle_ns = ns_match.group(1) if ns_match else None

    issues = []
    if legacy_pkg:
        issues.append(f'Remove deprecated package="{legacy_pkg}" from <manifest> (disallowed in AGP 8/9+).')
    if not gradle_ns:
        issues.append('Declare namespace = "com.example.app" inside the android { ... } block of build.gradle(.kts).')

    return {
        "ok": len(issues) == 0,
        "gradle_namespace": gradle_ns,
        "legacy_manifest_package": legacy_pkg,
        "issues": issues,
    }


def run_self_test() -> int:
    ok_res = audit_agp9_namespace('<manifest/>', 'android {\n  namespace "com.vela.arcade"\n}')
    assert ok_res["ok"] and ok_res["gradle_namespace"] == "com.vela.arcade", ok_res

    bad_res = audit_agp9_namespace('<manifest package="com.legacy.app"/>', 'android {\n  compileSdk 36\n}')
    assert not bad_res["ok"] and len(bad_res["issues"]) == 2, bad_res
    print("SELF_TEST_OK", json.dumps({"cli": 55, "agp9_namespace_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit AndroidManifest.xml and build.gradle(.kts) for AGP 9 namespace compliance.")
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--gradle", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.manifest or not args.gradle:
        ap.print_help()
        return 0
    rep = audit_agp9_namespace(args.manifest.read_text(encoding="utf-8"), args.gradle.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
