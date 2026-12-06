#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_vector_drawable_path_complexity_budgeter.py — Android VectorDrawable Path Complexity & Cold-Start Budgeter (MIT)
Audits res/drawable/*.xml VectorDrawables for excessive SVG/Bezier commands (>800 commands), oversized intrinsic dimensions
(>200dp bitmap cache bloat), and alpha group overdraw penalties.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
CMD_RE = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]")
DP_NUM_RE = re.compile(r"([0-9]+(?:\.[0-9]+)?)")


def parse_dp(val: str) -> float:
    m = DP_NUM_RE.search(val or "")
    return float(m.group(1)) if m else 0.0


def audit_vector_xml(xml_text: str, max_commands: int = 800, max_dp: float = 200.0) -> dict:
    root = ET.fromstring(xml_text)
    w_dp = parse_dp(root.attrib.get(f"{ANDROID_NS}width", "24dp"))
    h_dp = parse_dp(root.attrib.get(f"{ANDROID_NS}height", "24dp"))

    total_cmds = 0
    path_count = 0
    alpha_overdraw = 0
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag == "path":
            path_count += 1
            pdata = elem.attrib.get(f"{ANDROID_NS}pathData", "")
            total_cmds += len(CMD_RE.findall(pdata))
            if elem.attrib.get(f"{ANDROID_NS}fillAlpha") or elem.attrib.get(f"{ANDROID_NS}strokeAlpha"):
                alpha_overdraw += 1
        elif tag == "group" and elem.attrib.get(f"{ANDROID_NS}alpha"):
            alpha_overdraw += 1

    warnings = []
    if total_cmds > max_commands:
        warnings.append(f"Total path commands ({total_cmds}) exceed cold-start budget ({max_commands}); convert to WebP or simplify.")
    if w_dp > max_dp or h_dp > max_dp:
        warnings.append(f"Intrinsic size {w_dp}x{h_dp}dp exceeds {max_dp}dp VectorDrawable raster cache guideline.")
    return {
        "ok": len(warnings) == 0,
        "width_dp": w_dp,
        "height_dp": h_dp,
        "path_elements": path_count,
        "bezier_command_count": total_cmds,
        "alpha_blended_nodes": alpha_overdraw,
        "warnings": warnings,
    }


def run_self_test() -> int:
    clean_vec = (
        '<vector xmlns:android="http://schemas.android.com/apk/res/android" '
        'android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">'
        '<path android:fillColor="#10B981" android:pathData="M24,24h60v60h-60z"/></vector>'
    )
    r_ok = audit_vector_xml(clean_vec)
    assert r_ok["ok"] and r_ok["bezier_command_count"] == 5, r_ok

    heavy_vec = (
        '<vector xmlns:android="http://schemas.android.com/apk/res/android" '
        'android:width="512dp" android:height="512dp" android:viewportWidth="512" android:viewportHeight="512">'
        '<path android:fillColor="#FFF" android:pathData="' + ("M0,0L1,1Z" * 300) + '"/></vector>'
    )
    r_bad = audit_vector_xml(heavy_vec)
    assert not r_bad["ok"] and len(r_bad["warnings"]) == 2, r_bad
    print("SELF_TEST_OK", json.dumps({"cli": 54, "vector_budget_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Android VectorDrawable XML complexity & dp rasterization budget.")
    ap.add_argument("--xml", type=Path, help="Path to res/drawable/*.xml VectorDrawable")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.xml:
        ap.print_help()
        return 0
    rep = audit_vector_xml(args.xml.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
