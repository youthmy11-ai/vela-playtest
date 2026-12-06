#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_target_api_35_36_deadline_auditor.py — Google Play Mandatory targetSdk 35/36 Build Script Auditor (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #47):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
from pathlib import Path

TARGET_RE = re.compile(r"\btargetSdk(?:Version)?\s*[= ]\s*(\d+)")
COMPILE_RE = re.compile(r"\bcompileSdk(?:Version)?\s*[= ]\s*(\d+)")
MIN_RE = re.compile(r"\bminSdk(?:Version)?\s*[= ]\s*(\d+)")


def audit_gradle_sdk_levels(gradle_text: str) -> dict:
    issues = []
    t_m = TARGET_RE.search(gradle_text)
    c_m = COMPILE_RE.search(gradle_text)
    m_m = MIN_RE.search(gradle_text)

    target_sdk = int(t_m.group(1)) if t_m else None
    compile_sdk = int(c_m.group(1)) if c_m else None
    min_sdk = int(m_m.group(1)) if m_m else None

    if target_sdk is None or target_sdk < 35:
        issues.append({
            "rule": "TARGET_SDK_BELOW_PLAY_REQUIREMENT",
            "severity": "ERROR",
            "detail": f"targetSdk={target_sdk} is below Google Play Console's mandatory API 35+ baseline.",
        })
    if compile_sdk is not None and target_sdk is not None and compile_sdk < target_sdk:
        issues.append({
            "rule": "COMPILE_SDK_LOWER_THAN_TARGET_SDK",
            "severity": "ERROR",
            "detail": f"compileSdk ({compile_sdk}) must be >= targetSdk ({target_sdk}).",
        })
    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "minSdk": min_sdk, "compileSdk": compile_sdk, "targetSdk": target_sdk, "issues": issues}


def run_self_test() -> int:
    good = "android { compileSdk 36\n defaultConfig { minSdk 26\n targetSdk 36 } }"
    assert audit_gradle_sdk_levels(good)["ok"]
    bad = "android { compileSdk 34\n defaultConfig { minSdk 24\n targetSdk 34 } }"
    assert not audit_gradle_sdk_levels(bad)["ok"]
    print("SELF_TEST_OK", json.dumps({"cli": 47, "targetSdk": 36}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit build.gradle(.kts) for Google Play targetSdk 35/36 compliance.")
    ap.add_argument("--input", type=Path, help="Path to build.gradle or build.gradle.kts")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to build.gradle(.kts) (or pass --self-test)")
    rep = audit_gradle_sdk_levels(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
