#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dotenv_secret_leak_redactor.py — Air-Gapped .env / gradle.properties Linter & Safe .env.example Generator CLI
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Audits .env, local.properties, and gradle.properties completely offline (Python 3.9+ stdlib only):
  1. Flags duplicate keys that silently override earlier config lines.
  2. Catches missing '=' assignments and unclosed single/double quotes.
  3. Masks API keys, Bearer/JWT tokens, private keys, and embedded database URI credentials into a clean .env.example!

Usage:
  python3 dotenv_secret_leak_redactor.py --self-test
  python3 dotenv_secret_leak_redactor.py --input .env --write-example .env.example
"""

import argparse
import json
import re
from pathlib import Path

KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.-]*$")
SECRET_NAME_RE = re.compile(r"(?i).*(SECRET|PASSWORD|PASSWD|TOKEN|API_KEY|APIKEY|PRIVATE_KEY|MNEMONIC|AUTH_KEY|WEBHOOK|SIGNING).*")
SECRET_VAL_RE = re.compile(r"^(sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{16,}|AIza[0-9A-Za-z_-]{20,}|0x[0-9a-fA-F]{64}|eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\..*)$")
DB_CRED_RE = re.compile(r"^(postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^/:\s]+:[^@\s]+@.*", re.IGNORECASE)


def strip_quotes(val: str) -> str:
    t = val.strip()
    if len(t) >= 2 and ((t[0] == '"' and t[-1] == '"') or (t[0] == "'" and t[-1] == "'")):
        return t[1:-1]
    return t


def is_sensitive(key: str, val: str) -> bool:
    clean = strip_quotes(val).strip()
    if not clean or clean.lower() in ("true", "false") or clean.lower().startswith("<your_"):
        return False
    return bool(SECRET_NAME_RE.match(key) or SECRET_VAL_RE.match(clean) or DB_CRED_RE.match(clean))


def audit_env_text(text: str) -> dict:
    seen = set()
    dups = []
    errors = []
    secret_keys = []
    out_lines = []
    entries = 0

    for idx, raw in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        t = raw.strip()
        if not t or t.startswith("#") or t.startswith(";"):
            out_lines.append(raw)
            continue
        work = t[7:].strip() if t.startswith("export ") else t
        if "=" not in work or work.startswith("="):
            errors.append(f"Line {idx}: Missing '=' assignment")
            out_lines.append(f"# INVALID_LINE_{idx}")
            continue
        k, v = work.split("=", 1)
        k, v = k.strip(), v.strip()
        if not KEY_RE.match(k):
            errors.append(f"Line {idx}: Invalid key '{k}'")
        if (v.startswith('"') and not (len(v) >= 2 and v.endswith('"') and not v.endswith(r'\"'))) or (
            v.startswith("'") and not (len(v) >= 2 and v.endswith("'"))
        ):
            errors.append(f"Line {idx}: Unclosed quote on '{k}'")
        if k in seen and k not in dups:
            dups.append(k)
        seen.add(k)
        entries += 1

        if is_sensitive(k, v):
            secret_keys.append(k)
            norm = re.sub(r"[^A-Z0-9]+", "_", k.upper())
            clean_v = strip_quotes(v)
            if DB_CRED_RE.match(clean_v):
                scheme = clean_v.split("://", 1)[0]
                out_lines.append(f"{k}={scheme}://<USER>:<PASSWORD>@localhost:5432/app")
            else:
                out_lines.append(f"{k}=<YOUR_{norm}>")
        else:
            out_lines.append(f"{k}={v}")

    return {
        "ok": len(errors) == 0,
        "entries": entries,
        "secrets_masked": len(secret_keys),
        "secret_keys": secret_keys,
        "duplicate_keys": dups,
        "syntax_errors": errors,
        "safe_example": "\n".join(out_lines).strip(),
    }


def self_test() -> int:
    sample = "\n".join([
        "# Sample Android/Backend env",
        "PORT=8080",
        "OPENAI_API_KEY=sk-proj-secretvalue12345678",
        "DATABASE_URL=postgres://admin:TopSecret99@db.host:5432/prod",
        "PORT=9000",
    ])
    res = audit_env_text(sample)
    assert res["ok"] and res["entries"] == 4, res
    assert res["secrets_masked"] == 2 and res["duplicate_keys"] == ["PORT"], res
    assert "TopSecret99" not in res["safe_example"] and "sk-proj-" not in res["safe_example"], res
    print(json.dumps({"self_test": "PASS", "secrets_masked": res["secrets_masked"], "duplicates_caught": res["duplicate_keys"]}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Air-gapped .env & gradle.properties secret redactor & linter")
    ap.add_argument("--input", help="Path to .env or .properties file")
    ap.add_argument("--write-example", help="Optional output path for masked .env.example")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.input:
        ap.error("Provide --input or --self-test")

    res = audit_env_text(Path(args.input).read_text(encoding="utf-8"))
    if args.write_example:
        Path(args.write_example).write_text(res["safe_example"] + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "safe_example"}, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
