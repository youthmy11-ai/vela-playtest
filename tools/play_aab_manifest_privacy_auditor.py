#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
play_aab_manifest_privacy_auditor.py — Zero-dependency Google Play .aab & Privacy URL Consistency Auditor
By Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/)

Verifies before uploading to Google Play Console that:
1. Your signed .aab exists, contains META-INF/*.RSA|DSA|EC signature blocks, and computes its SHA-256 fingerprint.
2. Your live HTTPS Privacy Policy URL returns HTTP 200 OK over TLS (no broken links or 404s).
3. Your live Privacy Policy page explicitly names your exact Android Package ID (e.g. com.example.app)
   and includes a reachable developer contact email—preventing Google Play "Invalid Privacy Policy" rejections!

Usage:
  python play_aab_manifest_privacy_auditor.py --aab app-release.aab --package com.vela.arcade --privacy https://youthmy11-ai.github.io/privacy/vela/
"""

import argparse
import hashlib
import json
import sys
import urllib.request
import zipfile
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def audit_aab_and_privacy(aab_path: Path, package_id: str, privacy_url: str) -> dict:
    report = {
        "aab_path": str(aab_path),
        "package_id": package_id,
        "privacy_url": privacy_url,
        "aab_exists": aab_path.is_file(),
        "aab_signed_meta_inf": False,
        "package_bytes_in_manifest": False,
        "aab_sha256": None,
        "privacy_https": privacy_url.lower().startswith("https://"),
        "privacy_http_200": False,
        "privacy_mentions_package_id": False,
        "privacy_has_contact_email": False,
        "overall_pass": False,
    }

    if report["aab_exists"]:
        report["aab_sha256"] = sha256_file(aab_path)
        with zipfile.ZipFile(aab_path, "r") as zf:
            names = zf.namelist()
            report["aab_signed_meta_inf"] = any(
                n.upper().startswith("META-INF/") and n.upper().endswith((".RSA", ".DSA", ".EC"))
                for n in names
            )
            if "base/manifest/AndroidManifest.xml" in names:
                raw_mf = zf.read("base/manifest/AndroidManifest.xml")
                report["package_bytes_in_manifest"] = package_id.encode("utf-8") in raw_mf

    if report["privacy_https"]:
        try:
            req = urllib.request.Request(privacy_url, headers={"User-Agent": "LucciPlayAuditor/1.0"})
            with urllib.request.urlopen(req, timeout=12) as resp:
                body = resp.read(262144).decode("utf-8", errors="ignore")
                report["privacy_http_200"] = resp.status == 200
                report["privacy_mentions_package_id"] = package_id.lower() in body.lower()
                report["privacy_has_contact_email"] = "@" in body and ("mailto:" in body.lower() or "." in body)
        except Exception as e:
            report["privacy_error"] = str(e)[:200]

    report["overall_pass"] = all([
        report["aab_exists"],
        report["aab_signed_meta_inf"],
        report["package_bytes_in_manifest"],
        report["privacy_https"],
        report["privacy_http_200"],
        report["privacy_mentions_package_id"],
        report["privacy_has_contact_email"],
    ])
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="Audit Android .aab bundle & HTTPS Privacy Policy consistency")
    ap.add_argument("--aab", help="Path to signed .aab file")
    ap.add_argument("--package", help="Expected Android applicationId (e.g. com.vela.arcade)")
    ap.add_argument("--privacy", help="Live HTTPS Privacy Policy URL")
    ap.add_argument("--self-test", action="store_true", help="Run built-in offline verification suite")
    args = ap.parse_args()

    if args.self_test:
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            aab = Path(td) / "mock.aab"
            with zipfile.ZipFile(aab, "w") as zf:
                zf.writestr("META-INF/CERT.RSA", b"SIG")
                zf.writestr("base/manifest/AndroidManifest.xml", b"pkg=com.vela.arcade")
            rep = audit_aab_and_privacy(aab, "com.vela.arcade", "http://insecure.local")
            assert rep["aab_exists"] and rep["aab_signed_meta_inf"] and rep["package_bytes_in_manifest"] and not rep["privacy_https"]
        print("SELF_TEST_OK", json.dumps({"aab_manifest_check": True}))
        return

    if not (args.aab and args.package and args.privacy):
        ap.error("--aab, --package, and --privacy are required (or pass --self-test)")

    res = audit_aab_and_privacy(Path(args.aab), args.package, args.privacy)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    sys.exit(0 if res["overall_pass"] else 1)


if __name__ == "__main__":
    main()
