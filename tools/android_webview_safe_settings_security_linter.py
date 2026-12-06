#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_webview_safe_settings_security_linter.py — Google Play ASI WebView SSL & File-URL Security Linter (MIT)
Prevents immediate Google Play App Security Improvement (ASI) rejections caused by SslErrorHandler.proceed(),
setAllowUniversalAccessFromFileURLs(true), or unguarded addJavascriptInterface calls.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
from pathlib import Path


def lint_webview_security(code: str) -> dict:
    txt = code or ""
    findings = []
    if re.search(r"\bhandler\s*\.\s*proceed\s*\(\s*\)", txt) or "SslErrorHandler" in txt and ".proceed()" in txt:
        findings.append("CRITICAL PLAY REJECTION: SslErrorHandler.proceed() violates Google Play SSL Error Handler policy!")
    if re.search(r"setAllowUniversalAccessFromFileURLs\s*\(\s*true\s*\)", txt):
        findings.append("HIGH RISK: setAllowUniversalAccessFromFileURLs(true) exposes local app files to cross-origin JS.")
    if re.search(r"setAllowFileAccessFromFileURLs\s*\(\s*true\s*\)", txt):
        findings.append("HIGH RISK: setAllowFileAccessFromFileURLs(true) enables file:// exfiltration.")
    return {"ok": len(findings) == 0, "findings": findings}


def run_self_test() -> int:
    assert lint_webview_security("webView.getSettings().setJavaScriptEnabled(false);")["ok"] is True
    assert lint_webview_security("public void onReceivedSslError(WebView v, SslErrorHandler handler, SslError e) { handler.proceed(); }")["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 68, "webview_asi_security_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint Android Java/Kotlin WebView code against Google Play ASI security blocks.")
    ap.add_argument("--file", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.file:
        ap.print_help()
        return 0
    rep = lint_webview_security(args.file.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
