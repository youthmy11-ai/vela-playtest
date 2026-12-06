#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_agp_jdk_compatibility_matrix_checker.py — AGP / Gradle / JDK / compileSdk Compatibility Validator (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #41):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys


def check_toolchain_matrix(agp_major: int, gradle_major: int, jdk_version: int, target_sdk: int) -> dict:
    issues = []
    if agp_major >= 8 and jdk_version < 17:
        issues.append({"rule": "AGP8_REQUIRES_JDK17", "severity": "ERROR", "detail": f"AGP {agp_major}.x requires JDK 17+, found JDK {jdk_version}."})
    if agp_major >= 9 and gradle_major < 9:
        issues.append({"rule": "AGP9_REQUIRES_GRADLE9", "severity": "ERROR", "detail": f"AGP {agp_major}.x requires Gradle 9.x+, found Gradle {gradle_major}.x."})
    if target_sdk < 35:
        issues.append({"rule": "PLAY_TARGET_SDK_OUTDATED", "severity": "ERROR", "detail": f"targetSdk {target_sdk} is below Google Play's API 35+ new-app/update requirement."})
    return {"ok": not issues, "issues": issues}


def run_self_test() -> int:
    assert check_toolchain_matrix(9, 9, 17, 36)["ok"]
    bad = check_toolchain_matrix(8, 8, 11, 33)
    assert not bad["ok"] and len(bad["issues"]) == 2
    print("SELF_TEST_OK", json.dumps({"cli": 41, "caught": len(bad["issues"])}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate Android AGP / Gradle / JDK / targetSdk matrix.")
    ap.add_argument("--agp-major", type=int, default=9)
    ap.add_argument("--gradle-major", type=int, default=9)
    ap.add_argument("--jdk", type=int, default=17)
    ap.add_argument("--target-sdk", type=int, default=36)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    rep = check_toolchain_matrix(args.agp_major, args.gradle_major, args.jdk, args.target_sdk)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
