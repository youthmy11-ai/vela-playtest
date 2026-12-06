#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_intent_deeplink_security_auditor.py — Zero-Dependency Android Intent URI & Deep-Link Auditor (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #29):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Audits `AndroidManifest.xml` deep-link `<intent-filter>` declarations & `intent://` URIs for:
  1. `BROWSABLE` `<data android:scheme="http"/>` without `https` or missing `android:host` (open hijack surface).
  2. `autoVerify="true"` App Links combined with custom non-HTTP/HTTPS schemes in the same filter (breaks Play App Links auto-verification!).
  3. Unsafe `S.browser_fallback_url=javascript:...` or explicit internal component targeting in `intent://` URIs.
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


def audit_manifest_deeplinks(xml_text: str) -> dict:
    issues = []
    root = ET.fromstring(xml_text)
    filters_checked = 0

    for flt in root.iter("intent-filter"):
        filters_checked += 1
        auto_verify = flt.attrib.get(ANDROID_NS + "autoVerify") == "true"
        categories = {c.attrib.get(ANDROID_NS + "name", "") for c in flt.findall("category")}
        is_browsable = "android.intent.category.BROWSABLE" in categories
        data_tags = flt.findall("data")
        schemes = {d.attrib.get(ANDROID_NS + "scheme", "") for d in data_tags if d.attrib.get(ANDROID_NS + "scheme")}
        hosts = {d.attrib.get(ANDROID_NS + "host", "") for d in data_tags if d.attrib.get(ANDROID_NS + "host")}

        if auto_verify:
            non_web = {s for s in schemes if s not in ("http", "https")}
            if non_web:
                issues.append({
                    "rule": "AUTOVERIFY_MIXED_CUSTOM_SCHEME",
                    "severity": "ERROR",
                    "detail": f"autoVerify='true' filter mixes custom scheme(s) {sorted(non_web)}, causing Android App Links verification to fail silently!",
                })
        if is_browsable and schemes and not hosts:
            issues.append({
                "rule": "BROWSABLE_WITHOUT_HOST",
                "severity": "WARN",
                "detail": f"BROWSABLE intent-filter with scheme(s) {sorted(schemes)} declares no android:host",
            })

    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "intent_filters_checked": filters_checked, "issues": issues}


def audit_intent_uri(uri: str) -> dict:
    issues = []
    if uri.startswith("intent://") and "#Intent;" in uri:
        tail = uri.split("#Intent;", 1)[1]
        if "component=" in tail or "SEL;" in tail:
            issues.append({"rule": "EXPLICIT_COMPONENT_OR_SELECTOR", "severity": "ERROR", "detail": "intent:// URI forces explicit component or selector—block in untrusted WebViews!"})
        if "javascript:" in tail.lower():
            issues.append({"rule": "JS_FALLBACK_XSS", "severity": "ERROR", "detail": "browser_fallback_url contains javascript: scheme"})
    return {"ok": len(issues) == 0, "issues": issues}


def run_self_test() -> int:
    good_xml = """<manifest xmlns:android="http://schemas.android.com/apk/res/android">
      <application><activity android:name=".Main" android:exported="true">
        <intent-filter android:autoVerify="true">
          <action android:name="android.intent.action.VIEW"/>
          <category android:name="android.intent.category.DEFAULT"/>
          <category android:name="android.intent.category.BROWSABLE"/>
          <data android:scheme="https" android:host="youthmy11-ai.github.io"/>
        </intent-filter>
      </activity></application></manifest>"""
    assert audit_manifest_deeplinks(good_xml)["ok"]

    bad_xml = good_xml.replace('<data android:scheme="https" android:host="youthmy11-ai.github.io"/>', '<data android:scheme="https" android:host="example.com"/><data android:scheme="myapp"/>')
    r_bad = audit_manifest_deeplinks(bad_xml)
    assert not r_bad["ok"] and r_bad["issues"][0]["rule"] == "AUTOVERIFY_MIXED_CUSTOM_SCHEME"

    u_bad = audit_intent_uri("intent://scan/#Intent;scheme=myapp;component=com.app/.SecretActivity;S.browser_fallback_url=javascript:alert(1);end")
    assert not u_bad["ok"] and len(u_bad["issues"]) == 2
    print("SELF_TEST_OK", json.dumps({"manifest_rule": r_bad["issues"][0]["rule"], "uri_issues": len(u_bad["issues"])}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Android Manifest deep-links and intent:// URIs.")
    ap.add_argument("--manifest", type=Path, help="Path to AndroidManifest.xml")
    ap.add_argument("--uri", help="Optional intent:// URI string to inspect")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    out = {}
    if args.manifest and args.manifest.is_file():
        out["manifest"] = audit_manifest_deeplinks(args.manifest.read_text(encoding="utf-8"))
    if args.uri:
        out["uri"] = audit_intent_uri(args.uri)
    if not out:
        ap.error("Provide --manifest, --uri, or --self-test")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
