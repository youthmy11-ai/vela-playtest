#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
totp_rfc6238_offline_verifier.py — Zero-Dependency Air-Gapped RFC 6238 TOTP & otpauth:// CLI
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Also check out our 14-day Android closed beta swap: https://youthmy11-ai.github.io/vela-playtest/

Usage:
  python3 totp_rfc6238_offline_verifier.py --self-test
  python3 totp_rfc6238_offline_verifier.py "GEZD GNBV GY3T QOJQ GEZD GNBV GY3T QOJQ"
  python3 totp_rfc6238_offline_verifier.py "otpauth://totp/PlayConsole:dev@example.com?secret=JBSWY3DPEHPK3PXP&digits=6&period=30"
"""

import argparse
import base64
import hashlib
import hmac
import json
import struct
import sys
import time
import urllib.parse


def decode_base32_flexible(secret_str: str) -> bytes:
    clean = secret_str.strip().upper().replace(" ", "").replace("-", "")
    if not clean:
        raise ValueError("Empty Base32 secret")
    pad = (-len(clean)) % 8
    return base64.b32decode(clean + ("=" * pad), casefold=True)


def compute_totp(secret_bytes: bytes, epoch_sec: int, period: int = 30, digits: int = 6, algo: str = "SHA1") -> str:
    alg_norm = algo.upper().replace("-", "")
    digest_mod = {"SHA1": hashlib.sha1, "SHA256": hashlib.sha256, "SHA512": hashlib.sha512}.get(alg_norm)
    if digest_mod is None:
        raise ValueError(f"Unsupported HMAC digest: {algo}")
    counter = epoch_sec // max(1, period)
    mac = hmac.new(secret_bytes, struct.pack(">Q", counter), digest_mod).digest()
    offset = mac[-1] & 0x0F
    binary = struct.unpack(">I", mac[offset : offset + 4])[0] & 0x7FFFFFFF
    otp = binary % (10 ** digits)
    return str(otp).zfill(digits)


def parse_input(raw: str) -> dict:
    if raw.strip().lower().startswith("otpauth://"):
        u = urllib.parse.urlparse(raw.strip())
        qs = urllib.parse.parse_qs(u.query)
        secret = (qs.get("secret") or [""])[0]
        digits = int((qs.get("digits") or ["6"])[0])
        period = int((qs.get("period") or ["30"])[0])
        algo = (qs.get("algorithm") or ["SHA1"])[0]
        label = urllib.parse.unquote(u.path.lstrip("/"))
        return {"label": label, "secret": secret, "digits": digits, "period": period, "algorithm": algo}
    return {"label": "manual-secret", "secret": raw, "digits": 6, "period": 30, "algorithm": "SHA1"}


def run_self_test() -> int:
    seed_sha1 = b"12345678901234567890"
    vectors = [
        (59, "94287082"),
        (1111111109, "07081804"),
        (1111111111, "14050471"),
        (1234567890, "89005924"),
        (2000000000, "69279037"),
        (20000000000, "65353130"),
    ]
    for ts, expected in vectors:
        got = compute_totp(seed_sha1, ts, period=30, digits=8, algo="SHA1")
        if got != expected:
            print(f"FAIL at T={ts}: expected {expected}, got {got}", file=sys.stderr)
            return 1
    b32 = decode_base32_flexible("GEZD GNBV GY3T QOJQ GEZD GNBV GY3T QOJQ")
    assert b32 == seed_sha1, "Base32 decode mismatch"
    print(json.dumps({"self_test": "PASS", "rfc6238_vectors_verified": len(vectors)}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Air-gapped RFC 6238 TOTP & otpauth:// verifier (zero dependencies).")
    ap.add_argument("secret_or_uri", nargs="?", help="Base32 secret or otpauth://totp/... URI")
    ap.add_argument("--epoch", type=int, default=None, help="Override Unix timestamp (seconds)")
    ap.add_argument("--digits", type=int, default=None, help="Override OTP digits (6 or 8)")
    ap.add_argument("--period", type=int, default=None, help="Override TOTP step period (default 30s)")
    ap.add_argument("--self-test", action="store_true", help="Run official RFC 6238 Appendix B test vectors")
    args = ap.parse_args()

    if args.self_test:
        return run_self_test()
    if not args.secret_or_uri:
        ap.print_help()
        return 1

    cfg = parse_input(args.secret_or_uri)
    digits = args.digits or cfg["digits"]
    period = args.period or cfg["period"]
    now = args.epoch if args.epoch is not None else int(time.time())
    key = decode_base32_flexible(cfg["secret"])

    cur_code = compute_totp(key, now, period=period, digits=digits, algo=cfg["algorithm"])
    nxt_code = compute_totp(key, now + period, period=period, digits=digits, algo=cfg["algorithm"])
    rem = period - (now % period)

    print(json.dumps({
        "label": cfg["label"],
        "algorithm": cfg["algorithm"].upper(),
        "digits": digits,
        "period_sec": period,
        "epoch_sec": now,
        "seconds_remaining": rem,
        "current_totp": cur_code,
        "next_window_totp": nxt_code,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
