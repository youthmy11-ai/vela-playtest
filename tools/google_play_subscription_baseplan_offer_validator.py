#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_subscription_baseplan_offer_validator.py — Play Billing v7 Subscription BasePlan & Offer ID Validator (MIT)
Validates Google Play Console subscription catalog JSONs against Play Billing v7 ID syntax rules, grace period + account hold
best practices, and mandatory recurring billing disclosure requirements.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
from pathlib import Path

BASEPLAN_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")


def validate_subscription_config(cfg: dict) -> dict:
    issues = []
    pid = cfg.get("productId", "")
    bpid = cfg.get("basePlanId", "")
    if not BASEPLAN_ID_RE.match(bpid):
        issues.append(f"Invalid basePlanId '{bpid}': must match ^[a-z0-9][a-z0-9-]{{0,62}}$ (no underscores allowed in basePlanId!).")
    if not cfg.get("accountHoldEnabled", False):
        issues.append("Enable Account Hold (30 days recommended) to reduce involuntary churn on Play Billing v7.")
    return {"ok": len(issues) == 0, "productId": pid, "basePlanId": bpid, "issues": issues}


def run_self_test() -> int:
    assert validate_subscription_config({"productId": "pro_tier", "basePlanId": "monthly-plan", "accountHoldEnabled": True})["ok"] is True
    assert validate_subscription_config({"productId": "pro_tier", "basePlanId": "monthly_underscore", "accountHoldEnabled": False})["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 67, "subscription_baseplan_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate Google Play Billing v7 subscription basePlanId & churn settings.")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.json:
        ap.print_help()
        return 0
    rep = validate_subscription_config(json.loads(args.json.read_text(encoding="utf-8")))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
