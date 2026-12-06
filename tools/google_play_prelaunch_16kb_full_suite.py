#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
google_play_prelaunch_16kb_full_suite.py — Milestone #30 Unified Google Play 2026 Pre-Launch Preflight Runner (MIT)
Part of Lucci Digital Studio's 30-CLI Open-Source Android & Google Play Engineering Suite:
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Browser Playground: https://youthmy11-ai.github.io/android-studio/cli-playground.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

One-command orchestrator for CI/CD that audits an `.aab` bundle in `<100ms` (zero external dependencies):
  1. Verifies `BundleConfig.pb` presence and `META-INF/*.RSA|*.EC` Upload Key signature entries.
  2. Audits all native `.so` ELF `PT_LOAD` segments for mandatory Android 15/16 **16 KB (`p_align >= 16384`)** alignment.
  3. Parses every `base/dex/classes*.dex` 112-byte header for Adler32 integrity & 65,536 method headroom.
"""

import argparse
import io
import json
import struct
import sys
import zipfile
import zlib
from pathlib import Path


def check_elf_16kb(elf_bytes: bytes) -> tuple[bool, int]:
    if len(elf_bytes) < 64 or elf_bytes[:4] != b"\x7fELF":
        return True, 0
    is_64 = elf_bytes[4] == 2
    little = elf_bytes[5] == 1
    endian = "<" if little else ">"
    min_align = 0
    if is_64:
        e_phoff = struct.unpack_from(endian + "Q", elf_bytes, 32)[0]
        e_phentsize, e_phnum = struct.unpack_from(endian + "HH", elf_bytes, 54)
        for i in range(e_phnum):
            off = e_phoff + i * e_phentsize
            if off + 56 > len(elf_bytes):
                break
            p_type = struct.unpack_from(endian + "I", elf_bytes, off)[0]
            if p_type == 1:  # PT_LOAD
                p_align = struct.unpack_from(endian + "Q", elf_bytes, off + 48)[0]
                min_align = p_align if min_align == 0 else min(min_align, p_align)
    return (min_align == 0 or min_align >= 16384), min_align


def audit_aab_bytes(aab_bytes: bytes) -> dict:
    issues = []
    sigs = []
    dex_reports = []
    so_checked = 0

    with zipfile.ZipFile(io.BytesIO(aab_bytes), "r") as zf:
        names = set(zf.namelist())
        if "BundleConfig.pb" not in names:
            issues.append({"rule": "MISSING_BUNDLE_CONFIG", "severity": "ERROR", "detail": "Missing BundleConfig.pb at root of .aab"})

        for name in sorted(names):
            up = name.upper()
            if up.startswith("META-INF/") and up.endswith((".RSA", ".EC", ".DSA")):
                sigs.append(name)
            elif name.endswith(".dex") and "/dex/" in name:
                d = zf.read(name)
                if len(d) >= 112 and d[:4] == b"dex\n":
                    chk = struct.unpack_from("<I", d, 8)[0]
                    calc = zlib.adler32(d[12:]) & 0xFFFFFFFF
                    methods = struct.unpack_from("<I", d, 88)[0]
                    dex_reports.append({"entry": name, "methods": methods, "headroom_64k": 65536 - methods, "adler32_ok": chk == calc})
                    if chk != calc:
                        issues.append({"rule": "CORRUPT_DEX_CHECKSUM", "severity": "ERROR", "detail": f"Adler32 mismatch in {name}"})
            elif name.endswith(".so"):
                so_checked += 1
                ok_16k, align = check_elf_16kb(zf.read(name))
                if not ok_16k:
                    issues.append({"rule": "ELF_UNDER_16KB", "severity": "ERROR", "detail": f"{name} has PT_LOAD p_align={align} (< 16384)"})

    if not sigs:
        issues.append({"rule": "UNSIGNED_AAB", "severity": "ERROR", "detail": "No META-INF/*.RSA or *.EC upload signature found"})

    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {
        "ok": ok,
        "signed_entries": sigs,
        "dex_files": dex_reports,
        "native_libs_checked": so_checked,
        "issues": issues,
    }


def run_self_test() -> int:
    # Build synthetic signed AAB with valid 112-byte DEX + 16KB-aligned 64-bit ELF .so!
    dex_body = bytearray(112)
    dex_body[:8] = b"dex\n039\x00"
    struct.pack_into("<I", dex_body, 32, 112)
    struct.pack_into("<I", dex_body, 88, 1240)  # 1,240 methods
    struct.pack_into("<I", dex_body, 8, zlib.adler32(bytes(dex_body[12:])) & 0xFFFFFFFF)

    elf = bytearray(128)
    elf[:6] = b"\x7fELF\x02\x01"
    struct.pack_into("<Q", elf, 32, 64)
    struct.pack_into("<HH", elf, 54, 56, 1)
    struct.pack_into("<I", elf, 64, 1)  # PT_LOAD
    struct.pack_into("<Q", elf, 64 + 48, 16384)  # 16 KB aligned!

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("BundleConfig.pb", b"\x08\x01")
        zf.writestr("META-INF/UPLOAD.RSA", b"\x30\x82")
        zf.writestr("base/dex/classes.dex", bytes(dex_body))
        zf.writestr("base/lib/arm64-v8a/libvela.so", bytes(elf))

    r_ok = audit_aab_bytes(buf.getvalue())
    assert r_ok["ok"] and r_ok["native_libs_checked"] == 1 and r_ok["dex_files"][0]["methods"] == 1240, f"Unexpected r_ok: {r_ok}"

    # Break 16KB alignment -> 4096
    struct.pack_into("<Q", elf, 64 + 48, 4096)
    buf_bad = io.BytesIO()
    with zipfile.ZipFile(buf_bad, "w") as zf:
        zf.writestr("BundleConfig.pb", b"\x08\x01")
        zf.writestr("META-INF/UPLOAD.RSA", b"\x30\x82")
        zf.writestr("base/lib/arm64-v8a/libbad.so", bytes(elf))
    r_bad = audit_aab_bytes(buf_bad.getvalue())
    assert not r_bad["ok"] and r_bad["issues"][0]["rule"] == "ELF_UNDER_16KB", f"Unexpected r_bad: {r_bad}"
    print("SELF_TEST_OK", json.dumps({"dex_methods": 1240, "caught": r_bad["issues"][0]["rule"]}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Run unified Google Play 2026 16KB + DEX + Signature preflight on an .aab bundle.")
    ap.add_argument("--aab", type=Path, help="Path to signed .aab bundle")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.aab or not args.aab.is_file():
        ap.error("--aab must point to an existing .aab file (or pass --self-test)")
    rep = audit_aab_bytes(args.aab.read_bytes())
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
