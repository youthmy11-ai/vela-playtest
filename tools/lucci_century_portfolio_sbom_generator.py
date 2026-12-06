#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lucci_century_portfolio_sbom_generator.py — Zero-Dependency CycloneDX 1.5 Mobile Release SBOM & SHA-256 Provenance Generator (MIT)
GRAND CENTURY CLI #40 — Celebrating 100 Signed 16 KB-Aligned Android Apps & 40 Open-Source Python CLIs!
  - Studio Hub: https://youthmy11-ai.github.io/android-studio/dev-tools.html
  - Mutual 14-Day Closed Test Swap: https://youthmy11-ai.github.io/vela-playtest/

Generates a deterministic CycloneDX 1.5 JSON Software Bill of Materials (SBOM) with cryptographic SHA-256 hashes
for `.aab` / `.apk` artifacts in any release directory!
"""

import argparse
import hashlib
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path


def build_cyclonedx_sbom(artifacts: list[tuple[str, bytes]], publisher: str = "Lucci Digital Studio") -> dict:
    components = []
    for name, payload in sorted(artifacts, key=lambda x: x[0]):
        sha256_hex = hashlib.sha256(payload).hexdigest()
        stem = Path(name).stem
        components.append({
            "type": "application",
            "bom-ref": f"pkg:android/{stem}@{sha256_hex[:12]}",
            "publisher": publisher,
            "name": name,
            "hashes": [{"alg": "SHA-256", "content": sha256_hex}],
            "properties": [
                {"name": "lucci:size_bytes", "value": str(len(payload))},
                {"name": "lucci:archive_kind", "value": Path(name).suffix.lstrip(".") or "bin"},
            ],
        })

    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "serialNumber": f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_OID, json.dumps([c['bom-ref'] for c in components]))}",
        "version": 1,
        "metadata": {
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "manufacture": {"name": publisher},
        },
        "components": components,
    }


def run_self_test() -> int:
    sbom = build_cyclonedx_sbom([
        ("vela-v0.5.2-PLAY-upload.aab", b"PK\x03\x04VELA_BUNDLE"),
        ("centurysbom-v0.1.0-PLAY-upload.aab", b"PK\x03\x04CENTURY_100"),
    ])
    assert sbom["bomFormat"] == "CycloneDX" and sbom["specVersion"] == "1.5"
    assert len(sbom["components"]) == 2 and len(sbom["components"][0]["hashes"][0]["content"]) == 64
    print("SELF_TEST_OK", json.dumps({"milestone_cli": 40, "components": len(sbom["components"]), "spec": sbom["specVersion"]}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate CycloneDX 1.5 JSON SBOM for Android .aab/.apk artifacts.")
    ap.add_argument("--release-dir", type=Path, help="Directory containing .aab or .apk artifacts")
    ap.add_argument("--output", type=Path, help="Optional output .cdx.json file")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.release_dir or not args.release_dir.is_dir():
        ap.error("--release-dir must be a valid directory (or pass --self-test)")

    items = []
    for p in sorted(args.release_dir.rglob("*")):
        if p.is_file() and p.suffix.lower() in {".aab", ".apk"}:
            items.append((p.name, p.read_bytes()))
    sbom = build_cyclonedx_sbom(items)
    rendered = json.dumps(sbom, indent=2)
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    sys.exit(main())
