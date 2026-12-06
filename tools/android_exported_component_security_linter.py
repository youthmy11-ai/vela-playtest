#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_exported_component_security_linter.py — Android 12+ `android:exported` & Unprotected Provider Auditor (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #36):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Audits `AndroidManifest.xml` for:
  1. `<activity>`, `<service>`, or `<receiver>` with `<intent-filter>` missing explicit `android:exported` (INSTALL_PARSE_FAILED_MANIFEST_MALFORMED on Android 12+).
  2. `<provider android:exported="true">` without read/write `android:permission` protection (SQL injection / file traversal surface).
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


def audit_exported_components(xml_text: str) -> dict:
    issues = []
    root = ET.fromstring(xml_text)
    app = root.find("application")
    if app is None:
        return {"ok": True, "issues": []}

    for tag in ("activity", "activity-alias", "service", "receiver"):
        for comp in app.findall(tag):
            cname = comp.attrib.get(ANDROID_NS + "name", f"<{tag}>")
            has_filter = comp.find("intent-filter") is not None
            exported = comp.attrib.get(ANDROID_NS + "exported")
            if has_filter and exported is None:
                issues.append({
                    "component": cname,
                    "rule": "MISSING_ANDROID12_EXPORTED",
                    "severity": "ERROR",
                    "detail": f"{cname} has <intent-filter> without explicit android:exported='true|false' (fails install on Android 12+)",
                })

    for prov in app.findall("provider"):
        cname = prov.attrib.get(ANDROID_NS + "name", "<provider>")
        if prov.attrib.get(ANDROID_NS + "exported") == "true":
            has_perm = any(
                prov.attrib.get(ANDROID_NS + p)
                for p in ("permission", "readPermission", "writePermission")
            )
            if not has_perm:
                issues.append({
                    "component": cname,
                    "rule": "UNPROTECTED_EXPORTED_PROVIDER",
                    "severity": "ERROR",
                    "detail": f"ContentProvider {cname} is exported='true' with zero permission guard!",
                })

    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "issues": issues}


def run_self_test() -> int:
    good = """<manifest xmlns:android="http://schemas.android.com/apk/res/android">
      <application><activity android:name=".Main" android:exported="true"><intent-filter/></activity></application>
    </manifest>"""
    assert audit_exported_components(good)["ok"]

    bad = """<manifest xmlns:android="http://schemas.android.com/apk/res/android">
      <application>
        <receiver android:name=".BootRx"><intent-filter/></receiver>
        <provider android:name=".OpenProv" android:authorities="x.y" android:exported="true"/>
      </application>
    </manifest>"""
    r_bad = audit_exported_components(bad)
    rules = {i["rule"] for i in r_bad["issues"]}
    assert not r_bad["ok"] and {"MISSING_ANDROID12_EXPORTED", "UNPROTECTED_EXPORTED_PROVIDER"}.issubset(rules)
    print("SELF_TEST_OK", json.dumps({"caught": sorted(rules)}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit AndroidManifest.xml for Android 12+ exported & Provider security.")
    ap.add_argument("--input", type=Path, help="Path to AndroidManifest.xml")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to AndroidManifest.xml (or pass --self-test)")
    rep = audit_exported_components(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
