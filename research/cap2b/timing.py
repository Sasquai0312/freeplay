#!/usr/bin/env python3
"""Timing contract measurements for CAP2B.

Block-level observation is reported separately from sample offsets.
Fractional BPM is compared as float32 accumulation against the rational clock.
"""
import json
import struct
from pathlib import Path

RATE = 44100
BLOCK = 128
BEAT = RATE * 60 * 1000  # millibpm rational


def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def rational_bar_frames(bpm_milli, bars=1):
    beats = bars * 4
    phase = 0
    frames = 0
    done = 0
    while done < beats:
        frames += 1
        phase += bpm_milli
        if phase >= BEAT:
            phase -= BEAT
            done += 1
    return frames, phase


def float_bar_frames(bpm, bars=1):
    """Count frames until float32 beat phase crosses each beat, matching a naive clock."""
    bpm = f32(bpm)
    frames_per_beat = f32(f32(RATE) * f32(60.0) / bpm)
    phase = f32(0.0)
    frames = 0
    beats = 0
    target = bars * 4
    # Accumulate one frame at a time in float32 beats.
    step = f32(1.0)  # frames
    while beats < target:
        frames += 1
        phase = f32(phase + step)
        if phase >= frames_per_beat:
            phase = f32(phase - frames_per_beat)
            beats += 1
    return frames, phase, frames_per_beat


def main():
    block_s = BLOCK / RATE
    cases = []
    for bpm in (120.0, 137.0, 90.5, 128.25):
        milli = int(round(bpm * 1000))
        rf, rphase = rational_bar_frames(milli, bars=64)
        ff, fphase, fpb = float_bar_frames(bpm, bars=64)
        cases.append({
            "bpm": bpm,
            "bars": 64,
            "rational_frames": rf,
            "rational_phase_remainder": rphase,
            "float32_frames": ff,
            "float32_phase_remainder": fphase,
            "float32_frames_per_beat": fpb,
            "frame_delta": ff - rf,
        })
    out = {
        "sample_rate": RATE,
        "audio_block_frames": BLOCK,
        "audio_block_seconds": block_s,
        "audio_block_ms": block_s * 1000.0,
        "max_block_alignment_error_frames": BLOCK - 1,
        "max_block_alignment_error_ms": (BLOCK - 1) / RATE * 1000.0,
        "sample_accurate_bar_offset": False,
        "observable_native_markers": [
            "audio callback renders 128 frames",
            "BUF_PLAYHEAD is a step index, not a frame offset",
            "PROJ_TEMPO is a float BPM",
        ],
        "fractional_bpm": cases,
        "note": "A boundary observed only at audio-block granularity can be up to 127 frames away from the true sample. That is block-level synchronization, not sample-accurate synchronization.",
    }
    text = json.dumps(out, indent=2)
    print(text)
    Path(__file__).resolve().parent.joinpath("out", "timing.json").write_text(text + "\n")
    # Rational clock must not accumulate a residual beyond one beat threshold.
    bad = [c for c in cases if c["rational_phase_remainder"] >= BEAT]
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
