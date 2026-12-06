#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
idn_homograph_domain_auditor.py — Zero-Dependency IDN Mixed-Script Phishing Detector & RFC 1035 DNS Wire Encoder CLI
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Detects Cyrillic/Greek/Latin mixed-script homograph spoofing in URLs/domains (using unicodedata + codecs 'idna')
and generates exact hexadecimal RFC 1035 DNS A-record wire query packets with zero third-party packages!

Usage:
  python3 idn_homograph_domain_auditor.py --self-test
  python3 idn_homograph_domain_auditor.py --url https://play.google.com
"""

import argparse
import json
import unicodedata
from urllib.parse import urlparse


def build_dns_wire_hex(ascii_domain: str, qtype: int = 1) -> str:
    buf = bytearray([0x13, 0x37, 0x01, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])
    for lbl in ascii_domain.strip(".").split("."):
        if not lbl:
            continue
        b = lbl.encode("ascii")
        buf.append(len(b) & 0x3F)
        buf.extend(b)
    buf.extend([0x00, (qtype >> 8) & 0xFF, qtype & 0xFF, 0x00, 0x01])
    return " ".join(f"{x:02X}" for x in buf)


def inspect_domain(raw: str) -> dict:
    s = raw.strip()
    host = (urlparse(s).hostname if "://" in s else s.split("/")[0].split(":")[0]) or ""
    host = host.lower().strip()
    scripts = set()
    for ch in host:
        if ch.isalpha():
            nm = unicodedata.name(ch, "")
            if "LATIN" in nm:
                scripts.add("LATIN")
            elif "CYRILLIC" in nm:
                scripts.add("CYRILLIC")
            elif "GREEK" in nm:
                scripts.add("GREEK")
            else:
                scripts.add("OTHER")

    puny = host.encode("idna").decode("ascii") if host else ""
    warnings = []
    if len(scripts) > 1:
        warnings.append(f"CRITICAL: Mixed-script IDN homograph detected ({sorted(scripts)})")
    if "xn--" in puny:
        warnings.append(f"Punycode IDN label active: {puny}")

    return {
        "safe": len(warnings) == 0,
        "input_host": host,
        "punycode_ascii": puny,
        "scripts": sorted(scripts),
        "warnings": warnings,
        "rfc1035_a_query_hex": build_dns_wire_hex(puny or "example.com", 1),
    }


def self_test() -> int:
    ok = inspect_domain("https://play.google.com/apps/testing/com.vela.arcade")
    assert ok["safe"] and ok["punycode_ascii"] == "play.google.com", ok

    spoof = inspect_domain("https://p\u0430ypal.com/login")
    assert not spoof["safe"] and spoof["punycode_ascii"].startswith("xn--"), spoof
    print(json.dumps({"self_test": "PASS", "caught_cyrillic_spoof": spoof["punycode_ascii"]}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Zero-dependency IDN homograph & RFC 1035 DNS wire packet inspector")
    ap.add_argument("--url", help="URL or hostname to inspect")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.url:
        ap.error("Provide --url or --self-test")
    res = inspect_domain(args.url)
    print(json.dumps(res, indent=2))
    return 0 if res["safe"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
