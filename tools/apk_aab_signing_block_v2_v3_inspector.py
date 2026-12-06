#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apk_aab_signing_block_v2_v3_inspector.py — Zero-Dependency APK Sig Block 42 (v2/v3) & AAB JAR Signature Inspector (MIT)
Part of Lucci Digital Studio's Open-Source Android & Google Play Engineering Suite:
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Inspects `.apk` and `.aab` files without `apksigner` or Java:
  1. Locates ZIP End of Central Directory (EOCD) and checks for `APK Sig Block 42` right before Central Directory.
  2. Parses ID-value pairs inside APK Signing Block (`0x7109871a` = v2, `0xf05368c0` = v3, `0x42726577` = Verity padding).
  3. Checks `META-INF/*.RSA` / `*.EC` / `*.SF` upload-key signatures inside `.aab` bundles.
"""

import argparse
import json
import struct
import sys
import zipfile
from pathlib import Path

APK_SIG_MAGIC = b"APK Sig Block 42"
ID_V2 = 0x7109871A
ID_V3 = 0xF05368C0
ID_VERITY_PAD = 0x42726577


def find_eocd_cd_offset(data: bytes) -> int:
    # Search backwards for ZIP EOCD signature 0x06054b50
    max_comment = min(len(data), 65557)
    idx = data.rfind(b"PK\x05\x06", len(data) - max_comment)
    if idx < 0 or idx + 20 > len(data):
        raise ValueError("ZIP End of Central Directory (EOCD) not found")
    cd_offset = struct.unpack_from("<I", data, idx + 16)[0]
    return cd_offset


def inspect_apk_sig_block(data: bytes) -> dict:
    cd_offset = find_eocd_cd_offset(data)
    if cd_offset < 32 or data[cd_offset - 16 : cd_offset] != APK_SIG_MAGIC:
        return {"has_apk_sig_block": False, "v2": False, "v3": False, "verity_4kb_padded": False, "block_ids": []}

    size_footer = struct.unpack_from("<Q", data, cd_offset - 24)[0]
    block_start = cd_offset - 8 - size_footer
    if block_start < 0:
        return {"has_apk_sig_block": False, "v2": False, "v3": False, "verity_4kb_padded": False, "block_ids": []}

    size_header = struct.unpack_from("<Q", data, block_start)[0]
    if size_header != size_footer:
        raise ValueError("APK Signing Block header/footer size mismatch")

    pos = block_start + 8
    pairs_end = cd_offset - 24
    found_ids = []
    while pos + 12 <= pairs_end:
        pair_len = struct.unpack_from("<Q", data, pos)[0]
        pos += 8
        if pair_len < 4 or pos + pair_len > pairs_end:
            break
        pair_id = struct.unpack_from("<I", data, pos)[0]
        found_ids.append(pair_id)
        pos += pair_len

    return {
        "has_apk_sig_block": True,
        "v2": ID_V2 in found_ids,
        "v3": ID_V3 in found_ids,
        "verity_4kb_padded": ID_VERITY_PAD in found_ids,
        "block_ids": [f"0x{x:08x}" for x in found_ids],
    }


def inspect_bundle_or_apk_bytes(data: bytes, is_aab: bool = False) -> dict:
    import io

    sig_info = inspect_apk_sig_block(data)
    jar_sigs = []
    with zipfile.ZipFile(io.BytesIO(data), "r") as zf:
        for name in zf.namelist():
            up = name.upper()
            if up.startswith("META-INF/") and up.endswith((".RSA", ".EC", ".DSA", ".SF")):
                jar_sigs.append(name)

    ok = (len(jar_sigs) >= 2) if is_aab else (sig_info["v2"] or sig_info["v3"])
    return {
        "ok": ok,
        "kind": "aab" if is_aab else "apk",
        "jar_signature_entries": jar_sigs,
        **sig_info,
    }


def build_synthetic_v2_apk_bytes() -> bytes:
    # Build minimal valid ZIP in memory, then splice a synthetic APK Sig Block 42 with ID_V2 before Central Directory!
    import io

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_STORED) as zf:
        zf.writestr("AndroidManifest.xml", b"demo")
    raw_zip = buf.getvalue()
    cd_off = find_eocd_cd_offset(raw_zip)
    eocd_idx = raw_zip.rfind(b"PK\x05\x06")

    pair_payload = struct.pack("<I", ID_V2) + b"V2SIG"
    pair = struct.pack("<Q", len(pair_payload)) + pair_payload
    size_of_block = len(pair) + 8 + 16  # pairs + footer_size(8) + magic(16)
    sig_block = struct.pack("<Q", size_of_block) + pair + struct.pack("<Q", size_of_block) + APK_SIG_MAGIC

    new_cd_off = cd_off + len(sig_block)
    patched_eocd = bytearray(raw_zip[eocd_idx:])
    struct.pack_into("<I", patched_eocd, 16, new_cd_off)
    return raw_zip[:cd_off] + sig_block + raw_zip[cd_off:eocd_idx] + bytes(patched_eocd)


def run_self_test() -> int:
    apk_v2 = build_synthetic_v2_apk_bytes()
    r_apk = inspect_bundle_or_apk_bytes(apk_v2, is_aab=False)
    assert r_apk["ok"] and r_apk["has_apk_sig_block"] and r_apk["v2"], f"Expected v2 APK pass: {r_apk}"

    import io
    aab_buf = io.BytesIO()
    with zipfile.ZipFile(aab_buf, "w") as zf:
        zf.writestr("BundleConfig.pb", b"\x08\x01")
        zf.writestr("META-INF/UPLOAD.SF", b"Signature-Version: 1.0\r\n")
        zf.writestr("META-INF/UPLOAD.RSA", b"\x30\x82")
    r_aab = inspect_bundle_or_apk_bytes(aab_buf.getvalue(), is_aab=True)
    assert r_aab["ok"] and len(r_aab["jar_signature_entries"]) == 2, f"Expected signed AAB pass: {r_aab}"
    print("SELF_TEST_OK", json.dumps({"apk_v2": r_apk["v2"], "aab_sigs": r_aab["jar_signature_entries"]}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Inspect APK v2/v3 Signing Block & AAB Upload Key signatures.")
    ap.add_argument("--input", type=Path, help="Path to .apk or .aab")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.input or not args.input.is_file():
        ap.error("--input must point to an existing .apk or .aab file (or pass --self-test)")
    rep = inspect_bundle_or_apk_bytes(args.input.read_bytes(), is_aab=(args.input.suffix.lower() == ".aab"))
    print(json.dumps(rep, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
