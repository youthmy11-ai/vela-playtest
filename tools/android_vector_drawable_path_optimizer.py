#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_vector_drawable_path_optimizer.py — Zero-Dependency Android VectorDrawable Auditor & Float Compactor (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite:
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Audits Android `res/drawable/*.xml` `<vector>` assets for:
  1. Oversized intrinsic `android:width` / `android:height > 200dp` (Android Lint VectorRaster GPU warning).
  2. Ultra-long `android:pathData` strings (`> 800` chars) that stall UI-thread first-frame rasterization.
  3. Excess decimal precision (`12.3499999` -> `12.35`) to shrink compiled AAPT2 binary resources safely.
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
FLOAT_RE = re.compile(r"-?\d+\.\d{3,}")


def compact_path_data(path_data: str, decimals: int = 2) -> str:
    def _round_match(m: re.Match) -> str:
        val = round(float(m.group(0)), decimals)
        s = f"{val:.{decimals}f}".rstrip("0").rstrip(".")
        return "0" if s in ("-0", "") else s

    compacted = FLOAT_RE.sub(_round_match, path_data)
    compacted = re.sub(r"\s+", " ", compacted).strip()
    return compacted


def parse_dp(dim: str) -> float:
    m = re.match(r"^\s*([0-9.]+)\s*(?:dp|dip|px)?\s*$", dim or "")
    return float(m.group(1)) if m else 0.0


def audit_vector_xml(xml_text: str) -> dict:
    issues = []
    root = ET.fromstring(xml_text)
    tag_short = root.tag.split("}")[-1]
    if tag_short != "vector":
        return {"ok": False, "issues": [{"rule": "NOT_VECTOR_ROOT", "severity": "ERROR", "detail": f"Root tag is '{tag_short}', expected 'vector'"}]}

    w_dp = parse_dp(root.attrib.get(ANDROID_NS + "width", ""))
    h_dp = parse_dp(root.attrib.get(ANDROID_NS + "height", ""))
    if w_dp > 200 or h_dp > 200:
        issues.append({
            "rule": "OVERSIZED_VECTOR_DP",
            "severity": "WARN",
            "detail": f"Intrinsic size {w_dp}dp x {h_dp}dp exceeds Android's 200dp GPU cache recommendation",
        })

    total_orig_chars = 0
    total_compacted_chars = 0
    path_count = 0
    for elem in root.iter():
        if elem.tag.split("}")[-1] == "path":
            path_count += 1
            pdata = elem.attrib.get(ANDROID_NS + "pathData", "")
            total_orig_chars += len(pdata)
            comp = compact_path_data(pdata)
            total_compacted_chars += len(comp)
            if len(pdata) > 800:
                issues.append({
                    "rule": "LONG_PATH_DATA",
                    "severity": "WARN",
                    "detail": f"<path> # {path_count} has {len(pdata)} chars (> 800 Android Lint threshold)",
                })

    saved = max(0, total_orig_chars - total_compacted_chars)
    return {
        "ok": not any(i["severity"] == "ERROR" for i in issues),
        "width_dp": w_dp,
        "height_dp": h_dp,
        "path_count": path_count,
        "orig_path_chars": total_orig_chars,
        "compacted_path_chars": total_compacted_chars,
        "potential_chars_saved": saved,
        "issues": issues,
    }


def run_self_test() -> int:
    clean_vec = """<vector xmlns:android="http://schemas.android.com/apk/res/android"
        android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
        <path android:fillColor="#10B981" android:pathData="M24.123456,30.99991 L83.87654,31.00001 z"/>
    </vector>"""
    r1 = audit_vector_xml(clean_vec)
    assert r1["ok"] and len(r1["issues"]) == 0 and r1["potential_chars_saved"] >= 8, f"Unexpected r1: {r1}"

    heavy_vec = f"""<vector xmlns:android="http://schemas.android.com/apk/res/android"
        android:width="512dp" android:height="512dp" android:viewportWidth="512" android:viewportHeight="512">
        <path android:fillColor="#EF4444" android:pathData="M0,0 {'L10.1234,20.5678 ' * 60}z"/>
    </vector>"""
    r2 = audit_vector_xml(heavy_vec)
    rules = {i["rule"] for i in r2["issues"]}
    assert {"OVERSIZED_VECTOR_DP", "LONG_PATH_DATA"}.issubset(rules), f"Expected warnings, got {r2}"
    print("SELF_TEST_OK", json.dumps({"saved_chars": r1["potential_chars_saved"], "caught": sorted(rules)}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit and compact Android VectorDrawable XML files.")
    ap.add_argument("--input", type=Path, help="Path to vector XML file or res/drawable directory")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.exists():
        ap.error("--input must point to an existing XML file or directory (or pass --self-test)")

    files = [args.input] if args.input.is_file() else sorted(args.input.glob("*.xml"))
    reports = {}
    for f in files:
        txt = f.read_text(encoding="utf-8", errors="ignore")
        if "<vector" in txt:
            reports[str(f)] = audit_vector_xml(txt)
    print(json.dumps({"scanned_vectors": len(reports), "reports": reports}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
