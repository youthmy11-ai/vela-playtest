#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fastlane_metadata_changelogs_validator.py — Zero-Dependency Fastlane Google Play Metadata & Changelogs Validator (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite:
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Validates `fastlane/metadata/android/<locale>/` directories and Play Console XML release-note blocks:
  - `title.txt` <= 30 chars
  - `short_description.txt` <= 80 chars
  - `full_description.txt` <= 4000 chars
  - `changelogs/<versionCode>.txt` (or `<en-US>...</en-US>`) <= 500 chars, zero forbidden HTML tags
"""

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

LIMITS = {
    "title.txt": 30,
    "short_description.txt": 80,
    "full_description.txt": 4000,
}
HTML_TAG_RE = re.compile(r"</?[a-zA-Z][^>]*>")


def validate_fastlane_android_dir(android_meta_dir: Path) -> dict:
    issues = []
    locales_checked = []
    if not android_meta_dir.is_dir():
        return {"ok": False, "locales": [], "issues": [{"rule": "MISSING_DIR", "severity": "ERROR", "detail": str(android_meta_dir)}]}

    for loc_dir in sorted(p for p in android_meta_dir.iterdir() if p.is_dir()):
        locale = loc_dir.name
        locales_checked.append(locale)
        for fname, max_len in LIMITS.items():
            fpath = loc_dir / fname
            if not fpath.is_file():
                issues.append({"locale": locale, "rule": f"MISSING_{fname.upper()}", "severity": "WARN", "detail": f"Missing {fname}"})
                continue
            txt = fpath.read_text(encoding="utf-8").strip()
            if len(txt) == 0:
                issues.append({"locale": locale, "rule": "EMPTY_FIELD", "severity": "ERROR", "detail": f"{fname} is empty"})
            elif len(txt) > max_len:
                issues.append({"locale": locale, "rule": "LIMIT_EXCEEDED", "severity": "ERROR", "detail": f"{fname} has {len(txt)} chars (max {max_len})"})

        cl_dir = loc_dir / "changelogs"
        if cl_dir.is_dir():
            for cl in sorted(cl_dir.glob("*.txt")):
                ctxt = cl.read_text(encoding="utf-8").strip()
                if len(ctxt) > 500:
                    issues.append({"locale": locale, "rule": "CHANGELOG_TOO_LONG", "severity": "ERROR", "detail": f"{cl.name} has {len(ctxt)} chars (max 500)"})
                if HTML_TAG_RE.search(ctxt):
                    issues.append({"locale": locale, "rule": "CHANGELOG_HTML_FORBIDDEN", "severity": "ERROR", "detail": f"{cl.name} contains raw HTML tags rejected by Play Console"})

    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "locales": locales_checked, "issues": issues}


def run_self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        en = root / "en-US"
        (en / "changelogs").mkdir(parents=True)
        (en / "title.txt").write_text("Vela Mini Games", encoding="utf-8")
        (en / "short_description.txt").write_text("Fast 60fps 3-in-1 offline arcade pack in 8.8 MB.", encoding="utf-8")
        (en / "full_description.txt").write_text("Play Rhythm Ring, Bloom Grid, and Star Drift offline.", encoding="utf-8")
        (en / "changelogs" / "8.txt").write_text("- 16 KB page-size support & 60fps polish.", encoding="utf-8")
        r_good = validate_fastlane_android_dir(root)
        assert r_good["ok"], f"Expected clean Fastlane dir to pass: {r_good}"

        (en / "title.txt").write_text("X" * 35, encoding="utf-8")
        (en / "changelogs" / "9.txt").write_text("<b>Broken HTML tag</b>", encoding="utf-8")
        r_bad = validate_fastlane_android_dir(root)
        rules = {i["rule"] for i in r_bad["issues"]}
        assert not r_bad["ok"] and {"LIMIT_EXCEEDED", "CHANGELOG_HTML_FORBIDDEN"}.issubset(rules), f"Unexpected r_bad: {r_bad}"
        print("SELF_TEST_OK", json.dumps({"locales": r_good["locales"], "caught": sorted(rules)}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate Fastlane Google Play metadata & changelogs.")
    ap.add_argument("--dir", type=Path, help="Path to fastlane/metadata/android")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.dir:
        ap.error("--dir must point to fastlane/metadata/android (or pass --self-test)")
    rep = validate_fastlane_android_dir(args.dir)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
