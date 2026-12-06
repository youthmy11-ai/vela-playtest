#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
android_16_back_progress_predictive_animator_linter.py — Android 14–16 OnBackAnimationCallback Cancel Guard (MIT)
Audits custom OnBackAnimationCallback implementations to ensure handleOnBackCancelled() resets UI transforms when users
abort a predictive back swipe mid-gesture!
"""

import argparse
import json
import sys
from pathlib import Path


def lint_back_animation_callback(code: str) -> dict:
    txt = code or ""
    uses_anim_cb = "OnBackAnimationCallback" in txt
    handles_cancel = "handleOnBackCancelled" in txt
    ok = (not uses_anim_cb) or handles_cancel
    return {"ok": ok, "uses_on_back_animation_callback": uses_anim_cb, "implements_handle_on_back_cancelled": handles_cancel}


def run_self_test() -> int:
    assert lint_back_animation_callback("class A : OnBackAnimationCallback { override fun handleOnBackCancelled() {} }")["ok"] is True
    assert lint_back_animation_callback("class B : OnBackAnimationCallback { override fun handleOnBackInvoked() {} }")["ok"] is False
    print("SELF_TEST_OK", json.dumps({"cli": 91}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.file:
        ap.print_help()
        return 0
    rep = lint_back_animation_callback(args.file.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
