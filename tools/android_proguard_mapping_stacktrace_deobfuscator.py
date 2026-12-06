#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_proguard_mapping_stacktrace_deobfuscator.py — Zero-Dependency R8 / ProGuard Stacktrace Retrace CLI (MIT)
Parses R8/ProGuard mapping.txt files and deobfuscates minified Android crash stacktraces offline in pure Python.
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/
"""

import argparse
import json
import re
import sys
from pathlib import Path

CLASS_HEADER_RE = re.compile(r"^(\S+)\s+->\s+(\S+):$")
METHOD_LINE_RE = re.compile(r"^\s*(?:(\d+):(\d+):)?(\S+)\s+([A-Za-z0-9_<>$]+)\(([^)]*)\)(?::\d+(?::\d+)?)?\s+->\s+([A-Za-z0-9_<>$]+)$")
STACK_FRAME_RE = re.compile(r"^(\s*at\s+)([A-Za-z0-9_.$]+)\.([A-Za-z0-9_<>$]+)\(([^:)]+)(?::(\d+))?\)(.*)$")


def parse_mapping(mapping_text: str) -> dict:
    classes = {}
    methods = {}
    cur_orig = None
    cur_obf = None
    for raw in mapping_text.splitlines():
        line = raw.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        cm = CLASS_HEADER_RE.match(line)
        if cm:
            cur_orig, cur_obf = cm.group(1), cm.group(2)
            classes[cur_obf] = cur_orig
            continue
        if cur_obf:
            mm = METHOD_LINE_RE.match(line)
            if mm:
                s_ln, e_ln, _ret, orig_m, _args, obf_m = mm.groups()
                methods.setdefault((cur_obf, obf_m), []).append({
                    "start": int(s_ln) if s_ln else None,
                    "end": int(e_ln) if e_ln else None,
                    "orig_method": orig_m,
                })
    return {"classes": classes, "methods": methods}


def retrace_stacktrace(mapping_text: str, stacktrace_text: str) -> str:
    mp = parse_mapping(mapping_text)
    out = []
    for line in stacktrace_text.splitlines():
        fm = STACK_FRAME_RE.match(line)
        if not fm:
            out.append(line)
            continue
        prefix, obf_cls, obf_m, src_file, ln_s, suffix = fm.groups()
        orig_cls = mp["classes"].get(obf_cls, obf_cls)
        orig_m = obf_m
        ln = int(ln_s) if ln_s else None
        candidates = mp["methods"].get((obf_cls, obf_m), [])
        if candidates:
            orig_m = candidates[0]["orig_method"]
            if ln is not None:
                for c in candidates:
                    if c["start"] is not None and c["end"] is not None and c["start"] <= ln <= c["end"]:
                        orig_m = c["orig_method"]
                        break
        simple_file = orig_cls.split(".")[-1].split("$")[0] + ".java"
        loc = f"{simple_file}:{ln}" if ln is not None else simple_file
        out.append(f"{prefix}{orig_cls}.{orig_m}({loc}){suffix}")
    return "\n".join(out)


def run_self_test() -> int:
    mapping = (
        "com.vela.arcade.PhysicsEngine -> a.b:\n"
        "    10:25:void stepOrbit(float) -> a\n"
    )
    crash = "java.lang.IllegalStateException: boom\n\tat a.b.a(SourceFile:18)"
    retraced = retrace_stacktrace(mapping, crash)
    assert "com.vela.arcade.PhysicsEngine.stepOrbit(PhysicsEngine.java:18)" in retraced, retraced
    print("SELF_TEST_OK", json.dumps({"cli": 58, "r8_retrace_verified": True}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Deobfuscate R8/ProGuard stacktraces using mapping.txt in pure Python.")
    ap.add_argument("--mapping", type=Path)
    ap.add_argument("--stacktrace", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.mapping or not args.stacktrace:
        ap.print_help()
        return 0
    print(retrace_stacktrace(args.mapping.read_text(encoding="utf-8"), args.stacktrace.read_text(encoding="utf-8")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
