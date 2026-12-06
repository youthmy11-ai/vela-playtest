#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lucci_75_cli_junit_xml_ci_report_generator.py — MILESTONE CLI #75: JUnit XML CI Test Suite Reporter (MIT)
Executes Lucci Google Play preflight self-tests in parallel and outputs standard JUnit XML (<testsuite>/<testcase>)
for GitHub Actions, GitLab CI, Jenkins, and Bitrise native CI dashboards!
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
import sys
import time
import xml.sax.saxutils as saxutils
from pathlib import Path

SKIP_NAMES = {
    "__init__.py",
    "lucci_play_cli.py",
    "lucci_50_cli_master_benchmark_and_markdown_catalog.py",
    "lucci_75_cli_junit_xml_ci_report_generator.py",
}


def build_junit_xml(rows: list[dict], total_sec: float) -> str:
    failures = sum(1 for r in rows if not r["ok"])
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<testsuite name="lucci-play-preflight" tests="{len(rows)}" failures="{failures}" time="{total_sec:.3f}">',
    ]
    for r in rows:
        nm = saxutils.escape(r["name"])
        lines.append(f'  <testcase classname="lucci.play.cli" name="{nm}" time="{r["sec"]:.3f}">')
        if not r["ok"]:
            err = saxutils.escape(r.get("stderr", "non-zero exit"))
            lines.append(f'    <failure message="CLI self-test failed">{err}</failure>')
        lines.append("  </testcase>")
    lines.append("</testsuite>")
    return "\n".join(lines)


def run_self_test() -> int:
    xml_out = build_junit_xml([{"name": "android_16kb_play_preflight", "ok": True, "sec": 0.042}], 0.042)
    assert '<testsuite name="lucci-play-preflight" tests="1" failures="0"' in xml_out, xml_out
    print("SELF_TEST_OK", json.dumps({"milestone_cli": 75, "junit_xml_reporter_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Run Lucci Android CLIs and emit JUnit XML report.")
    ap.add_argument("--tools-dir", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()

    t0 = time.perf_counter()
    scripts = sorted(p for p in args.tools_dir.glob("*.py") if p.name not in SKIP_NAMES)

    def _one(p: Path) -> dict:
        s0 = time.perf_counter()
        proc = subprocess.run([sys.executable, str(p), "--self-test"], capture_output=True, text=True)
        return {"name": p.stem, "ok": proc.returncode == 0, "sec": time.perf_counter() - s0, "stderr": proc.stderr[:200]}

    with ThreadPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(_one, scripts))

    xml_str = build_junit_xml(rows, time.perf_counter() - t0)
    if args.out:
        args.out.write_text(xml_str, encoding="utf-8")
    else:
        print(xml_str)
    return 0 if all(r["ok"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
