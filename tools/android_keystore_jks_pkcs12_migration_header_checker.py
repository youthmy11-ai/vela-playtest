#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_keystore_jks_pkcs12_migration_header_checker.py — Zero-Password Keystore Binary Format Inspector (MIT)
Identifies proprietary Java KeyStore (.jks 0xFEEDFEED) vs standard RFC 7292 PKCS#12 (0x30 ASN.1 SEQUENCE) upload keystores
from the first 4 bytes alone—zero keystore password required!
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import struct
import sys
from pathlib import Path


def classify_keystore_bytes(head: bytes) -> dict:
    if len(head) < 4:
        return {"ok": False, "format": "UNKNOWN_TOO_SHORT"}
    magic = struct.unpack(">I", head[:4])[0]
    if magic == 0xFEEDFEED:
        return {
            "ok": False,
            "format": "LEGACY_JKS",
            "advice": "Migrate proprietary JKS to standard PKCS#12: keytool -importkeystore -srckeystore upload.jks -destkeystore upload.p12 -deststoretype pkcs12",
        }
    if magic == 0xCECECECE:
        return {"ok": False, "format": "LEGACY_JCEKS", "advice": "Migrate JCEKS to PKCS#12."}
    if head[0] == 0x30:
        return {"ok": True, "format": "PKCS12_ASN1_STANDARD", "advice": "Modern industry-standard PKCS#12 keystore header verified."}
    return {"ok": False, "format": "UNRECOGNIZED_HEADER"}


def run_self_test() -> int:
    assert classify_keystore_bytes(b"\xfe\xed\xfe\xed\x00\x00\x00\x02")["format"] == "LEGACY_JKS"
    assert classify_keystore_bytes(b"\x30\x82\x09\xc4\x02\x01\x03")["ok"] is True
    print("SELF_TEST_OK", json.dumps({"cli": 78, "keystore_header_format_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Inspect Android upload keystore binary format without password.")
    ap.add_argument("--keystore", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.keystore:
        ap.print_help()
        return 0
    with args.keystore.open("rb") as f:
        head = f.read(16)
    rep = classify_keystore_bytes(head)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
