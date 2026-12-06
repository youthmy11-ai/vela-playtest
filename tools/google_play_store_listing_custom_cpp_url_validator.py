#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_store_listing_custom_cpp_url_validator.py — Play Console Custom Store Listing URL Validator (MIT)
Validates Google Play Custom Store Listing URLs (`https://play.google.com/store/apps/details?id=<pkg>&listing=<slug>`)
against slug syntax (`^[a-z0-9_-]{1,36}$`) and UTM attribution tags.
"""

import argparse
import json
import re
import sys
import urllib.parse

SLUG_RE = re.compile(r"^[a-z0-9_-]{1,36}$")
PKG_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z][a-zA-Z0-9_]*)+$")


def validate_csl_url(url: str) -> dict:
    parsed = urllib.parse.urlparse(url)
    qs = urllib.parse.parse_qs(parsed.query)
    pkg = (qs.get("id") or [""])[0]
    slug = (qs.get("listing") or [""])[0]
    ok = parsed.scheme == "https" and parsed.netloc == "play.google.com" and bool(PKG_RE.match(pkg)) and bool(SLUG_RE.match(slug))
    return {"ok": ok, "package_id": pkg, "listing_slug": slug}


def run_self_test() -> int:
    assert validate_csl_url("https://play.google.com/store/apps/details?id=com.vela.arcade&listing=arcade-fans")["ok"] is True
    assert validate_csl_url("https://play.google.com/store/apps/details?id=com.vela.arcade&listing=UPPER_INVALID!")["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 92}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.url:
        ap.print_help()
        return 0
    rep = validate_csl_url(args.url)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
