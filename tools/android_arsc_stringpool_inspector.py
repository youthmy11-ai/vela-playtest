#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_arsc_stringpool_inspector.py — Zero-Dependency Android `resources.arsc` Binary Chunk Inspector (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #27):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Reads compiled `resources.arsc` (inside `.apk` or raw `.arsc`) binary `ResChunk_header` blocks:
  - `0x0002` (`RES_TABLE_TYPE`)
  - `0x0001` (`RES_STRING_POOL_TYPE`, UTF-8 flag `0x0100`)
  - `0x0200` (`RES_TABLE_PACKAGE_TYPE`)
"""

import argparse
import json
import struct
import sys
import zipfile
from pathlib import Path

RES_STRING_POOL_TYPE = 0x0001
RES_TABLE_TYPE = 0x0002
RES_TABLE_PACKAGE_TYPE = 0x0200


def inspect_arsc_bytes(data: bytes) -> dict:
    if len(data) < 12:
        return {"ok": False, "error": "Buffer shorter than 12-byte ResTable_header"}
    rtype, hdr_size, total_size, pkg_count = struct.unpack_from("<HHII", data, 0)
    if rtype != RES_TABLE_TYPE or total_size > len(data):
        return {"ok": False, "error": f"Invalid ResTable header (type=0x{rtype:04x}, size={total_size}, len={len(data)})"}

    pos = hdr_size
    chunks = []
    string_count = 0
    utf8_pool = False
    while pos + 8 <= total_size:
        ctype, chdr, csize = struct.unpack_from("<HHI", data, pos)
        if csize < 8 or pos + csize > total_size:
            break
        if ctype == RES_STRING_POOL_TYPE and pos + 28 <= total_size:
            scount, _sty_cnt, flags, _s_start, _sty_start = struct.unpack_from("<IIIII", data, pos + 8)
            string_count = scount
            utf8_pool = bool(flags & 0x0100)
        chunks.append({"type": f"0x{ctype:04x}", "header_size": chdr, "chunk_size": csize})
        pos += csize

    return {
        "ok": True,
        "total_bytes": total_size,
        "package_count": pkg_count,
        "global_string_count": string_count,
        "utf8_string_pool": utf8_pool,
        "chunks": chunks,
    }


def build_synthetic_arsc() -> bytes:
    # 12-byte ResTable_header + 28-byte ResStringPool_header + 12-byte dummy ResTable_package header
    pool_chunk = struct.pack("<HHIIIIIII", RES_STRING_POOL_TYPE, 28, 28, 42, 0, 0x0100, 28, 0, 0)[:28]
    pkg_chunk = struct.pack("<HHI", RES_TABLE_PACKAGE_TYPE, 12, 12) + b"\x00\x00\x00\x00"
    total = 12 + len(pool_chunk) + len(pkg_chunk)
    table_hdr = struct.pack("<HHII", RES_TABLE_TYPE, 12, total, 1)
    return table_hdr + pool_chunk + pkg_chunk


def run_self_test() -> int:
    sample = build_synthetic_arsc()
    rep = inspect_arsc_bytes(sample)
    assert rep["ok"] and rep["package_count"] == 1 and rep["global_string_count"] == 42 and rep["utf8_string_pool"], f"Unexpected: {rep}"
    bad = inspect_arsc_bytes(b"NOT_ARSC_HEADER")
    assert not bad["ok"]
    print("SELF_TEST_OK", json.dumps({"strings": rep["global_string_count"], "chunks": len(rep["chunks"])}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Inspect compiled Android resources.arsc binary headers.")
    ap.add_argument("--input", type=Path, help="Path to .apk or resources.arsc")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to an existing .apk or .arsc file (or pass --self-test)")
    raw = zipfile.ZipFile(args.input).read("resources.arsc") if args.input.suffix.lower() == ".apk" else args.input.read_bytes()
    rep = inspect_arsc_bytes(raw)
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
