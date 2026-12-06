#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
csp_cors_security_header_auditor.py — Zero-Dependency WebView / PWA Content-Security-Policy & CORS Misconfiguration Auditor CLI
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

MILESTONE CLI #20: Audits HTTP security headers (Content-Security-Policy, Access-Control-Allow-Origin,
Access-Control-Allow-Credentials, Strict-Transport-Security) completely offline:
  1. Flags critical CORS credential reflection/wildcard bugs (ACAO: * combined with ACAC: true).
  2. Flags 'unsafe-eval', wildcard 'script-src *', and missing 'object-src none' / 'base-uri' directives in CSP.

Usage:
  python3 csp_cors_security_header_auditor.py --self-test
  python3 csp_cors_security_header_auditor.py --csp "default-src 'self'; object-src 'none'; base-uri 'self'"
"""

import argparse
import json


def audit_headers(csp: str, acao: str = "", acac: str = "") -> dict:
    critical = []
    warnings = []
    directives = {}
    for part in (csp or "").split(";"):
        t = part.strip()
        if not t:
            continue
        toks = t.split()
        directives[toks[0].lower()] = toks[1:]

    script_vals = directives.get("script-src") or directives.get("default-src") or []
    if "'unsafe-eval'" in script_vals:
        critical.append("CSP allows 'unsafe-eval' in script-src/default-src (arbitrary JS string execution risk)")
    if "*" in script_vals or "http:" in script_vals:
        critical.append("CSP allows wildcard '*' or unencrypted 'http:' in script-src")
    if "object-src" not in directives and "'none'" not in (directives.get("default-src") or []):
        warnings.append("Missing 'object-src none;' directive")
    if "base-uri" not in directives:
        warnings.append("Missing 'base-uri self;' directive (base-tag hijacking defense)")

    if acao.strip() == "*" and acac.strip().lower() == "true":
        critical.append("CORS misconfiguration: Access-Control-Allow-Origin: * combined with Allow-Credentials: true")

    return {"ok": len(critical) == 0, "critical": critical, "warnings": warnings, "directive_count": len(directives)}


def self_test() -> int:
    good = audit_headers("default-src 'self'; object-src 'none'; base-uri 'self'", "https://youthmy11-ai.github.io", "false")
    assert good["ok"] and not good["warnings"], good

    bad = audit_headers("default-src * 'unsafe-eval'", "*", "true")
    assert not bad["ok"] and len(bad["critical"]) == 3, bad
    print(json.dumps({"self_test": "PASS", "caught_critical_count": len(bad["critical"])}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Zero-dependency CSP & CORS security header auditor")
    ap.add_argument("--csp", default="", help="Content-Security-Policy header value")
    ap.add_argument("--acao", default="", help="Access-Control-Allow-Origin value")
    ap.add_argument("--acac", default="", help="Access-Control-Allow-Credentials value")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    res = audit_headers(args.csp, args.acao, args.acac)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
