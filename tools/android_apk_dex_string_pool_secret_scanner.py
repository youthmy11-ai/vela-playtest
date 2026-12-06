#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_apk_dex_string_pool_secret_scanner.py — Zero-Dependency Binary DEX Hardcoded API Secret Scanner (MIT)
Scans raw classes.dex / .aab / .apk bytes for leaked cloud & AI API keys (AIza..., AKIA..., sk-..., ghp_...) before Play upload!
"""

import argparse
import json
import re
import sys
from pathlib import Path

SECRET_PATTERNS = {
    "GOOGLE_API_KEY": re.compile(rb"AIza[0-9A-Za-z\-_]{35}"),
    "AWS_ACCESS_KEY": re.compile(rb"AKIA[0-9A-Z]{16}"),
    "GITHUB_PAT": re.compile(rb"ghp_[0-9A-Za-z]{36}"),
    "OPENAI_SECRET": re.compile(rb"sk-[0-9A-Za-z]{32,}"),
}


def scan_binary_secrets(blob: bytes) -> dict:
    hits = []
    for name, rx in SECRET_PATTERNS.items():
        for m in rx.finditer(blob):
            val = m.group(0).decode("ascii", errors="ignore")
            hits.append({"type": name, "redacted": val[:6] + "..." + val[-4:]})
    return {"ok": len(hits) == 0, "leaks_detected": hits}


def run_self_test() -> int:
    assert scan_binary_secrets(b"dex\n035\x00clean_offline_game")["ok"] is True
    fake_aws = b"dex\n035\x00" + b"AKIA" + b"1234567890ABCDEF"
    assert scan_binary_secrets(fake_aws)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 93}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.file:
        ap.print_help()
        return 0
    rep = scan_binary_secrets(args.file.read_bytes())
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
