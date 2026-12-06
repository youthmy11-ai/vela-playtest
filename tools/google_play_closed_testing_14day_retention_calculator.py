#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_closed_testing_14day_retention_calculator.py — Play Console 12-Testers × 14-Days Cohort Buffer Calculator (MIT)
Evaluates daily active opted-in tester counts across a 14-day window, detects clock-reset drops (<12 testers),
and computes dropout margin recommendations for solo developer personal accounts.
  - Live Interactive Tracker: https://youthmy11-ai.github.io/android-studio/tester-kit.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
from pathlib import Path

REQUIRED_TESTERS = 12
REQUIRED_CONSECUTIVE_DAYS = 14
RECOMMENDED_BUFFER_TESTERS = 16


def evaluate_cohort_window(daily_counts: list[int]) -> dict:
    streak = 0
    max_streak = 0
    drop_days = []
    for idx, cnt in enumerate(daily_counts, start=1):
        if cnt >= REQUIRED_TESTERS:
            streak += 1
            max_streak = max(max_streak, streak)
        else:
            drop_days.append({"day": idx, "active_testers": cnt, "shortfall": REQUIRED_TESTERS - cnt})
            streak = 0

    latest = daily_counts[-1] if daily_counts else 0
    production_ready = max_streak >= REQUIRED_CONSECUTIVE_DAYS and streak >= REQUIRED_CONSECUTIVE_DAYS
    return {
        "ok": production_ready,
        "current_consecutive_days": streak,
        "best_consecutive_days": max_streak,
        "days_remaining_to_unlock_production": max(0, REQUIRED_CONSECUTIVE_DAYS - streak),
        "latest_opted_in_testers": latest,
        "buffer_above_minimum_12": latest - REQUIRED_TESTERS,
        "recommended_extra_buffer": max(0, RECOMMENDED_BUFFER_TESTERS - latest),
        "clock_reset_events": drop_days,
    }


def run_self_test() -> int:
    winning = [16] * 14
    r_win = evaluate_cohort_window(winning)
    assert r_win["ok"] is True and r_win["days_remaining_to_unlock_production"] == 0, r_win

    reset_midway = [14, 14, 11, 15, 15, 15]
    r_rst = evaluate_cohort_window(reset_midway)
    assert r_rst["ok"] is False and r_rst["current_consecutive_days"] == 3 and len(r_rst["clock_reset_events"]) == 1, r_rst
    print("SELF_TEST_OK", json.dumps({"cli": 53, "cohort_retention_math_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Evaluate Google Play 12-tester x 14-day consecutive closed testing streak.")
    ap.add_argument("--counts", help="Comma-separated daily active opted-in tester counts, e.g. 15,15,16,14...")
    ap.add_argument("--json-file", type=Path, help="JSON file containing {'daily_counts': [15, 16, ...]}")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    counts: list[int] = []
    if args.counts:
        counts = [int(x.strip()) for x in args.counts.split(",") if x.strip()]
    elif args.json_file:
        counts = list(json.loads(args.json_file.read_text(encoding="utf-8")).get("daily_counts", []))
    else:
        ap.print_help()
        return 0
    rep = evaluate_cohort_window(counts)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
