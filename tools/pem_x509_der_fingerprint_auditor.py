#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pem_x509_der_fingerprint_auditor.py — Zero-Dependency X.509 PEM/DER Certificate SHA-256 & Android assetlinks.json Generator CLI
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Computes exact colon-separated SHA-256 & SHA-1 certificate fingerprints from any PEM (-----BEGIN CERTIFICATE-----)
or raw DER .cer/.crt file using pure Python stdlib (base64 + hashlib), and generates a ready-to-deploy
/.well-known/assetlinks.json snippet for Android App Links verification!

Usage:
  python3 pem_x509_der_fingerprint_auditor.py --self-test
  python3 pem_x509_der_fingerprint_auditor.py --cert upload_cert.pem --package com.example.app
"""

import argparse
import base64
import hashlib
import json
import re
from pathlib import Path

PEM_BLOCK_RE = re.compile(r"-----BEGIN CERTIFICATE-----\s*([A-Za-z0-9+/=\s]+?)\s*-----END CERTIFICATE-----")


def decode_cert_bytes(raw: bytes) -> bytes:
    txt = raw.decode("ascii", errors="ignore")
    m = PEM_BLOCK_RE.search(txt)
    if m:
        b64 = re.sub(r"\s+", "", m.group(1))
        return base64.b64decode(b64)
    if raw and raw[0] == 0x30:  # ASN.1 SEQUENCE tag
        return raw
    raise ValueError("Input is neither a valid PEM CERTIFICATE block nor an ASN.1 DER SEQUENCE (0x30)")


def format_colon_hex(digest: bytes) -> str:
    return ":".join(f"{b:02X}" for b in digest)


def inspect_cert_bytes(raw: bytes, package_name: str = "com.vela.arcade") -> dict:
    der = decode_cert_bytes(raw)
    if len(der) < 32 or der[0] != 0x30:
        raise ValueError(f"Invalid ASN.1 DER certificate structure ({len(der)} bytes)")
    sha256_fp = format_colon_hex(hashlib.sha256(der).digest())
    sha1_fp = format_colon_hex(hashlib.sha1(der).digest())
    assetlinks = [
        {
            "relation": ["delegate_permission/common.handle_all_urls"],
            "target": {
                "namespace": "android_app",
                "package_name": package_name,
                "sha256_cert_fingerprints": [sha256_fp],
            },
        }
    ]
    return {
        "der_size_bytes": len(der),
        "sha256_fingerprint": sha256_fp,
        "sha1_fingerprint": sha1_fp,
        "assetlinks_json": assetlinks,
    }


def self_test() -> int:
    # Synthetic ASN.1 SEQUENCE test payload (0x30 + 48 deterministic bytes)
    der_sample = bytes([0x30, 0x30]) + bytes(range(48))
    pem_sample = (
        "-----BEGIN CERTIFICATE-----\n"
        + base64.encodebytes(der_sample).decode("ascii")
        + "-----END CERTIFICATE-----\n"
    ).encode("ascii")
    res = inspect_cert_bytes(pem_sample, "com.vela.arcade")
    assert res["der_size_bytes"] == 50
    assert len(res["sha256_fingerprint"].split(":")) == 32
    assert len(res["sha1_fingerprint"].split(":")) == 20
    assert res["assetlinks_json"][0]["target"]["package_name"] == "com.vela.arcade"
    print(json.dumps({"self_test": "PASS", "sha256_sample": res["sha256_fingerprint"][:29] + "..."}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Zero-dependency PEM/DER X.509 SHA-256 & Android assetlinks.json generator")
    ap.add_argument("--cert", help="Path to .pem, .crt, or .der certificate")
    ap.add_argument("--package", default="com.example.app", help="Android applicationId for assetlinks.json")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.cert:
        ap.error("Provide --cert or --self-test")
    res = inspect_cert_bytes(Path(args.cert).read_bytes(), args.package)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
