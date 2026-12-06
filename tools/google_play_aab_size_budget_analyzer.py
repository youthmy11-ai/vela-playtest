#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_aab_size_budget_analyzer.py — Zero-Dependency Android `.aab` / `.apk` Size Breakdown & Budget Analyzer (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #35):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Categorizes compressed & uncompressed byte budgets (`dex`, `res`, `assets`, `lib`, `meta`) inside `.aab` or `.apk`
against Google Play's 200 MB base-module limit and configurable CI size budgets!
"""

import argparse
import io
import json
import sys
import zipfile
from pathlib import Path

PLAY_BASE_LIMIT_BYTES = 200 * 1024 * 1024


def analyze_bundle_bytes(data: bytes, max_mb: float = 200.0) -> dict:
    buckets = {"dex": 0, "res": 0, "assets": 0, "lib": 0, "meta": 0, "other": 0}
    entries = []
    with zipfile.ZipFile(io.BytesIO(data), "r") as zf:
        for zi in zf.infolist():
            name = zi.filename
            csize = zi.compress_size
            entries.append((csize, name))
            if "/dex/" in name or name.endswith(".dex"):
                buckets["dex"] += csize
            elif "/res/" in name or name.startswith("res/") or name.endswith(".pb"):
                buckets["res"] += csize
            elif "/assets/" in name or name.startswith("assets/"):
                buckets["assets"] += csize
            elif "/lib/" in name or name.endswith(".so"):
                buckets["lib"] += csize
            elif name.startswith("META-INF/"):
                buckets["meta"] += csize
            else:
                buckets["other"] += csize

    entries.sort(reverse=True)
    total_compressed = sum(buckets.values())
    budget_bytes = int(max_mb * 1024 * 1024)
    ok = total_compressed <= min(budget_bytes, PLAY_BASE_LIMIT_BYTES)
    return {
        "ok": ok,
        "archive_bytes": len(data),
        "compressed_payload_bytes": total_compressed,
        "budget_bytes": budget_bytes,
        "buckets_bytes": buckets,
        "largest_entries": [{"name": n, "compressed_bytes": s} for s, n in entries[:10]],
    }


def run_self_test() -> int:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("base/dex/classes.dex", b"D" * 4096)
        zf.writestr("base/assets/level1.json", b"A" * 2048)
    r1 = analyze_bundle_bytes(buf.getvalue(), max_mb=10.0)
    assert r1["ok"] and r1["buckets_bytes"]["dex"] > 0 and r1["buckets_bytes"]["assets"] > 0
    r2 = analyze_bundle_bytes(buf.getvalue(), max_mb=0.000001)
    assert not r2["ok"]
    print("SELF_TEST_OK", json.dumps({"buckets": r1["buckets_bytes"], "budget_guard_works": not r2["ok"]}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Analyze Android AAB/APK category size breakdown & CI budget.")
    ap.add_argument("--input", type=Path, help="Path to .aab or .apk")
    ap.add_argument("--max-mb", type=float, default=200.0, help="Maximum allowed compressed MB (default: 200)")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to .aab or .apk (or pass --self-test)")
    rep = analyze_bundle_bytes(args.input.read_bytes(), max_mb=args.max_mb)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
