#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uuidv7_semver_chmod_cli.py — Zero-Dependency RFC 9562 UUIDv7, POSIX chmod & SemVer 2.0.0 CLI
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Usage:
  python3 uuidv7_semver_chmod_cli.py --self-test
  python3 uuidv7_semver_chmod_cli.py --uuidv7
  python3 uuidv7_semver_chmod_cli.py --decode-uuid 0193977c-8400-7102-8304-05060708090a
  python3 uuidv7_semver_chmod_cli.py --chmod 4755
  python3 uuidv7_semver_chmod_cli.py --semver 1.10.0-rc.1 1.10.0
"""

import argparse
import json
import os
import time
from datetime import datetime, timezone


def generate_uuidv7(epoch_ms: int | None = None, rand10: bytes | None = None) -> str:
    ts = (int(time.time() * 1000) if epoch_ms is None else int(epoch_ms)) & 0xFFFFFFFFFFFF
    r = os.urandom(10) if rand10 is None else rand10
    b = bytearray(16)
    b[0:6] = ts.to_bytes(6, "big")
    b[6] = 0x70 | (r[0] & 0x0F)
    b[7] = r[1]
    b[8] = 0x80 | (r[2] & 0x3F)
    b[9:16] = r[3:10]
    h = b.hex()
    return f"{h[0:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:32]}"


def decode_uuidv7_ms(uuid_str: str) -> int:
    hx = uuid_str.strip().replace("-", "").lower()
    if len(hx) != 32 or hx[12] != "7" or int(hx[16], 16) not in (8, 9, 10, 11):
        raise ValueError("Not a valid RFC 9562 UUIDv7")
    return int(hx[:12], 16)


def octal_to_symbolic(oct_raw: str) -> str:
    s = oct_raw.strip()
    if len(s) == 3:
        s = "0" + s
    if len(s) != 4 or any(c not in "01234567" for c in s):
        raise ValueError(f"Expected 3 or 4 octal digits: {oct_raw}")
    spec, u, g, o = (int(c) for c in s)

    def triad(bits: int, sp: bool, lo: str, hi: str) -> str:
        r = "r" if (bits & 4) else "-"
        w = "w" if (bits & 2) else "-"
        ex = bool(bits & 1)
        x = (lo if ex else hi) if sp else ("x" if ex else "-")
        return r + w + x

    return "-" + triad(u, bool(spec & 4), "s", "S") + triad(g, bool(spec & 2), "s", "S") + triad(o, bool(spec & 1), "t", "T")


def compare_semver(a_raw: str, b_raw: str) -> int:
    def parse(raw: str):
        s = raw.strip().lstrip("vV").split("+", 1)[0]
        core, pre = (s.split("-", 1) + [""])[:2]
        maj, min_, pat = (int(x) for x in core.split("."))
        return (maj, min_, pat), ([x for x in pre.split(".") if x] if pre else [])

    ca, pa = parse(a_raw)
    cb, pb = parse(b_raw)
    if ca != cb:
        return -1 if ca < cb else 1
    if not pa and not pb:
        return 0
    if not pa:
        return 1
    if not pb:
        return -1
    for xa, xb in zip(pa, pb):
        da, db = xa.isdigit(), xb.isdigit()
        if da and db:
            ia, ib = int(xa), int(xb)
            if ia != ib:
                return -1 if ia < ib else 1
        elif da != db:
            return -1 if da else 1
        elif xa != xb:
            return -1 if xa < xb else 1
    return 0 if len(pa) == len(pb) else (-1 if len(pa) < len(pb) else 1)


def self_test() -> int:
    u = generate_uuidv7(1796476800123, bytes(range(1, 11)))
    assert decode_uuidv7_ms(u) == 1796476800123
    assert octal_to_symbolic("0755") == "-rwxr-xr-x"
    assert octal_to_symbolic("4755") == "-rwsr-xr-x"
    assert octal_to_symbolic("1777") == "-rwxrwxrwt"
    chain = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-beta", "1.0.0-beta.2", "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0", "1.2.0", "1.10.0"]
    for i in range(len(chain) - 1):
        assert compare_semver(chain[i], chain[i + 1]) < 0
    print(json.dumps({"self_test": "PASS", "checks_verified": 12}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Offline RFC 9562 UUIDv7, POSIX chmod & SemVer 2.0.0 CLI")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--uuidv7", action="store_true", help="Generate a fresh k-sortable RFC 9562 UUIDv7")
    ap.add_argument("--decode-uuid", help="Decode 48-bit Unix epoch ms from a UUIDv7")
    ap.add_argument("--chmod", help="Convert 3/4-digit POSIX octal mode to symbolic")
    ap.add_argument("--semver", nargs=2, metavar=("VER_A", "VER_B"), help="Compare two SemVer 2.0.0 strings")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    out = {}
    if args.uuidv7:
        u = generate_uuidv7()
        ms = decode_uuidv7_ms(u)
        out["uuidv7"] = u
        out["epoch_ms"] = ms
        out["utc"] = datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc).isoformat()
    if args.decode_uuid:
        ms = decode_uuidv7_ms(args.decode_uuid)
        out["decoded_epoch_ms"] = ms
        out["decoded_utc"] = datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc).isoformat()
    if args.chmod:
        out["chmod_symbolic"] = octal_to_symbolic(args.chmod)
    if args.semver:
        va, vb = args.semver
        c = compare_semver(va, vb)
        out["semver_relation"] = f"{va} {'<' if c < 0 else ('>' if c > 0 else '==')} {vb}"
    if not out:
        ap.print_help()
        return 1
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
