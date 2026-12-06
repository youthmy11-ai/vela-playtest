#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_ad_network_mediation_app_ads_deduplicator.py — IAB app-ads.txt Multi-Network Deduplicator & Linter (MIT)
Validates IAB Tech Lab app-ads.txt records (domain, pub-id, DIRECT|RESELLER, optional cert-authority-id) and detects duplicates!
"""

import argparse
import json
import sys
from pathlib import Path


def lint_app_ads_lines(text: str) -> dict:
    seen = set()
    duplicates = 0
    invalid_lines = []
    valid_count = 0
    for idx, raw in enumerate((text or "").splitlines(), start=1):
        clean = raw.split("#", 1)[0].strip()
        if not clean or "=" in clean:
            continue
        parts = [p.strip() for p in clean.split(",")]
        if len(parts) not in (3, 4) or parts[2].upper() not in ("DIRECT", "RESELLER") or "." not in parts[0]:
            invalid_lines.append({"line": idx, "raw": raw[:80]})
            continue
        key = (parts[0].lower(), parts[1], parts[2].upper())
        if key in seen:
            duplicates += 1
        else:
            seen.add(key)
            valid_count += 1
    return {"ok": len(invalid_lines) == 0, "unique_valid_entries": valid_count, "duplicates_found": duplicates, "invalid_lines": invalid_lines}


def run_self_test() -> int:
    good = "google.com, pub-6777854913199706, DIRECT, f08c47fec0942fa0\n"
    bad = "google.com, pub-6777854913199706, INVALID_REL\n"
    assert lint_app_ads_lines(good)["ok"] is True
    assert lint_app_ads_lines(bad)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 97}))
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
    rep = lint_app_ads_lines(args.file.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
