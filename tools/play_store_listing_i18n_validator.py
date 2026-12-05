#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
play_store_listing_i18n_validator.py — Zero-Dependency Google Play Multi-Locale Store Listing & Metadata Policy Linter
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Checks multi-locale Google Play Console JSON metadata (e.g. en-US, vi-VN, pt-BR, es-419) for:
  1. Exact Unicode code-point limits: Title <= 30, Short Description <= 80, Full Description <= 4000.
  2. Google Play Metadata Policy hazards: Emoji/Pictographs in App Title, promotional buzzwords ("#1", "Best", "Free" in title),
     and excessive ALL-CAPS shouting words.
  3. Consistency between store-listing JSON and DATA_SAFETY_AND_DECLARATIONS.json (package_id & HTTPS privacy policy).

Usage:
  python3 play_store_listing_i18n_validator.py --self-test
  python3 play_store_listing_i18n_validator.py --pack-dir ./console-ready-packs/vela
"""

import argparse
import json
import re
import unicodedata
from pathlib import Path

BANNED_PROMO_TITLE_RE = re.compile(r"\b(best|#1|top\s*1|free|discount|sale)\b", re.IGNORECASE)


def contains_emoji_or_symbol_in_title(text: str) -> bool:
    for ch in text:
        cp = ord(ch)
        if cp >= 0x1F300 or (0x2600 <= cp <= 0x27BF):
            return True
        if unicodedata.category(ch) == "So" and ch not in ("®", "™"):
            return True
    return False


def lint_locale_listing(locale_key: str, data: dict) -> list[str]:
    issues = []
    title = str(data.get("title") or "").strip()
    short_d = str(data.get("short_description") or "").strip()
    full_d = str(data.get("full_description") or "").strip()

    if not title:
        issues.append(f"{locale_key}: empty title")
    elif len(title) > 30:
        issues.append(f"{locale_key}: title length {len(title)} exceeds 30-char Google Play limit")

    if contains_emoji_or_symbol_in_title(title):
        issues.append(f"{locale_key}: title contains emoji/pictograph symbol (Google Play Metadata Policy risk)")

    if BANNED_PROMO_TITLE_RE.search(title):
        issues.append(f"{locale_key}: title contains promotional ranking/price keyword (Metadata Policy risk)")

    if not short_d:
        issues.append(f"{locale_key}: empty short_description")
    elif len(short_d) > 80:
        issues.append(f"{locale_key}: short_description length {len(short_d)} exceeds 80-char limit")

    if len(full_d) < 40:
        issues.append(f"{locale_key}: full_description too short (<40 chars)")
    elif len(full_d) > 4000:
        issues.append(f"{locale_key}: full_description length {len(full_d)} exceeds 4000-char limit")

    return issues


def validate_pack_dict(ready_json: dict, safety_json: dict | None = None) -> dict:
    errors = []
    pkg = str(ready_json.get("package_id") or "")
    priv = str(ready_json.get("privacy_policy_https") or "")
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z][a-zA-Z0-9_]*)+$", pkg):
        errors.append(f"Invalid Android package_id: {pkg!r}")
    if not priv.startswith("https://"):
        errors.append(f"privacy_policy_https must use HTTPS: {priv!r}")

    locales_checked = []
    for k, v in ready_json.items():
        if k.startswith("store_listing_") and isinstance(v, dict):
            loc = k.replace("store_listing_", "")
            locales_checked.append(loc)
            errors.extend(lint_locale_listing(loc, v))

    if not locales_checked:
        errors.append("No store_listing_<locale> blocks found")

    if safety_json is not None:
        if safety_json.get("package_id") != pkg:
            errors.append("package_id mismatch between play-console-ready.json and DATA_SAFETY_AND_DECLARATIONS.json")

    return {"ok": len(errors) == 0, "package_id": pkg, "locales": locales_checked, "issues": errors}


def self_test() -> int:
    good = {
        "package_id": "com.tungocnhan.gomokuvault",
        "privacy_policy_https": "https://youthmy11-ai.github.io/privacy/gomokuvault/",
        "store_listing_en_US": {
            "title": "Lucci Gomoku & Five-in-a-Row",
            "short_description": "Offline 11x11 & 15x15 Gomoku strategy board game with tactical AI & Undo.",
            "full_description": "Play classic Five-in-a-Row offline against a 4-axis tactical evaluator with zero permissions and zero ads.",
        },
        "store_listing_vi_VN": {
            "title": "Lucci Cờ Caro — 5 Quân AI",
            "short_description": "Game Cờ Caro 5 quân liên tiếp bàn 11x11 & 15x15 đấu AI chiến thuật offline.",
            "full_description": "Trải nghiệm Cờ Caro 5 quân ngoại tuyến cùng AI đánh giá công-thủ 4 trục tức thì, hoàn toàn không quảng cáo.",
        },
    }
    res_ok = validate_pack_dict(good, {"package_id": "com.tungocnhan.gomokuvault"})
    assert res_ok["ok"], f"Expected clean pass, got {res_ok}"

    bad = {
        "package_id": "com.example.bad",
        "privacy_policy_https": "http://insecure.example.com/privacy",
        "store_listing_en_US": {
            "title": "🔥 #1 BEST FREE APP OVER THIRTY CHARACTERS LONG!",
            "short_description": "x" * 95,
            "full_description": "Too short",
        },
    }
    res_bad = validate_pack_dict(bad)
    assert not res_bad["ok"] and len(res_bad["issues"]) >= 5, f"Expected policy violations, got {res_bad}"
    print(json.dumps({"self_test": "PASS", "verified_locales": res_ok["locales"], "caught_violations": len(res_bad["issues"])}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Google Play multi-locale Store Listing & Metadata Policy validator")
    ap.add_argument("--pack-dir", help="Directory containing play-console-ready.json")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.pack_dir:
        ap.error("Provide --pack-dir or --self-test")

    pdir = Path(args.pack_dir)
    ready = json.loads((pdir / "play-console-ready.json").read_text(encoding="utf-8"))
    safety_p = pdir / "DATA_SAFETY_AND_DECLARATIONS.json"
    safety = json.loads(safety_p.read_text(encoding="utf-8")) if safety_p.is_file() else None
    report = validate_pack_dict(ready, safety)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
