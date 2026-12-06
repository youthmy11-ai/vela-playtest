#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
protobuf_raw_wire_decoder.py — Schema-Free Protocol Buffers & Android AAB `.pb` Wire Inspector (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite:
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Decodes raw binary Protocol Buffer payloads (and `BundleConfig.pb` inside Android `.aab` bundles)
using only the Python 3.9+ standard library—no `protobuf` pip package or `.proto` schema required!
"""

import argparse
import json
import struct
import sys
import zipfile
from pathlib import Path


def read_varint(buf: bytes, pos: int) -> tuple[int, int]:
    result = 0
    shift = 0
    while pos < len(buf):
        b = buf[pos]
        pos += 1
        result |= (b & 0x7F) << shift
        if (b & 0x80) == 0:
            return result, pos
        shift += 7
        if shift > 70:
            raise ValueError("Varint exceeds 10 bytes")
    raise ValueError("Truncated varint")


def zigzag_decode(n: int) -> int:
    return (n >> 1) ^ -(n & 1)


def decode_protobuf_wire(buf: bytes, max_depth: int = 3) -> list[dict]:
    pos = 0
    fields = []
    while pos < len(buf):
        tag, pos = read_varint(buf, pos)
        field_num = tag >> 3
        wire_type = tag & 0x07
        if field_num <= 0:
            raise ValueError(f"Invalid field number {field_num}")

        if wire_type == 0:  # Varint
            val, pos = read_varint(buf, pos)
            fields.append({"field": field_num, "wire": "varint", "uint": val, "sint_zigzag": zigzag_decode(val)})
        elif wire_type == 1:  # 64-bit
            if pos + 8 > len(buf):
                raise ValueError("Truncated fixed64")
            u64, f64 = struct.unpack_from("<Qd", buf, pos)
            pos += 8
            fields.append({"field": field_num, "wire": "fixed64", "uint64": u64, "double": round(f64, 8)})
        elif wire_type == 2:  # Length-delimited
            ln, pos = read_varint(buf, pos)
            if pos + ln > len(buf):
                raise ValueError("Truncated length-delimited payload")
            sub = buf[pos : pos + ln]
            pos += ln
            entry: dict = {"field": field_num, "wire": "bytes", "length": ln}
            try:
                txt = sub.decode("utf-8")
                if all(ch.isprintable() or ch in "\r\n\t" for ch in txt):
                    entry["utf8"] = txt
            except UnicodeDecodeError:
                pass
            if "utf8" not in entry and max_depth > 0 and 2 <= ln <= 4096:
                try:
                    nested = decode_protobuf_wire(sub, max_depth - 1)
                    if nested:
                        entry["nested"] = nested
                except Exception:
                    pass
            if "utf8" not in entry and "nested" not in entry:
                entry["hex_preview"] = sub[:32].hex()
            fields.append(entry)
        elif wire_type == 5:  # 32-bit
            if pos + 4 > len(buf):
                raise ValueError("Truncated fixed32")
            u32, f32 = struct.unpack_from("<If", buf, pos)
            pos += 4
            fields.append({"field": field_num, "wire": "fixed32", "uint32": u32, "float": round(f32, 6)})
        else:
            raise ValueError(f"Unsupported wire_type {wire_type}")
    return fields


def encode_varint(v: int) -> bytes:
    out = bytearray()
    while True:
        b = v & 0x7F
        v >>= 7
        if v:
            out.append(b | 0x80)
        else:
            out.append(b)
            break
    return bytes(out)


def run_self_test() -> int:
    # Field 1 (string): "com.vela.arcade", Field 2 (varint): 16384, Field 3 (nested -> Field 1 varint 1)
    s = b"com.vela.arcade"
    nested = encode_varint((1 << 3) | 0) + encode_varint(1)
    sample = (
        encode_varint((1 << 3) | 2) + encode_varint(len(s)) + s
        + encode_varint((2 << 3) | 0) + encode_varint(16384)
        + encode_varint((3 << 3) | 2) + encode_varint(len(nested)) + nested
    )
    decoded = decode_protobuf_wire(sample)
    assert len(decoded) == 3, f"Expected 3 fields, got {decoded}"
    assert decoded[0]["utf8"] == "com.vela.arcade"
    assert decoded[1]["uint"] == 16384
    assert decoded[2]["nested"][0]["uint"] == 1
    print("SELF_TEST_OK", json.dumps({"fields_decoded": len(decoded), "pkg": decoded[0]["utf8"]}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Decode raw binary Protobuf or Android AAB BundleConfig.pb without schema.")
    ap.add_argument("--input", type=Path, help="Path to .pb binary file or .aab bundle")
    ap.add_argument("--aab-entry", default="BundleConfig.pb", help="Entry inside .aab zip (default: BundleConfig.pb)")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to an existing .pb or .aab file (or pass --self-test)")

    if args.input.suffix.lower() == ".aab":
        with zipfile.ZipFile(args.input, "r") as zf:
            raw = zf.read(args.aab_entry)
    else:
        raw = args.input.read_bytes()
    fields = decode_protobuf_wire(raw)
    print(json.dumps({"ok": True, "byte_size": len(raw), "fields": fields}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
