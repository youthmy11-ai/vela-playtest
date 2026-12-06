#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lucci_90_cli_markdown_pr_comment_bot_formatter.py — MILESTONE CLI #90: GitHub PR & Step-Summary Markdown Formatter (MIT)
Formats Lucci Google Play preflight check results into rich GitHub Pull Request / GITHUB_STEP_SUMMARY Markdown tables!
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/github-actions-android-ci.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
from pathlib import Path


def format_pr_summary(checks: list[dict]) -> str:
    passed = sum(1 for c in checks if c.get("ok"))
    badge = "✅ READY FOR GOOGLE PLAY" if passed == len(checks) else "⚠️ ACTION REQUIRED"
    lines = [
        f"## {badge} — Lucci Preflight Summary ({passed}/{len(checks)} Gates Passed)",
        "",
        "| Gate | Verdict | Details |",
        "| :--- | :---: | :--- |",
    ]
    for c in checks:
        icon = "✅ PASS" if c.get("ok") else "❌ FAIL"
        lines.append(f"| `{c.get('gate', 'check')}` | {icon} | {c.get('detail', '-')} |")
    lines.extend([
        "",
        "> Powered by [Lucci 90-CLI Google Play Preflight Suite](https://youthmy11-ai.github.io/android-studio/dev-tools.html) · [1-Tap 14-Day Closed Test Swap](https://youthmy11-ai.github.io/vela-playtest/)",
    ])
    return "\n".join(lines) + "\n"


def run_self_test() -> int:
    md = format_pr_summary([{"gate": "16kb-elf", "ok": True, "detail": "0x4000 aligned"}])
    assert "✅ READY FOR GOOGLE PLAY" in md and "| `16kb-elf` | ✅ PASS |" in md, md
    print("SELF_TEST_OK", json.dumps({"milestone_cli": 90, "pr_markdown_formatter_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Format preflight JSON checks into GitHub PR Markdown.")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    items = json.loads(args.json.read_text(encoding="utf-8")) if args.json else []
    print(format_pr_summary(items))
    return 0


if __name__ == "__main__":
    sys.exit(main())
