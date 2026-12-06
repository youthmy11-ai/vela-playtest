#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_dex_64k_method_counter.py — Zero-Dependency Dalvik .dex / .apk / .aab 65,536 Method-Reference Counter CLI
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Reads raw Dalvik Executable ('dex\\n035\\0' .. 'dex\\n041\\0') 112-byte headers directly inside standalone classes.dex,
.apk, or .aab bundles using Python's struct + zipfile stdlib—reporting exact method_ids, type_ids, string_ids, and
64K single-DEX headroom percentage!

Usage:
  python3 android_dex_64k_method_counter.py --self-test
  python3 android_dex_64k_method_counter.py --bundle app-release.aab
"""

import argparse
import json
import struct
import zlib
import zipfile
from pathlib import Path


def parse_dex_header(data: bytes, name: str = "classes.dex") -> dict:
    if len(data) < 112 or not data.startswith(b"dex\n"):
        raise ValueError(f"{name}: Not a valid Dalvik .dex header")
    version = data[4:7].decode("ascii", errors="replace")
    checksum = struct.unpack_from("<I", data, 8)[0]
    calc_adler = zlib.adler32(data[12:]) & 0xFFFFFFFF
    file_size = struct.unpack_from("<I", data, 32)[0]
    string_ids = struct.unpack_from("<I", data, 56)[0]
    type_ids = struct.unpack_from("<I", data, 64)[0]
    field_ids = struct.unpack_from("<I", data, 80)[0]
    method_ids = struct.unpack_from("<I", data, 88)[0]
    class_defs = struct.unpack_from("<I", data, 96)[0]
    return {
        "dex_entry": name,
        "dex_version": version,
        "adler32_valid": checksum == calc_adler,
        "file_size_bytes": file_size,
        "method_ids": method_ids,
        "method_limit_pct": round((method_ids / 65536.0) * 100.0, 2),
        "exceeds_64k_single_dex": method_ids > 65536,
        "class_defs": class_defs,
        "field_ids": field_ids,
        "type_ids": type_ids,
        "string_ids": string_ids,
    }


def inspect_path(p: Path) -> dict:
    raw = p.read_bytes()
    if raw.startswith(b"dex\n"):
        items = [parse_dex_header(raw, p.name)]
    else:
        items = []
        with zipfile.ZipFile(p, "r") as zf:
            for nm in sorted(zf.namelist()):
                if nm.endswith(".dex"):
                    items.append(parse_dex_header(zf.read(nm), nm))
    total_methods = sum(x["method_ids"] for x in items)
    return {"dex_files": len(items), "total_method_refs": total_methods, "entries": items}


def self_test() -> int:
    buf = bytearray(112)
    buf[0:8] = b"dex\n039\x00"
    struct.pack_into("<I", buf, 32, 112)
    struct.pack_into("<I", buf, 56, 420)   # string_ids
    struct.pack_into("<I", buf, 64, 95)    # type_ids
    struct.pack_into("<I", buf, 80, 140)   # field_ids
    struct.pack_into("<I", buf, 88, 1280)  # method_ids
    struct.pack_into("<I", buf, 96, 32)    # class_defs
    adler = zlib.adler32(bytes(buf[12:])) & 0xFFFFFFFF
    struct.pack_into("<I", buf, 8, adler)

    r = parse_dex_header(bytes(buf), "test.dex")
    assert r["adler32_valid"] and r["method_ids"] == 1280 and not r["exceeds_64k_single_dex"], r
    print(json.dumps({"self_test": "PASS", "verified_methods": r["method_ids"], "adler32_valid": True}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Zero-dependency Android .dex / .aab / .apk 64K method counter")
    ap.add_argument("--bundle", help="Path to .aab, .apk, or classes.dex")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.bundle:
        ap.error("Provide --bundle or --self-test")
    print(json.dumps(inspect_path(Path(args.bundle)), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
