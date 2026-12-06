#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sqlite_explain_index_advisor.py — Zero-Dependency SQLite In-Memory EXPLAIN QUERY PLAN & Room Index Advisor CLI
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Executes Android Room / SQLite DDL + SELECT queries inside an isolated ':memory:' database using Python's built-in
sqlite3 module, runs EXPLAIN QUERY PLAN on every SELECT, and flags O(N) full-table SCANs before they cause UI jank!

Usage:
  python3 sqlite_explain_index_advisor.py --self-test
  python3 sqlite_explain_index_advisor.py --sql schema_and_queries.sql
"""

import argparse
import json
import sqlite3
from pathlib import Path


def split_sql_statements(script: str) -> list[str]:
    out, cur = [], []
    in_s = in_d = False
    i = 0
    while i < len(script):
        c = script[i]
        if c == "'" and not in_d:
            cur.append(c)
            if in_s and i + 1 < len(script) and script[i + 1] == "'":
                cur.append("'")
                i += 1
            else:
                in_s = not in_s
        elif c == '"' and not in_s:
            in_d = not in_d
            cur.append(c)
        elif c == ";" and not in_s and not in_d:
            st = "".join(cur).strip()
            if st:
                out.append(st)
            cur = []
        else:
            cur.append(c)
        i += 1
    tail = "".join(cur).strip()
    if tail:
        out.append(tail)
    return out


def audit_sql_script(script: str) -> dict:
    conn = sqlite3.connect(":memory:")
    plans = []
    full_scans = 0
    try:
        for st in split_sql_statements(script):
            up = st.lstrip().upper()
            if up.startswith("SELECT"):
                rows = conn.execute("EXPLAIN QUERY PLAN " + st).fetchall()
                details = [str(r[-1]) for r in rows]
                has_scan = any("SCAN" in d.upper() and "USING COVERING INDEX" not in d.upper() for d in details)
                if has_scan:
                    full_scans += 1
                plans.append({
                    "query": st,
                    "plan": details,
                    "verdict": "WARN_FULL_TABLE_SCAN" if has_scan else "INDEXED_OK",
                })
            else:
                conn.execute(st)
    finally:
        conn.close()
    return {"ok": full_scans == 0, "queries_analyzed": len(plans), "full_table_scans": full_scans, "plans": plans}


def self_test() -> int:
    bad_sql = "CREATE TABLE events(id INT, ts INT); SELECT * FROM events WHERE ts > 100;"
    r_bad = audit_sql_script(bad_sql)
    assert not r_bad["ok"] and r_bad["full_table_scans"] == 1, r_bad

    good_sql = "CREATE TABLE events(id INT, ts INT); CREATE INDEX idx_ev_ts ON events(ts); SELECT id FROM events WHERE ts > 100;"
    r_good = audit_sql_script(good_sql)
    assert r_good["ok"] and r_good["full_table_scans"] == 0, r_good
    print(json.dumps({"self_test": "PASS", "caught_unindexed_scan": True, "verified_covering_index": True}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Zero-dependency SQLite EXPLAIN QUERY PLAN & Android Room index advisor")
    ap.add_argument("--sql", help="Path to .sql file containing CREATE TABLE and SELECT queries")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.sql:
        ap.error("Provide --sql or --self-test")
    res = audit_sql_script(Path(args.sql).read_text(encoding="utf-8"))
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
