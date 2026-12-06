#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
play_promo_codes_to_1tap_html.py — Zero-Dependency Google Play Closed Testing Promo-Code Portal Generator
Author: Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/)
License: MIT

Converts a Google Play Console "Access codes / Promotional codes" CSV export into a standalone,
zero-backend self-service HTML portal with:
  1. Direct 1-Tap Google Play Redemption links (https://play.google.com/redeem?code=...)
  2. Instant "Code Already Used? Switch to Fresh Backup Pass" anti-collision button
  3. Zero personal Gmail collection required from volunteer testers

Usage:
  python play_promo_codes_to_1tap_html.py --csv community-codes.csv --package com.example.app --title "My Indie App" --out index.html
"""

from __future__ import annotations
import argparse
import csv
import html
import json
import re
from pathlib import Path


def load_codes_from_csv(csv_path: Path, skip_first_for_owner_qa: bool = True) -> list[str]:
    codes: list[str] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        for row in reader:
            for cell in row:
                tok = cell.strip()
                if re.fullmatch(r"[A-Z0-9]{15,32}", tok) and tok.upper() != "ACCESSCODE":
                    codes.append(tok)
    if skip_first_for_owner_qa and len(codes) > 1:
        codes = codes[1:]
    seen = set()
    uniq = []
    for c in codes:
        if c not in seen:
            seen.add(c)
            uniq.append(c)
    return uniq


def render_portal_html(app_title: str, package_id: str, codes: list[str]) -> str:
    safe_title = html.escape(app_title)
    safe_pkg = html.escape(package_id)
    codes_json = json.dumps(codes)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{safe_title} — 1-Tap Google Play Closed Testing Pass</title>
  <style>
    body{{margin:0;font:16px/1.6 system-ui,-apple-system,Segoe UI,sans-serif;background:#0f172a;color:#f1f5f9;display:grid;place-items:center;min-height:100vh;padding:20px}}
    .card{{max-width:520px;width:100%;background:#1e293b;border:1px solid #334155;border-radius:20px;padding:28px}}
    h1{{margin:0 0 8px;font-size:26px}}
    input{{width:100%;padding:12px;border-radius:10px;border:1px solid #475569;background:#0f172a;color:#38bdf8;font:700 16px monospace;text-align:center;margin:12px 0}}
    .btn{{display:block;width:100%;padding:13px 16px;border-radius:11px;border:0;font:700 14px system-ui;text-align:center;text-decoration:none;cursor:pointer;margin-top:10px}}
    .primary{{background:#6366f1;color:#fff}}
    .mint{{background:#10b981;color:#fff}}
    .ghost{{background:#334155;color:#e2e8f0}}
    .foot{{margin-top:18px;font-size:12px;color:#94a3b8;text-align:center}}
    .foot a{{color:#38bdf8}}
  </style>
</head>
<body>
  <main class="card">
    <h1>{safe_title}</h1>
    <p style="color:#cbd5e1;margin:0">Join our 14-day Android Closed Playtest in two taps — zero email required:</p>
    <input id="code" readonly>
    <a id="step1" class="btn primary" target="_blank" rel="noopener">🚀 Step 1: 1-Tap Redeem in Google Play</a>
    <a class="btn mint" href="https://play.google.com/apps/testing/{safe_pkg}" target="_blank" rel="noopener">📲 Step 2: Confirm Opt-In &amp; Install</a>
    <button id="next" class="btn ghost" type="button">⚡ Code Already Used? Switch to Fresh Backup Pass</button>
    <p class="foot">Powered by <a href="https://youthmy11-ai.github.io/android-studio/playlaunch-tracker.html">Lucci PlayLaunch Open-Source Toolkit</a> · <a href="https://youthmy11-ai.github.io/vela-playtest/">Mutual 14-Day Swap</a></p>
  </main>
  <script>
    const CODES = {codes_json};
    let idx = Math.floor(Math.random() * CODES.length);
    function sync() {{
      const c = CODES[idx % CODES.length];
      document.getElementById("code").value = c;
      document.getElementById("step1").href = "https://play.google.com/redeem?code=" + encodeURIComponent(c);
    }}
    document.getElementById("next").onclick = () => {{
      idx = (idx + 1) % CODES.length;
      sync();
      window.open(document.getElementById("step1").href, "_blank", "noopener");
    }};
    sync();
  </script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate a 1-tap Google Play Closed Testing HTML portal from a Promo Code CSV.")
    ap.add_argument("--csv", type=Path, help="Path to Google Play Console promo codes CSV")
    ap.add_argument("--package", help="Android applicationId (e.g. com.example.game)")
    ap.add_argument("--title", help="Display title of your Android app")
    ap.add_argument("--out", default=Path("playtest-portal.html"), type=Path, help="Output HTML file path")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()

    if args.self_test:
        html_doc = render_portal_html("Vela Mini Games", "com.vela.arcade", ["ABCDEFGHJKLMNPQRSTUV123"])
        assert "play.google.com/redeem?code=" in html_doc and "com.vela.arcade" in html_doc
        print("SELF_TEST_OK", json.dumps({"portal_generator": True}))
        return

    if not (args.csv and args.package and args.title):
        ap.error("--csv, --package, and --title are required (or pass --self-test)")

    codes = load_codes_from_csv(args.csv)
    if not codes:
        raise SystemExit("No valid alphanumeric promo codes found in CSV.")
    args.out.write_text(render_portal_html(args.title, args.package, codes), encoding="utf-8")
    print(json.dumps({"generated": str(args.out), "public_codes_count": len(codes)}, indent=2))


if __name__ == "__main__":
    main()
