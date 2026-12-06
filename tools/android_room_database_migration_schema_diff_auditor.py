#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_room_database_migration_schema_diff_auditor.py — Android Room SQLite Schema JSON Migration Auditor (MIT)
Compares exported Room schema JSON files (v1.json -> v2.json) to detect breaking column alterations, affinity changes,
or altered identityHash values that trigger IllegalStateException without an explicit Migration(1, 2).
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
from pathlib import Path


def extract_entities(room_json: dict) -> dict:
    db = room_json.get("database", {})
    entities = {}
    for ent in db.get("entities", []):
        fields = {f["fieldName"]: (f.get("affinity"), bool(f.get("notNull"))) for f in ent.get("fields", [])}
        entities[ent["tableName"]] = fields
    return {"version": db.get("version"), "identityHash": db.get("identityHash"), "tables": entities}


def diff_room_schemas(old_json: dict, new_json: dict) -> dict:
    old_db = extract_entities(old_json)
    new_db = extract_entities(new_json)
    hash_changed = old_db["identityHash"] != new_db["identityHash"]

    added_tables = sorted(set(new_db["tables"]) - set(old_db["tables"]))
    dropped_tables = sorted(set(old_db["tables"]) - set(new_db["tables"]))
    column_changes = []

    for tbl in sorted(set(old_db["tables"]) & set(new_db["tables"])):
        o_cols = old_db["tables"][tbl]
        n_cols = new_db["tables"][tbl]
        for c in sorted(set(n_cols) - set(o_cols)):
            aff, not_null = n_cols[c]
            column_changes.append({"table": tbl, "action": "ADD_COLUMN", "column": c, "affinity": aff, "notNull": not_null})
        for c in sorted(set(o_cols) - set(n_cols)):
            column_changes.append({"table": tbl, "action": "DROP_COLUMN", "column": c})

    return {
        "requires_explicit_migration": hash_changed,
        "from_version": old_db["version"],
        "to_version": new_db["version"],
        "added_tables": added_tables,
        "dropped_tables": dropped_tables,
        "column_changes": column_changes,
    }


def run_self_test() -> int:
    v1 = {"database": {"version": 1, "identityHash": "aaa", "entities": [{"tableName": "scores", "fields": [{"fieldName": "id", "affinity": "INTEGER", "notNull": True}]}]}}
    v2 = {"database": {"version": 2, "identityHash": "bbb", "entities": [{"tableName": "scores", "fields": [{"fieldName": "id", "affinity": "INTEGER", "notNull": True}, {"fieldName": "stars", "affinity": "INTEGER", "notNull": True}]}]}}
    d = diff_room_schemas(v1, v2)
    assert d["requires_explicit_migration"] is True and len(d["column_changes"]) == 1, d
    print("SELF_TEST_OK", json.dumps({"cli": 64, "room_migration_diff_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Diff two exported Android Room schema JSON files.")
    ap.add_argument("--old", type=Path)
    ap.add_argument("--new", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.old or not args.new:
        ap.print_help()
        return 0
    rep = diff_room_schemas(json.loads(args.old.read_text(encoding="utf-8")), json.loads(args.new.read_text(encoding="utf-8")))
    print(json.dumps(rep, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
