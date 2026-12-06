#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_in_app_updates_staleness_priority_simulator.py — Play Core In-App Updates Priority & Staleness Simulator (MIT)
Simulates AppUpdateInfo decision logic (IMMEDIATE vs FLEXIBLE vs DEFER) across updatePriority (0..5) and clientVersionStalenessDays.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys


def decide_update_mode(priority: int, staleness_days: int) -> dict:
    if not (0 <= priority <= 5):
        raise ValueError("Play Console updatePriority must be in 0..5")
    if priority >= 4 or (priority >= 3 and staleness_days >= 7) or staleness_days >= 21:
        mode = "IMMEDIATE"
    elif priority >= 1 or staleness_days >= 3:
        mode = "FLEXIBLE"
    else:
        mode = "SILENT_DEFER"
    return {"ok": True, "priority": priority, "staleness_days": staleness_days, "recommended_flow": mode}


def run_self_test() -> int:
    assert decide_update_mode(5, 0)["recommended_flow"] == "IMMEDIATE"
    assert decide_update_mode(2, 1)["recommended_flow"] == "FLEXIBLE"
    assert decide_update_mode(0, 1)["recommended_flow"] == "SILENT_DEFER"
    print("SELF_TEST_OK", json.dumps({"cli": 77, "in_app_updates_simulator_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Simulate Play Core In-App Updates IMMEDIATE vs FLEXIBLE rules.")
    ap.add_argument("--priority", type=int, default=2)
    ap.add_argument("--staleness-days", type=int, default=5)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    print(json.dumps(decide_update_mode(args.priority, args.staleness_days), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
