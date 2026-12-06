#!/usr/bin/env python3
"""
android_16kb_play_preflight.py — Zero-dependency Google Play 16 KB ELF Page-Size & Listing Pre-Flight CLI
Maintained by Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/)
Active 14-Day Mutual Closed Playtest: https://youthmy11-ai.github.io/vela-playtest/

Usage:
  python android_16kb_play_preflight.py path/to/app-release.aab [--listing store-listing.json]
"""

import argparse
import hashlib
import json
import struct
import sys
import zipfile
from pathlib import Path


def inspect_bundle_16kb(bundle_path: Path) -> dict:
    libraries = []
    all_64bit_aligned = True
    with zipfile.ZipFile(bundle_path, "r") as zf:
        for entry in zf.namelist():
            if not entry.endswith(".so"):
                continue
            blob = zf.read(entry)
            if len(blob) < 64 or blob[:4] != b"\x7fELF" or blob[5] != 1:
                continue
            is_elf64 = blob[4] == 2
            phoff = struct.unpack_from("<Q" if is_elf64 else "<I", blob, 32 if is_elf64 else 28)[0]
            entsize, phnum = struct.unpack_from("<HH", blob, 54 if is_elf64 else 42)
            load_aligns = []
            for idx in range(phnum):
                fields = struct.unpack_from("<IIQQQQQQ" if is_elf64 else "<IIIIIIII", blob, phoff + idx * entsize)
                if fields[0] == 1:  # PT_LOAD
                    load_aligns.append(fields[7])
            must_be_16kb = ("/arm64-v8a/" in entry) or ("/x86_64/" in entry)
            min_align = min(load_aligns) if load_aligns else 0
            passed = (not must_be_16kb) or all(a >= 16384 for a in load_aligns)
            if not passed:
                all_64bit_aligned = False
            libraries.append({
                "path": entry,
                "abi_64bit": must_be_16kb,
                "min_pt_load_align": min_align,
                "passes_16kb": passed,
            })

    sha256 = hashlib.sha256(bundle_path.read_bytes()).hexdigest()
    return {
        "file": str(bundle_path),
        "size_bytes": bundle_path.stat().st_size,
        "sha256": sha256,
        "native_so_count": len(libraries),
        "passes_google_play_16kb": all_64bit_aligned,
        "libraries": libraries,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Google Play 16 KB ELF alignment & listing limits.")
    parser.add_argument("bundle", nargs="?", type=Path, help="Path to .aab or .apk file")
    parser.add_argument("--listing", type=Path, help="Optional JSON with title, short_description, full_description")
    parser.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = parser.parse_args()

    if args.self_test:
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "sample.aab"
            with zipfile.ZipFile(p, "w") as zf:
                zf.writestr("base/dex/classes.dex", b"dex\n035\x00")
            rep = inspect_bundle_16kb(p)
            assert rep["passes_google_play_16kb"] and rep["native_so_count"] == 0
        print("SELF_TEST_OK", json.dumps({"16kb_preflight": True}))
        return 0

    if not args.bundle or not args.bundle.is_file():
        print(json.dumps({"error": f"File not found: {args.bundle}"}), file=sys.stderr)
        return 2

    report = inspect_bundle_16kb(args.bundle)
    listing_ok = True
    if args.listing and args.listing.is_file():
        data = json.loads(args.listing.read_text(encoding="utf-8"))
        t_len = len(data.get("title", ""))
        s_len = len(data.get("short_description", ""))
        f_len = len(data.get("full_description", ""))
        listing_ok = (0 < t_len <= 30) and (0 < s_len <= 80) and (0 < f_len <= 4000)
        report["store_listing_check"] = {
            "title_chars": f"{t_len}/30",
            "short_chars": f"{s_len}/80",
            "full_chars": f"{f_len}/4000",
            "passes_limits": listing_ok,
        }

    print(json.dumps(report, indent=2))
    return 0 if (report["passes_google_play_16kb"] and listing_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
