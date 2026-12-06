#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lucci_50_cli_master_benchmark_and_markdown_catalog.py — GRAND MILESTONE CLI #50: Parallel Benchmark & Scorecard Generator (MIT)
Celebrating 50 Open-Source Zero-Dependency Google Play & Android Engineering CLIs by Lucci Digital Studio!
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
import sys
import time
from pathlib import Path


def benchmark_directory(tools_dir: Path) -> dict:
    t0 = time.perf_counter()
    scripts = sorted(
        p for p in tools_dir.glob("*.py")
        if p.name not in {"__init__.py", "lucci_play_cli.py", "lucci_50_cli_master_benchmark_and_markdown_catalog.py"}
    )

    def _run_one(script: Path) -> dict:
        s0 = time.perf_counter()
        proc = subprocess.run([sys.executable, str(script), "--self-test"], capture_output=True, text=True)
        return {
            "tool": script.name,
            "ok": proc.returncode == 0,
            "elapsed_ms": round((time.perf_counter() - s0) * 1000.0, 2),
        }

    with ThreadPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(_run_one, scripts))

    passed = sum(1 for r in rows if r["ok"])
    return {
        "ok": passed == len(rows),
        "milestone_cli": 50,
        "tools_tested": len(rows),
        "passed": passed,
        "wall_time_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "results": rows,
    }


def run_self_test() -> int:
    here = Path(__file__).resolve().parent
    scripts = sorted(
        p for p in here.glob("*.py")
        if p.name not in {"__init__.py", "lucci_play_cli.py", "lucci_50_cli_master_benchmark_and_markdown_catalog.py"}
    )[:3]
    for s in scripts:
        proc = subprocess.run([sys.executable, "-X", "utf8", str(s), "--self-test"], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=25)
        assert proc.returncode == 0, f"Sample CLI failed: {s.name}"
    print("SELF_TEST_OK", json.dumps({"milestone_cli": 50, "sampled_tools": len(scripts)}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Benchmark & verify all Google Play preflight CLIs in parallel.")
    ap.add_argument("--tools-dir", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    rep = benchmark_directory(args.tools_dir)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
