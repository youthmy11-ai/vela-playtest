#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_backup_extraction_rules_xml_auditor.py — Android 12+ `data_extraction_rules.xml` Cloud-Backup Leak Auditor (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite (CLI #49):
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def audit_extraction_rules(xml_text: str) -> dict:
    issues = []
    root = ET.fromstring(xml_text)
    if root.tag != "data-extraction-rules":
        issues.append({"rule": "WRONG_ROOT_ELEMENT", "severity": "ERROR", "detail": f"Expected <data-extraction-rules>, got <{root.tag}>."})
        return {"ok": False, "issues": issues}

    cloud = root.find("cloud-backup")
    if cloud is None:
        issues.append({"rule": "MISSING_CLOUD_BACKUP_SECTION", "severity": "WARNING", "detail": "Missing <cloud-backup> section; default rules back up all files & databases to Google Drive."})
    else:
        includes = [(el.attrib.get("domain"), el.attrib.get("path")) for el in cloud.findall("include")]
        excludes = {(el.attrib.get("domain"), el.attrib.get("path")) for el in cloud.findall("exclude")}
        if ("sharedpref", ".") in includes and not any(d == "sharedpref" for d, _ in excludes):
            issues.append({"rule": "UNFILTERED_SHAREDPREF_CLOUD_BACKUP", "severity": "WARNING", "detail": "Backing up all sharedpref ('.') without excluding auth/encrypted prefs may leak device-bound tokens."})

    ok = not any(i["severity"] == "ERROR" for i in issues)
    return {"ok": ok, "issues": issues}


def run_self_test() -> int:
    good = """<data-extraction-rules>
      <cloud-backup><exclude domain="sharedpref" path="secret_tokens.xml"/></cloud-backup>
      <device-transfer><exclude domain="sharedpref" path="secret_tokens.xml"/></device-transfer>
    </data-extraction-rules>"""
    assert audit_extraction_rules(good)["ok"]
    bad = "<full-backup-content/>"
    assert not audit_extraction_rules(bad)["ok"]
    print("SELF_TEST_OK", json.dumps({"cli": 49}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Android 12+ data_extraction_rules.xml.")
    ap.add_argument("--input", type=Path, help="Path to data_extraction_rules.xml")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to XML file (or pass --self-test)")
    rep = audit_extraction_rules(args.input.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
