#!/usr/bin/env python3
"""
jwt_pkce_offline_auditor.py — Zero-dependency offline RFC 7519 JWT security auditor & RFC 7636 PKCE S256 generator.
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
"""

import argparse
import base64
import hashlib
import json
import secrets
import string
import sys
import time


def b64url_decode(seg: str) -> bytes:
    s = seg.strip().replace("-", "+").replace("_", "/")
    pad = (-len(s)) % 4
    return base64.b64decode(s + ("=" * pad))


def b64url_encode_nopad(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def inspect_jwt(token: str, now_ts: int | None = None) -> dict:
    now = int(now_ts if now_ts is not None else time.time())
    tok = token.strip()
    if tok.lower().startswith("bearer "):
        tok = tok[7:].strip()
    parts = tok.split(".")
    if len(parts) != 3:
        raise ValueError("Expected 3 dot-separated JWT segments")
    header = json.loads(b64url_decode(parts[0]).decode("utf-8"))
    payload = json.loads(b64url_decode(parts[1]).decode("utf-8"))
    sig = b64url_decode(parts[2]) if parts[2] else b""
    alg = str(header.get("alg", "UNKNOWN"))
    warnings = []
    if alg.lower() == "none" or len(sig) == 0:
        warnings.append("CRITICAL: Unsigned JWT (alg=none or empty signature)")
    exp = payload.get("exp")
    exp_status = "no_exp_claim"
    if isinstance(exp, (int, float)):
        rem = int(exp) - now
        exp_status = f"valid_{rem}s" if rem >= 0 else f"expired_{-rem}s_ago"
        if rem < 0:
            warnings.append(f"Token expired {-rem}s ago")
    return {
        "alg": alg,
        "header": header,
        "payload": payload,
        "signature_bytes": len(sig),
        "exp_status": exp_status,
        "warnings": warnings,
    }


def generate_pkce_pair(length: int = 64) -> dict:
    alphabet = string.ascii_letters + string.digits + "-._~"
    verifier = "".join(secrets.choice(alphabet) for _ in range(max(43, min(128, length))))
    challenge = b64url_encode_nopad(hashlib.sha256(verifier.encode("ascii")).digest())
    return {"code_verifier": verifier, "code_challenge": challenge, "code_challenge_method": "S256"}


def main() -> None:
    ap = argparse.ArgumentParser(description="Offline JWT Security Auditor & OAuth2 PKCE S256 Generator")
    ap.add_argument("--jwt", help="Inspect a JWT or 'Bearer <token>' string offline")
    ap.add_argument("--pkce", action="store_true", help="Generate a fresh RFC 7636 PKCE S256 pair")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        pair = generate_pkce_pair(64)
        assert len(pair["code_verifier"]) == 64 and pair["code_challenge_method"] == "S256"
        hdr = b64url_encode_nopad(b'{"alg":"none"}')
        pld = b64url_encode_nopad(b'{"sub":"test"}')
        res = inspect_jwt(f"{hdr}.{pld}.")
        assert any("alg=none" in w for w in res["warnings"])
        print("SELF_TEST_OK", json.dumps({"pkce_ok": True, "alg_none_caught": True}))
        return
    out = {}
    if args.jwt:
        out["jwt_audit"] = inspect_jwt(args.jwt)
    if args.pkce or not args.jwt:
        out["pkce_s256"] = generate_pkce_pair()
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
