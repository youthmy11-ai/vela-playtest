#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_15_16_16kb_cmake_ndk_flags_auditor.py — Android NDK / CMakeLists.txt 16 KB Linker Flags Auditor (MIT)
Scans CMakeLists.txt, Android.mk, and build.gradle externalNativeBuild blocks to ensure NDK < r28 projects
pass -Wl,-z,max-page-size=16384 for Google Play 16 KB page-size compatibility.
  - Browser Binary Surgeon: https://youthmy11-ai.github.io/android-studio/aab-elf-surgeon.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
from pathlib import Path

NDK_VER_RE = re.compile(r"""ndkVersion\s*(?:=|\s)\s*['"](\d+)\.(\d+)""")
MAX_PAGE_RE = re.compile(r"max-page-size\s*=\s*(16384|0x4000)")


def audit_native_16kb_flags(build_text: str, cmake_text: str = "") -> dict:
    combined = (build_text or "") + "\n" + (cmake_text or "")
    m = NDK_VER_RE.search(build_text or "")
    ndk_major = int(m.group(1)) if m else None
    has_explicit_flag = bool(MAX_PAGE_RE.search(combined))
    ok = (ndk_major is not None and ndk_major >= 28) or has_explicit_flag
    return {
        "ok": ok,
        "detected_ndk_major": ndk_major,
        "has_explicit_16kb_linker_flag": has_explicit_flag,
        "advice": (
            "16 KB ELF alignment flags verified."
            if ok
            else "Upgrade to NDK r28+ (ndkVersion '28.0.13004108') OR add target_link_options(... PRIVATE \"-Wl,-z,max-page-size=16384\")."
        ),
    }


def run_self_test() -> int:
    assert audit_native_16kb_flags("android { ndkVersion '28.0.13004108' }")["ok"] is True
    assert audit_native_16kb_flags("android { ndkVersion '26.1.10909125' }", 'target_link_options(app PRIVATE "-Wl,-z,max-page-size=16384")')["ok"] is True
    assert audit_native_16kb_flags("android { ndkVersion '25.2.9519653' }", "add_library(game SHARED game.cpp)")["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 62, "cmake_ndk_16kb_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Gradle & CMakeLists.txt for Android 16 KB NDK linker alignment.")
    ap.add_argument("--gradle", type=Path)
    ap.add_argument("--cmake", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.gradle and not args.cmake:
        ap.print_help()
        return 0
    g_txt = args.gradle.read_text(encoding="utf-8", errors="replace") if args.gradle else ""
    c_txt = args.cmake.read_text(encoding="utf-8", errors="replace") if args.cmake else ""
    rep = audit_native_16kb_flags(g_txt, c_txt)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
