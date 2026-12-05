#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
wav_pcm_test_tone_generator.py — Zero-Dependency 16-Bit RIFF WAV Reference Tone & Pitch Analyzer CLI
MIT License · Lucci Digital Studio (https://youthmy11-ai.github.io/android-studio/dev-tools.html)
Swap 14-day Android closed testing with us: https://youthmy11-ai.github.io/vela-playtest/

Usage:
  python3 wav_pcm_test_tone_generator.py --self-test
  python3 wav_pcm_test_tone_generator.py --hz 440 --ms 1000 --wave sine -o a4_ref.wav
"""

import argparse
import io
import json
import math
import struct
import wave
from pathlib import Path

NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def analyze_pitch(hz: float) -> dict:
    exact_midi = 69.0 + 12.0 * math.log2(hz / 440.0)
    midi = round(exact_midi)
    nearest_hz = 440.0 * (2.0 ** ((midi - 69) / 12.0))
    cents = round((exact_midi - midi) * 100.0, 2)
    name = f"{NOTES[midi % 12]}{(midi // 12) - 1}"
    return {"hz": hz, "note": name, "midi": midi, "nearest_hz": round(nearest_hz, 3), "cents": cents, "wavelength_m": round(343.0 / hz, 4)}


def render_wav_bytes(hz: float, duration_ms: int = 500, wave_kind: str = "sine", sample_rate: int = 44100) -> bytes:
    n = max(128, (sample_rate * duration_ms) // 1000)
    ramp = min(n // 4, (sample_rate * 12) // 1000)
    frames = bytearray(n * 2)
    for i in range(n):
        ph = ((i * hz) / sample_rate) % 1.0
        if wave_kind == "square":
            raw = 0.85 if ph < 0.5 else -0.85
        elif wave_kind == "triangle":
            raw = (4.0 * ph - 1.0) if ph < 0.5 else (3.0 - 4.0 * ph)
        elif wave_kind == "saw":
            raw = 2.0 * ph - 1.0
        else:
            raw = math.sin(2.0 * math.pi * ph)
        env = 1.0
        if ramp > 0 and i < ramp:
            env = 0.5 * (1.0 - math.cos(math.pi * i / ramp))
        elif ramp > 0 and i >= n - ramp:
            env = 0.5 * (1.0 - math.cos(math.pi * (n - 1 - i) / ramp))
        val = max(-32767, min(32767, round(raw * env * 18000.0)))
        struct.pack_into("<h", frames, i * 2, val)

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))
    return buf.getvalue()


def self_test() -> int:
    p = analyze_pitch(440.0)
    assert p["note"] == "A4" and p["midi"] == 69 and p["cents"] == 0.0
    wav = render_wav_bytes(1000.0, 200, "sine")
    assert wav[:4] == b"RIFF" and wav[8:12] == b"WAVE" and len(wav) > 17000
    print(json.dumps({"self_test": "PASS", "riff_wav_bytes": len(wav), "pitch_a4": p}, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Zero-dependency 16-bit RIFF WAV tone generator & pitch analyzer")
    ap.add_argument("--hz", type=float, default=440.0)
    ap.add_argument("--ms", type=int, default=600)
    ap.add_argument("--wave", choices=("sine", "triangle", "square", "saw"), default="sine")
    ap.add_argument("-o", "--output", help="Output .wav file path")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    info = analyze_pitch(args.hz)
    if args.output:
        raw = render_wav_bytes(args.hz, args.ms, args.wave)
        Path(args.output).write_bytes(raw)
        info["written_wav"] = args.output
        info["bytes"] = len(raw)
    print(json.dumps(info, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
