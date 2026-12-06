#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
unified_diff_stat_auditor.py — Zero-Dependency Air-Gapped Unified Diff (.patch) Generator & Line-Churn Auditor CLI
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Generates standard Unified Diffs (--- a/ +++ b/) completely offline via Python's difflib and computes added/removed
churn ratios—ideal for air-gapped Gradle/ProGuard/AndroidManifest pre-release diff gates!

Usage:
  python3 unified_diff_stat_auditor.py --self-test
  python3 unified_diff_stat_auditor.py --old AndroidManifest.v1.xml --new AndroidManifest.v2.xml
"""

import argparse
import difflib
import json
from pathlib import Path


def compute_patch(old_text: str, new_text: str, old_name: str = "before", new_name: str = "after") -> dict:
    a = old_text.replace("\r\n", "\n").splitlines()
    b = new_text.replace("\r\n", "\n").splitlines()
    diff_lines = list(difflib.unified_diff(a, b, fromfile=f"a/{old_name}", tofile=f"b/{new_name}", lineterm=""))
    added = sum(1 for ln in diff_lines if ln.startswith("+") and not ln.startswith("+++"))
    removed = sum(1 for ln in diff_lines if ln.startswith("-") and not ln.startswith("---"))
    ratio = round(difflib.SequenceMatcher(None, a, b).ratio(), 4)
    return {"added": added, "removed": removed, "similarity": ratio, "patch": "\n".join(diff_lines)}


def self_test() -> int:
    r = compute_patch("versionCode 1\nminify false\n", "versionCode 2\nminify true\nshrink true\n")
    assert r["added"] == 3 and r["removed"] == 2, r
    assert "--- a/before" in r["patch"] and "+shrink true" in r["patch"], r
    print(json.dumps({"self_test": "PASS", "added": r["added"], "removed": r["removed"]}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Zero-dependency unified diff & churn auditor")
    ap.add_argument("--old", help="Old file path")
    ap.add_argument("--new", help="New file path")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.old or not args.new:
        ap.error("Provide --old and --new, or --self-test")
    res = compute_patch(Path(args.old).read_text(encoding="utf-8"), Path(args.new).read_text(encoding="utf-8"), args.old, args.new)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
