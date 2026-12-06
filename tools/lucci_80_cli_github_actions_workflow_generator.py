#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lucci_80_cli_github_actions_workflow_generator.py — MILESTONE CLI #80: Google Play 16 KB GitHub Actions Generator (MIT)
Generates a complete .github/workflows/android-play-preflight.yml integrating Temurin JDK 17/21, Gradle caching,
Lucci 80-CLI Google Play 16 KB & policy preflight gates, and signed .aab artifact upload.
  - Live Web Generator: https://youthmy11-ai.github.io/android-studio/github-actions-android-ci.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
from pathlib import Path


def generate_workflow_yaml(module: str = ":app", jdk_version: str = "17") -> str:
    mod_clean = module if module.startswith(":") else f":{module}"
    mod_dir = mod_clean.lstrip(":").replace(":", "/") or "app"
    return "\n".join([
        "name: Android Release & Google Play 16KB Preflight",
        "on:",
        "  push:",
        "    branches: [ main ]",
        "  pull_request:",
        "",
        "jobs:",
        "  build-and-audit:",
        "    runs-on: ubuntu-latest",
        "    steps:",
        "      - uses: actions/checkout@v4",
        "      - uses: actions/setup-java@v4",
        "        with:",
        "          distribution: temurin",
        f"          java-version: '{jdk_version}'",
        "          cache: gradle",
        "      - name: Build Release App Bundle (.aab)",
        f"        run: ./gradlew {mod_clean}:bundleRelease --no-daemon -x lintVitalRelease",
        "      - name: Run Lucci 80-CLI Google Play 16 KB & Policy Preflight",
        "        run: |",
        "          git clone --depth 1 https://github.com/youthmy11-ai/vela-playtest.git /tmp/lucci-preflight",
        "          python3 /tmp/lucci-preflight/tools/lucci_play_cli.py --self-test",
        f"          python3 /tmp/lucci-preflight/tools/android_16kb_play_preflight.py {mod_dir}/build/outputs/bundle/release/*.aab",
        "      - uses: actions/upload-artifact@v4",
        "        with:",
        "          name: release-aab",
        f"          path: {mod_dir}/build/outputs/bundle/release/*.aab",
    ]) + "\n"


def run_self_test() -> int:
    yml = generate_workflow_yaml(":game", "17")
    assert "./gradlew :game:bundleRelease" in yml and "android_16kb_play_preflight.py" in yml, yml
    print("SELF_TEST_OK", json.dumps({"milestone_cli": 80, "github_actions_yaml_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate GitHub Actions YAML for Android 16 KB & Google Play preflight.")
    ap.add_argument("--module", default=":app")
    ap.add_argument("--jdk", default="17")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    yml = generate_workflow_yaml(args.module, args.jdk)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(yml, encoding="utf-8")
    else:
        print(yml)
    return 0


if __name__ == "__main__":
    sys.exit(main())
