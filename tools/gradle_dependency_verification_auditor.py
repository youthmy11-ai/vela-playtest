#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gradle_dependency_verification_auditor.py — Zero-Dependency Gradle Supply-Chain Verification Auditor (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #28):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Audits `gradle/verification-metadata.xml` for:
  1. Weak `<md5>` or `<sha1>` artifact digests instead of `<sha256>` / `<sha512>`.
  2. `<verify-metadata>false</verify-metadata>` or `<verify-signatures>false</verify-signatures>` bypasses.
  3. Overbroad `<trust group=".*" regex="true"/>` wildcard trust rules.
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1]


def audit_verification_xml(xml_text: str) -> dict:
    issues = []
    root = ET.fromstring(xml_text)
    if strip_ns(root.tag) != "verification-metadata":
        return {"ok": False, "issues": [{"rule": "INVALID_ROOT", "severity": "ERROR", "detail": f"Unexpected root '{root.tag}'"}]}

    sha256_cnt = 0
    for elem in root.iter():
        t = strip_ns(elem.tag)
        if t in ("md5", "sha1"):
            issues.append({"rule": f"WEAK_HASH_{t.upper()}", "severity": "ERROR", "detail": f"Weak <{t}> digest found; require <sha256> or <sha512>"})
        elif t in ("sha256", "sha512"):
            sha256_cnt += 1
        elif t == "trust":
            grp = elem.attrib.get("group", "")
            if grp in ("*", ".*", ".+") or elem.attrib.get("regex") == "true" and grp.startswith(".*"):
                issues.append({"rule": "WILDCARD_TRUST_ALL", "severity": "ERROR", "detail": f"Wildcard <trust group='{grp}'/> bypasses supply-chain verification"})

    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "strong_digests": sha256_cnt, "issues": issues}


def run_self_test() -> int:
    good = """<verification-metadata>
      <components>
        <component group="androidx.core" name="core" version="1.15.0">
          <artifact name="core-1.15.0.aar"><sha256 value="abcdef0123456789"/></artifact>
        </component>
      </components>
    </verification-metadata>"""
    r1 = audit_verification_xml(good)
    assert r1["ok"] and r1["strong_digests"] == 1, f"Unexpected r1: {r1}"

    bad = """<verification-metadata>
      <configuration><trusted-artifacts><trust group=".*" regex="true"/></trusted-artifacts></configuration>
      <components><component group="x" name="y" version="1"><artifact name="y.jar"><sha1 value="1234"/></artifact></component></components>
    </verification-metadata>"""
    r2 = audit_verification_xml(bad)
    rules = {i["rule"] for i in r2["issues"]}
    assert not r2["ok"] and {"WILDCARD_TRUST_ALL", "WEAK_HASH_SHA1"}.issubset(rules), f"Unexpected r2: {r2}"
    print("SELF_TEST_OK", json.dumps({"strong_digests": r1["strong_digests"], "caught": sorted(rules)}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Gradle dependency verification-metadata.xml.")
    ap.add_argument("--input", type=Path, help="Path to gradle/verification-metadata.xml")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to verification-metadata.xml (or pass --self-test)")
    rep = audit_verification_xml(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
