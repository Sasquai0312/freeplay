#!/usr/bin/env python3
"""Build fixtures, compile a0_audio_midi, run cases, write results/summary.json."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE / "fixtures"
RES = HERE / "results"
BIN = HERE / "a0_audio_midi"

CASES = [
    ("sine_a4_44100.wav", 440.0, 69),
    ("sine_c4_48000.wav", 261.6256, 60),
    ("bass_e2_44100.wav", 82.4069, 40),
    ("melody_cmaj_44100.wav", None, None),
    ("perc_bursts_44100.wav", None, None),
    ("silence_1s_44100.wav", None, None),
    ("noise_0s5_44100.wav", None, None),
    ("harmonics_a3_44100.wav", 220.0, 57),
    ("repeat_e4_44100.wav", 330.0, 64),
    ("vibrato_a4_44100.wav", 440.0, 69),
    ("short_g4_44100.wav", 392.0, 67),
    ("long_d4_22050.wav", 293.66, 62),
    ("stereo_a4_44100.wav", 440.0, 69),
]


def build() -> None:
    subprocess.check_call(
        ["gcc", "-O2", "-std=c11", "-Wall", "-Wextra", "-o", str(BIN), str(HERE / "a0_audio_midi.c"), "-lm"],
        cwd=HERE,
    )


def parse(out: str) -> dict:
    notes = []
    events = []
    meta = {}
    for line in out.splitlines():
        if line.startswith("file "):
            m = re.search(r"frames (\d+) rate (\d+) ch_in (\d+)", line)
            if m:
                meta.update(frames=int(m.group(1)), rate=int(m.group(2)), ch_in=int(m.group(3)))
        elif line.startswith("onsets "):
            m = re.search(r"onsets (\d+) notes (\d+) events (\d+) runtime_ms ([0-9.]+) work_bytes (\d+)", line)
            if m:
                meta.update(
                    onsets=int(m.group(1)),
                    notes=int(m.group(2)),
                    events=int(m.group(3)),
                    runtime_ms=float(m.group(4)),
                    work_bytes=int(m.group(5)),
                )
        elif line.startswith("note "):
            m = re.search(
                r"note (\d+) midi (\d+) hz ([0-9.]+) conf ([0-9.]+) vel (\d+) frame (\d+)\.\.(\d+)",
                line,
            )
            if m:
                notes.append(
                    {
                        "i": int(m.group(1)),
                        "midi": int(m.group(2)),
                        "hz": float(m.group(3)),
                        "conf": float(m.group(4)),
                        "vel": int(m.group(5)),
                        "frame0": int(m.group(6)),
                        "frame1": int(m.group(7)),
                    }
                )
        elif line.startswith("event "):
            m = re.search(r"event (\d+) tick (\d+) note (\d+) vel (\d+) dur (\d+) step (\d+)", line)
            if m:
                events.append(
                    {
                        "i": int(m.group(1)),
                        "tick": int(m.group(2)),
                        "note": int(m.group(3)),
                        "vel": int(m.group(4)),
                        "dur": int(m.group(5)),
                        "step": int(m.group(6)),
                    }
                )
    return {"meta": meta, "notes": notes, "events": events}


def midi_err(got: int, expect: int) -> int:
    return min((got - expect) % 12, (expect - got) % 12)


def main() -> int:
    RES.mkdir(parents=True, exist_ok=True)
    subprocess.check_call([sys.executable, str(HERE / "make_fixtures.py")])
    build()
    summary = []
    for name, hz, midi in CASES:
        path = FIX / name
        proc = subprocess.run([str(BIN), str(path), "120", "16"], capture_output=True, text=True, check=False)
        parsed = parse(proc.stdout)
        row = {
            "fixture": name,
            "expect_hz": hz,
            "expect_midi": midi,
            "rc": proc.returncode,
            "stderr": proc.stderr.strip(),
            **parsed,
        }
        ok = proc.returncode == 0
        detail = ""
        if name.startswith("silence"):
            ok = ok and parsed["meta"].get("notes", 0) == 0
            detail = "expect zero pitched notes"
        elif name.startswith("perc"):
            ok = ok and parsed["meta"].get("onsets", 0) >= 3
            detail = "expect multiple onsets"
        elif name.startswith("noise"):
            # Noise may produce spurious pitches; require no high-confidence stable note flood.
            ok = ok and parsed["meta"].get("notes", 0) <= 2
            detail = "noise should not yield many pitched notes"
        elif name.startswith("melody"):
            ok = ok and parsed["meta"].get("notes", 0) >= 3
            detail = "expect >=3 pitched notes"
        elif name.startswith("repeat"):
            ok = ok and parsed["meta"].get("notes", 0) >= 2
            if ok and midi is not None and parsed["notes"]:
                ok = all(midi_err(n["midi"], midi) <= 1 for n in parsed["notes"])
            detail = "repeated notes near E4"
        elif midi is not None:
            if not parsed["notes"]:
                ok = False
                detail = "missing note"
            else:
                got = parsed["notes"][0]["midi"]
                herr = abs(parsed["notes"][0]["hz"] - hz) / hz if hz else 1.0
                ok = ok and midi_err(got, midi) <= 1 and herr <= 0.06
                detail = f"got midi {got} hz {parsed['notes'][0]['hz']:.2f} herr {herr:.3f}"
        row["pass"] = bool(ok)
        row["detail"] = detail
        summary.append(row)
        print(("PASS" if ok else "FAIL"), name, detail, flush=True)

    out = {
        "cases": summary,
        "passed": sum(1 for r in summary if r["pass"]),
        "total": len(summary),
        "work_bytes_fixed": summary[0]["meta"].get("work_bytes") if summary else None,
    }
    (RES / "summary.json").write_text(json.dumps(out, indent=2) + "\n")
    (RES / "summary.txt").write_text(
        "\n".join(
            f"{'PASS' if r['pass'] else 'FAIL'} {r['fixture']} {r['detail']} "
            f"runtime_ms={r['meta'].get('runtime_ms')}"
            for r in summary
        )
        + f"\n{out['passed']}/{out['total']} passed\n"
    )
    print(f"{out['passed']}/{out['total']} passed", flush=True)
    return 0 if out["passed"] == out["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
