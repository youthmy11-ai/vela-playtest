#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_ndk_symbol_debug_strip_aab_inspector.py — Android App Bundle Native Debug Symbols Inspector (MIT)
Checks .aab archives containing base/lib/*/*.so native libraries to ensure BUNDLE-METADATA/com.android.tools.build.debugsymbols/
is bundled (`ndk.debugSymbolLevel = 'FULL'` or `'SYMBOL_TABLE'`), eliminating Play Console crash symbol warnings!
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/aab-elf-surgeon.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import io
import json
import sys
import zipfile
from pathlib import Path


def inspect_aab_debug_symbols(aab_bytes: bytes) -> dict:
    with zipfile.ZipFile(io.BytesIO(aab_bytes), "r") as zf:
        names = zf.namelist()
    so_files = [n for n in names if n.endswith(".so") and "/lib/" in n]
    sym_files = [n for n in names if n.startswith("BUNDLE-METADATA/com.android.tools.build.debugsymbols/")]
    ok = (len(so_files) == 0) or (len(sym_files) > 0)
    return {
        "ok": ok,
        "native_so_count": len(so_files),
        "bundled_symbol_files": len(sym_files),
        "advice": (
            "Pure managed DEX bundle or native debug symbols present."
            if ok
            else "Add `ndk { debugSymbolLevel = 'SYMBOL_TABLE' }` inside `android.defaultConfig` so Play Console symbolicates native crashes!"
        ),
    }


def run_self_test() -> int:
    b_pure = io.BytesIO()
    with zipfile.ZipFile(b_pure, "w") as zf:
        zf.writestr("base/dex/classes.dex", b"dex\n035\x00")
    assert inspect_aab_debug_symbols(b_pure.getvalue())["ok"] is True

    b_nosym = io.BytesIO()
    with zipfile.ZipFile(b_nosym, "w") as zf:
        zf.writestr("base/lib/arm64-v8a/libgame.so", b"\x7fELF")
    assert inspect_aab_debug_symbols(b_nosym.getvalue())["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 88, "aab_debug_symbols_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Check .aab archive for bundled native NDK debug symbols.")
    ap.add_argument("--aab", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.aab:
        ap.print_help()
        return 0
    rep = inspect_aab_debug_symbols(args.aab.read_bytes())
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
