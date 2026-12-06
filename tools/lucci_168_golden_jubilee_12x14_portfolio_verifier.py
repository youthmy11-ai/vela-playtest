#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lucci_168_golden_jubilee_12x14_portfolio_verifier.py — WAVE #50 GOLDEN JUBILEE CLI #85: 12×14 = 168 Readiness Verifier (MIT)
Celebrates Wave #50 (12 Testers × 14 Consecutive Days = 168 Signed 16 KB Android Products & 85 MIT CLIs) with an instant
12x14 matrix & portfolio readiness checker!
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys


def compute_12x14_jubilee_matrix(testers: int = 12, days: int = 14) -> dict:
    person_days = testers * days
    meets_google_play_gate = testers >= 12 and days >= 14
    return {
        "ok": meets_google_play_gate,
        "milestone_wave": 50,
        "milestone_cli": 85,
        "testers": testers,
        "consecutive_days": days,
        "tester_days_product": person_days,
        "symbolic_168_match": person_days >= 168,
    }


def run_self_test() -> int:
    res = compute_12x14_jubilee_matrix(12, 14)
    assert res["ok"] and res["tester_days_product"] == 168 and res["symbolic_168_match"] is True, res
    print("SELF_TEST_OK", json.dumps({"wave": 50, "milestone_cli": 85, "golden_12x14_168_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify Google Play 12x14 (=168) closed-testing matrix.")
    ap.add_argument("--testers", type=int, default=16)
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    rep = compute_12x14_jubilee_matrix(args.testers, args.days)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
