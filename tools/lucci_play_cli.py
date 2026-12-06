#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lucci_play_cli.py — Unified Dispatcher for All 50+ Zero-Dependency Google Play & Android Preflight CLIs (MIT)
Lucci Digital Studio · https://youthmy11-ai.github.io/android-studio/
Mutual 14-Day Closed Test Swap (Vela Mini Games): https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent


def discover_tools() -> list[Path]:
    return sorted(
        p for p in TOOLS_DIR.glob("*.py")
        if p.name not in {"__init__.py", "lucci_play_cli.py"}
    )


def run_all_self_tests() -> int:
    tools = discover_tools()

    def _check_one(t: Path):
        proc = subprocess.run([sys.executable, str(t), "--self-test"], capture_output=True, text=True)
        return t, proc

    passed = 0
    failures = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        for t, proc in pool.map(_check_one, tools):
            if proc.returncode == 0:
                passed += 1
            else:
                failures.append({"tool": t.name, "rc": proc.returncode, "stderr": proc.stderr.strip()[:240]})
    print(json.dumps({
        "suite": "lucci-play-preflight",
        "total_tools": len(tools),
        "passed": passed,
        "failures": failures,
        "studio_url": "https://youthmy11-ai.github.io/android-studio/",
        "vela_1tap_playtest": "https://youthmy11-ai.github.io/vela-playtest/",
    }, indent=2))
    return 0 if not failures else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Unified runner for Lucci Digital Studio's 50+ Google Play & Android CLIs.")
    ap.add_argument("--list", action="store_true", help="List all available preflight CLI tools")
    ap.add_argument("--self-test", action="store_true", help="Run built-in self-test across every CLI in tools/")
    ap.add_argument("--run", metavar="TOOL_NAME", help="Execute a specific tool by filename stem")
    ap.add_argument("tool_args", nargs=argparse.REMAINDER, help="Arguments forwarded to --run TOOL_NAME")
    args = ap.parse_args()

    tools = discover_tools()
    if args.list:
        for idx, t in enumerate(tools, start=1):
            print(f"{idx:2d}. {t.stem}")
        print("\n🤝 Swap 14-Day Google Play Closed Testing: https://youthmy11-ai.github.io/vela-playtest/")
        return 0
    if args.self_test:
        return run_all_self_tests()
    if args.run:
        stem = args.run.removesuffix(".py")
        target = TOOLS_DIR / f"{stem}.py"
        if not target.is_file():
            print(f"Unknown tool '{args.run}'. Pass --list to view all {len(tools)} tools.", file=sys.stderr)
            return 2
        fwd = args.tool_args[1:] if args.tool_args and args.tool_args[0] == "--" else args.tool_args
        return subprocess.call([sys.executable, str(target), *fwd])

    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
