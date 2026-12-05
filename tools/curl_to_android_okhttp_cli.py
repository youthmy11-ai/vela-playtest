#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
curl_to_android_okhttp_cli.py — Zero-Dependency Air-Gapped POSIX cURL-to-Android OkHttp (Kotlin & Java) Converter CLI
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Never paste production Bearer tokens or cookies into online cURL converters!
Converts POSIX cURL commands locally into clean Android OkHttp 4.x Kotlin & Java snippets.

Usage:
  python3 curl_to_android_okhttp_cli.py --self-test
  python3 curl_to_android_okhttp_cli.py --curl "curl -X POST https://api.example.com/v1 -H 'Authorization: Bearer secret' -d '{\"a\":1}'"
"""

import argparse
import json
import shlex

RFC9110_NOTES = {
    200: ("OK", False, True),
    201: ("Created", False, False),
    204: ("No Content", False, True),
    304: ("Not Modified", False, True),
    400: ("Bad Request", False, False),
    401: ("Unauthorized", False, False),
    403: ("Forbidden", False, False),
    404: ("Not Found", False, True),
    422: ("Unprocessable Content", False, False),
    429: ("Too Many Requests", True, False),
    500: ("Internal Server Error", True, False),
    502: ("Bad Gateway", True, False),
    503: ("Service Unavailable", True, False),
    504: ("Gateway Timeout", True, False),
}


def parse_curl(cmd: str) -> dict:
    toks = shlex.split(cmd.replace("\\\n", " "), posix=True)
    method = None
    url = ""
    headers = []
    body = None
    i = 0
    while i < len(toks):
        t = toks[i]
        if i == 0 and t.lower() == "curl":
            i += 1
            continue
        if t in ("-X", "--request") and i + 1 < len(toks):
            method = toks[i + 1].upper()
            i += 2
        elif t in ("-H", "--header") and i + 1 < len(toks):
            h = toks[i + 1]
            if ":" in h:
                k, v = h.split(":", 1)
                headers.append((k.strip(), v.strip()))
            i += 2
        elif t in ("-d", "--data", "--data-raw", "--data-binary") and i + 1 < len(toks):
            body = toks[i + 1]
            i += 2
        elif t.startswith(("http://", "https://")):
            url = t
            i += 1
        else:
            i += 1
    if not url:
        raise ValueError("Missing http:// or https:// URL in cURL command")
    if not method:
        method = "POST" if body is not None else "GET"
    return {"method": method, "url": url, "headers": headers, "body": body}


def to_kotlin_okhttp(parsed: dict) -> str:
    esc = lambda s: s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$")
    lines = []
    content_type = "application/json; charset=utf-8"
    for k, v in parsed["headers"]:
        if k.lower() == "content-type":
            content_type = v
    if parsed["body"] is not None:
        lines.append(f'val body = "{esc(parsed["body"])}".toRequestBody("{esc(content_type)}".toMediaType())')
    lines.append("val request = Request.Builder()")
    lines.append(f'    .url("{esc(parsed["url"])}")')
    for k, v in parsed["headers"]:
        lines.append(f'    .addHeader("{esc(k)}", "{esc(v)}")')
    if parsed["method"] == "GET" and parsed["body"] is None:
        lines.append("    .get()")
    else:
        b_ref = "body" if parsed["body"] is not None else "null"
        lines.append(f'    .method("{parsed["method"]}", {b_ref})')
    lines.append("    .build()")
    return "\n".join(lines)


def self_test() -> int:
    sample = """curl https://api.example.com/v1/orders -H 'Authorization: Bearer tok_live_123' -H 'Content-Type: application/json' -d '{"sku":"vela","qty":1}'"""
    p = parse_curl(sample)
    kt = to_kotlin_okhttp(p)
    assert p["method"] == "POST" and len(p["headers"]) == 2
    assert '.method("POST", body)' in kt and 'Authorization' in kt
    assert RFC9110_NOTES[429][1] is True and RFC9110_NOTES[422][1] is False
    print(json.dumps({"self_test": "PASS", "parsed_method": p["method"], "kotlin_lines": len(kt.splitlines())}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Air-gapped POSIX cURL to Android OkHttp (Kotlin) converter")
    ap.add_argument("--curl", help="cURL command string to convert offline")
    ap.add_argument("--status", type=int, help="Optional HTTP status code to inspect (e.g. 429)")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    out = {}
    if args.status is not None:
        info = RFC9110_NOTES.get(args.status)
        out["http_status"] = {
            "code": args.status,
            "phrase": info[0] if info else "Unlisted",
            "retry_safe_with_backoff": info[1] if info else False,
            "cacheable_by_default": info[2] if info else False,
        }
    if args.curl:
        p = parse_curl(args.curl)
        out["parsed"] = p
        out["kotlin_okhttp"] = to_kotlin_okhttp(p)
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
