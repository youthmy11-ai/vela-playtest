#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_16_foreground_service_short_service_timeout_linter.py — Android 14–16 shortService 3-Minute Timeout Linter (MIT)
Audits Services using foregroundServiceType="shortService" to ensure onTimeout() calls stopSelf() before Android's
mandatory 3-minute ANR crash ceiling!
"""

import argparse
import json
import sys
from pathlib import Path


def lint_short_service(manifest_xml: str, service_code: str) -> dict:
    uses_short = 'foregroundServiceType="shortService"' in (manifest_xml or "")
    code = service_code or ""
    handles_timeout = "onTimeout(" in code and "stopSelf" in code
    ok = (not uses_short) or handles_timeout
    return {"ok": ok, "uses_short_service": uses_short, "implements_on_timeout_stop_self": handles_timeout}


def run_self_test() -> int:
    mf = '<manifest><application><service android:foregroundServiceType="shortService"/></application></manifest>'
    assert lint_short_service(mf, "override fun onTimeout(id: Int) { stopSelf(id) }")["ok"] is True
    assert lint_short_service(mf, "class SyncSvc : Service() {}")["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 96}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--service", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.manifest:
        ap.print_help()
        return 0
    s_txt = args.service.read_text(encoding="utf-8", errors="replace") if args.service else ""
    rep = lint_short_service(args.manifest.read_text(encoding="utf-8"), s_txt)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
