#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_gradle_wrapper_jar_sha256_integrity_verifier.py — Gradle Wrapper Supply-Chain SHA-256 Pinning Auditor (MIT)
Audits gradle/wrapper/gradle-wrapper.properties to ensure HTTPS services.gradle.org origin and explicit 64-hex distributionSha256Sum!
"""

import argparse
import json
import re
import sys
from pathlib import Path

SHA256_HEX_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def audit_gradle_wrapper_props(props_text: str) -> dict:
    kv = {}
    for raw in (props_text or "").splitlines():
        line = raw.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            kv[k.strip()] = v.strip().replace("\\:", ":")
    dist_url = kv.get("distributionUrl", "")
    sha_pin = kv.get("distributionSha256Sum", "")
    https_ok = dist_url.startswith("https://services.gradle.org/distributions/")
    sha_ok = bool(SHA256_HEX_RE.match(sha_pin))
    return {"ok": https_ok and sha_ok, "https_official_origin": https_ok, "has_valid_sha256_pin": sha_ok}


def run_self_test() -> int:
    good = "distributionUrl=https\\://services.gradle.org/distributions/gradle-9.1.0-bin.zip\ndistributionSha256Sum=" + ("a" * 64)
    bad = "distributionUrl=http\\://evil.example/gradle.zip\n"
    assert audit_gradle_wrapper_props(good)["ok"] is True
    assert audit_gradle_wrapper_props(bad)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 94}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--props", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.props:
        ap.print_help()
        return 0
    rep = audit_gradle_wrapper_props(args.props.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
