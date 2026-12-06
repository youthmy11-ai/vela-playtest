#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_app_integrity_verdict_policy_simulator.py — Google Play Integrity API Verdict Policy Simulator (MIT)
Evaluates decoded Play Integrity token JSON payloads (`deviceRecognitionVerdict` + `appLicensingVerdict`) against tiered trust policies.
"""

import argparse
import json
import sys
from pathlib import Path


def evaluate_integrity_payload(payload: dict, require_strong: bool = False) -> dict:
    dev = set((payload.get("deviceIntegrity") or {}).get("deviceRecognitionVerdict") or [])
    lic = (payload.get("accountDetails") or {}).get("appLicensingVerdict", "UNSPECIFIED")
    dev_ok = ("MEETS_STRONG_INTEGRITY" in dev) if require_strong else ("MEETS_DEVICE_INTEGRITY" in dev or "MEETS_STRONG_INTEGRITY" in dev)
    lic_ok = lic == "LICENSED"
    return {"ok": dev_ok and lic_ok, "device_ok": dev_ok, "licensed_ok": lic_ok}


def run_self_test() -> int:
    good = {"deviceIntegrity": {"deviceRecognitionVerdict": ["MEETS_DEVICE_INTEGRITY"]}, "accountDetails": {"appLicensingVerdict": "LICENSED"}}
    bad = {"deviceIntegrity": {"deviceRecognitionVerdict": []}, "accountDetails": {"appLicensingVerdict": "UNLICENSED"}}
    assert evaluate_integrity_payload(good, False)["ok"] is True
    assert evaluate_integrity_payload(bad, False)["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 95}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", type=Path)
    ap.add_argument("--require-strong", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.json:
        ap.print_help()
        return 0
    rep = evaluate_integrity_payload(json.loads(args.json.read_text(encoding="utf-8")), args.require_strong)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
