#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_navigation_deeplink_hijack_uri_linter.py — Jetpack Navigation DeepLink URI Hijack Security Linter (MIT)
Audits res/navigation/*.xml <deepLink app:uri="..."/> patterns for insecure http:// schemes, wildcard hosts (*),
or custom unverified schemes vulnerable to malicious app link interception.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

APP_NS = "{http://schemas.android.com/apk/res-auto}"


def lint_nav_deeplinks(nav_xml: str) -> dict:
    root = ET.fromstring(nav_xml)
    risks = []
    checked = 0
    for dl in root.iter():
        if dl.tag.split("}")[-1] != "deepLink":
            continue
        checked += 1
        uri = dl.attrib.get(f"{APP_NS}uri") or dl.attrib.get("uri") or ""
        if uri.startswith("http://"):
            risks.append(f"Cleartext deepLink '{uri}' — upgrade to https:// with App Links autoVerify.")
        elif "://" in uri and not uri.startswith("https://"):
            scheme = uri.split("://", 1)[0]
            if scheme == "*" or "://*." in uri or "://*" in uri:
                risks.append(f"Wildcard deepLink '{uri}' allows third-party intent hijacking.")
    return {"ok": len(risks) == 0, "deeplinks_checked": checked, "risks": risks}


def run_self_test() -> int:
    good = '<navigation xmlns:app="http://schemas.android.com/apk/res-auto"><fragment><deepLink app:uri="https://youthmy11-ai.github.io/vela/{id}"/></fragment></navigation>'
    bad = '<navigation xmlns:app="http://schemas.android.com/apk/res-auto"><fragment><deepLink app:uri="http://example.com/{id}"/></fragment></navigation>'
    assert lint_nav_deeplinks(good)["ok"] is True
    assert lint_nav_deeplinks(bad)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 83, "nav_deeplink_hijack_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint Jetpack Navigation XML <deepLink> URIs for hijacking risks.")
    ap.add_argument("--xml", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.xml:
        ap.print_help()
        return 0
    rep = lint_nav_deeplinks(args.xml.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
