#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lucci_100_cli_century_megapack_manifest_and_badge_generator.py — GRAND CENTURY CLI #100: 100-Tool SHA-256 Inventory & SVG Badge (MIT)
Celebrates 100 Open-Source Zero-Dependency Google Play & Android Preflight CLIs by Lucci Digital Studio!
  - 100-CLI Catalog: https://youthmy11-ai.github.io/android-studio/cli-100-catalog.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path


def build_century_badge_svg(count: int = 100) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="248" height="24" role="img" aria-label="Lucci Play CLIs: 100 MIT">'
        '<rect width="140" height="24" rx="4" fill="#1e1b4b"/>'
        '<rect x="140" width="108" height="24" rx="4" fill="#10b981"/>'
        '<g fill="#fff" font-family="Verdana,sans-serif" font-size="11" font-weight="bold">'
        '<text x="10" y="16">Lucci Play Preflight</text>'
        f'<text x="150" y="16">{count} MIT CLIs</text>'
        '</g></svg>'
    )


def inventory_tools(tools_dir: Path) -> dict:
    items = []
    for p in sorted(tools_dir.glob("*.py")):
        if p.name in {"__init__.py", "lucci_play_cli.py"}:
            continue
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        items.append({"name": p.name, "bytes": p.stat().st_size, "sha256": sha})
    return {"milestone_cli": 100, "count": len(items), "badge_svg": build_century_badge_svg(len(items)), "tools": items}


def run_self_test() -> int:
    svg = build_century_badge_svg(100)
    assert "100 MIT CLIs" in svg and svg.startswith("<svg"), svg
    print("SELF_TEST_OK", json.dumps({"grand_century_cli": 100, "svg_badge_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate SHA-256 manifest & SVG badge for Lucci's 100 Google Play CLIs.")
    ap.add_argument("--tools-dir", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    print(json.dumps(inventory_tools(args.tools_dir), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
