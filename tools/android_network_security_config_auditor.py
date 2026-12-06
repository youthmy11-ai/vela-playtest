#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_network_security_config_auditor.py — Zero-Dependency Android Network Security Config Auditor (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #31):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Audits `res/xml/network_security_config.xml` for:
  1. `cleartextTrafficPermitted="true"` on `<base-config>` or `<domain-config>`.
  2. `<certificates src="user"/>` placed outside `<debug-overrides>` (exposes production traffic to MITM proxies).
  3. `<pin-set>` blocks with fewer than 2 `<pin>` entries (missing backup pin required by Android docs).
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def audit_nsc_xml(xml_text: str) -> dict:
    issues = []
    root = ET.fromstring(xml_text)
    if root.tag != "network-security-config":
        return {"ok": False, "issues": [{"rule": "INVALID_ROOT", "severity": "ERROR", "detail": f"Expected <network-security-config>, got <{root.tag}>"}]}

    for cfg_tag in ("base-config", "domain-config"):
        for cfg in root.findall(cfg_tag):
            if cfg.attrib.get("cleartextTrafficPermitted", "").lower() == "true":
                issues.append({"rule": "CLEARTEXT_TRAFFIC_PERMITTED", "severity": "ERROR", "detail": f"<{cfg_tag}> enables cleartext HTTP traffic"})
            for cert in cfg.iter("certificates"):
                if cert.attrib.get("src") == "user":
                    issues.append({"rule": "PROD_TRUSTS_USER_CA", "severity": "ERROR", "detail": f"<{cfg_tag}> trusts user-installed CAs outside <debug-overrides>"})

    for pset in root.iter("pin-set"):
        pins = pset.findall("pin")
        if len(pins) < 2:
            issues.append({"rule": "MISSING_BACKUP_PIN", "severity": "WARN", "detail": f"<pin-set> has {len(pins)} pin(s); Android requires at least 1 backup pin (>=2 total)"})

    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "issues": issues}


def run_self_test() -> int:
    good = """<network-security-config>
      <base-config cleartextTrafficPermitted="false"/>
      <debug-overrides><trust-anchors><certificates src="user"/></trust-anchors></debug-overrides>
    </network-security-config>"""
    assert audit_nsc_xml(good)["ok"]

    bad = """<network-security-config>
      <base-config cleartextTrafficPermitted="true"><trust-anchors><certificates src="user"/></trust-anchors></base-config>
      <domain-config><domain includeSubdomains="true">api.example.com</domain><pin-set><pin digest="SHA-256">abc=</pin></pin-set></domain-config>
    </network-security-config>"""
    r_bad = audit_nsc_xml(bad)
    rules = {i["rule"] for i in r_bad["issues"]}
    assert not r_bad["ok"] and {"CLEARTEXT_TRAFFIC_PERMITTED", "PROD_TRUSTS_USER_CA", "MISSING_BACKUP_PIN"}.issubset(rules)
    print("SELF_TEST_OK", json.dumps({"caught": sorted(rules)}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Android network_security_config.xml.")
    ap.add_argument("--input", type=Path, help="Path to res/xml/network_security_config.xml")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to network_security_config.xml (or pass --self-test)")
    rep = audit_nsc_xml(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
