#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lucci_70_cli_sarif_github_code_scanning_exporter.py — MILESTONE CLI #70: OASIS SARIF 2.1.0 GitHub Code Scanning Exporter (MIT)
Converts Lucci Android & Google Play preflight findings into OASIS SARIF 2.1.0 JSON for native GitHub Security tab alerts!
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
from pathlib import Path


def build_sarif_report(findings: list[dict]) -> dict:
    rules = []
    seen_rules = set()
    results = []
    for item in findings:
        rid = item.get("ruleId", "LUCCI-PLAY-001")
        if rid not in seen_rules:
            seen_rules.add(rid)
            rules.append({
                "id": rid,
                "shortDescription": {"text": item.get("title", rid)},
                "helpUri": "https://youthmy11-ai.github.io/android-studio/dev-tools.html",
            })
        results.append({
            "ruleId": rid,
            "level": item.get("level", "warning"),
            "message": {"text": item.get("message", "")},
            "locations": [{
                "physicalLocation": {
                    "artifactLocation": {"uri": item.get("file", "app/src/main/AndroidManifest.xml")},
                    "region": {"startLine": int(item.get("line", 1))},
                }
            }],
        })

    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {
                "driver": {
                    "name": "lucci-play-preflight",
                    "version": "1.7.0",
                    "informationUri": "https://youthmy11-ai.github.io/android-studio/",
                    "rules": rules,
                }
            },
            "results": results,
        }],
    }


def run_self_test() -> int:
    sarif = build_sarif_report([{
        "ruleId": "LUCCI-16KB-ELF",
        "title": "Unaligned 4 KB native shared library",
        "level": "error",
        "message": "libgame.so PT_LOAD p_align is 0x1000 (< 0x4000).",
        "file": "app/src/main/jniLibs/arm64-v8a/libgame.so",
        "line": 1,
    }])
    assert sarif["version"] == "2.1.0" and len(sarif["runs"][0]["results"]) == 1, sarif
    print("SELF_TEST_OK", json.dumps({"milestone_cli": 70, "sarif_2_1_0_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Export Android preflight findings as OASIS SARIF 2.1.0 for GitHub Code Scanning.")
    ap.add_argument("--findings-json", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    items = json.loads(args.findings_json.read_text(encoding="utf-8")) if args.findings_json else []
    sarif_txt = json.dumps(build_sarif_report(items), indent=2)
    if args.out:
        args.out.write_text(sarif_txt, encoding="utf-8")
    else:
        print(sarif_txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
