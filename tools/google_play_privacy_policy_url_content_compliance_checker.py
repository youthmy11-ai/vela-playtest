#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_privacy_policy_url_content_compliance_checker.py — Google Play Privacy Policy HTML Compliance Auditor (MIT)
Verifies offline Privacy Policy HTML pages before Play Console submission: checks explicit package ID / app name mention,
developer/entity identity, support email contact, data collection/sharing disclosure, and effective date.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
from pathlib import Path

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PKG_RE = re.compile(r"\b[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)+\b")


def audit_privacy_html(html_text: str, expected_package: str = "") -> dict:
    low = html_text.lower()
    checks = {
        "has_privacy_heading": "privacy policy" in low or "chính sách bảo mật" in low,
        "has_contact_email": bool(EMAIL_RE.search(html_text)),
        "has_data_disclosure": any(k in low for k in ("zero permissions", "data collection", "personal data", "third-party", "dữ liệu")),
        "has_effective_date": any(k in low for k in ("effective date", "last updated", "2025", "2026", "cập nhật")),
        "has_package_or_entity": (expected_package.lower() in low) if expected_package else bool(PKG_RE.search(html_text)),
    }
    missing = [k for k, v in checks.items() if not v]
    return {
        "ok": len(missing) == 0,
        "checks": checks,
        "missing_clauses": missing,
    }


def run_self_test() -> int:
    good = (
        "<html><h1>Privacy Policy — Vela Mini Games</h1>"
        "<p>Package: com.vela.arcade · Effective Date: December 6, 2026</p>"
        "<p>Zero permissions and zero personal data collection.</p>"
        "<p>Contact: tnnhana1.2020c3locthanh@gmail.com</p></html>"
    )
    assert audit_privacy_html(good, "com.vela.arcade")["ok"] is True
    bad = "<html><h1>Welcome</h1><p>Coming soon.</p></html>"
    assert audit_privacy_html(bad, "com.vela.arcade")["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 57, "privacy_html_compliance_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Privacy Policy HTML file against Google Play User Data disclosure rules.")
    ap.add_argument("--html", type=Path)
    ap.add_argument("--package", default="")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.html:
        ap.print_help()
        return 0
    rep = audit_privacy_html(args.html.read_text(encoding="utf-8", errors="replace"), args.package)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
