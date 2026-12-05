#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
csv_rfc4180_to_sqlite_ddl.py — Zero-Dependency RFC 4180 CSV Schema Inferencer & SQLite DDL Generator
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Usage:
  python3 csv_rfc4180_to_sqlite_ddl.py --self-test
  python3 csv_rfc4180_to_sqlite_ddl.py promo_codes.csv --table play_codes
"""

import argparse
import csv
import io
import json
import re
from pathlib import Path


def sanitize_ident(raw: str, idx: int) -> str:
    s = re.sub(r"[^a-z0-9_]+", "_", (raw or "").strip().lower()).strip("_")
    if not s or s[0].isdigit():
        s = f"col_{s or idx}"
    return s


def infer_col_type(values: list[str]) -> tuple[str, bool]:
    non_empty = [v.strip() for v in values if v.strip() != ""]
    nullable = len(non_empty) < len(values) or not values
    if not non_empty:
        return "TEXT", True
    all_int = True
    all_real = True
    for v in non_empty:
        try:
            int(v)
        except ValueError:
            all_int = False
        try:
            float(v)
        except ValueError:
            all_real = False
    if all_int:
        return "INTEGER", nullable
    if all_real:
        return "REAL", nullable
    return "TEXT", nullable


def csv_to_ddl(csv_text: str, table_name: str = "imported_data") -> str:
    rows = [r for r in csv.reader(io.StringIO(csv_text)) if any(cell != "" for cell in r)]
    if not rows:
        return "-- Empty CSV"
    headers, data = rows[0], rows[1:]
    tbl = sanitize_ident(table_name, 0)
    lines = ['  "id" INTEGER PRIMARY KEY AUTOINCREMENT']
    for idx, h in enumerate(headers):
        col = sanitize_ident(h, idx + 1)
        vals = [r[idx] if idx < len(r) else "" for r in data]
        sql_type, nullable = infer_col_type(vals)
        nn = "" if (nullable or not data) else " NOT NULL"
        lines.append(f'  "{col}" {sql_type}{nn}')
    return f'CREATE TABLE IF NOT EXISTS "{tbl}" (\n' + ",\n".join(lines) + "\n);"


def self_test() -> int:
    sample = 'Promo Code,App,Days,Rating\n"VELA,01","Vela ""Arcade""",14,4.95\nVELA02,Prism,15,5.0\n'
    ddl = csv_to_ddl(sample, "Play Testers 2026")
    assert '"play_testers_2026"' in ddl
    assert '"promo_code" TEXT NOT NULL' in ddl
    assert '"days" INTEGER NOT NULL' in ddl
    assert '"rating" REAL NOT NULL' in ddl
    print(json.dumps({"self_test": "PASS", "checks_verified": 4}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Infer SQLite CREATE TABLE DDL from RFC 4180 CSV")
    ap.add_argument("csv_file", nargs="?")
    ap.add_argument("--table", default="imported_data")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.csv_file:
        ap.print_help()
        return 1
    raw = Path(args.csv_file).read_text(encoding="utf-8-sig", errors="replace")
    print(csv_to_ddl(raw, args.table))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
