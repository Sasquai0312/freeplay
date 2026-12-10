#!/usr/bin/env python3
"""Generate synthetic WAV fixtures + ground-truth JSON for Audio Lab A1.
Development set under fixtures/dev; held-out under fixtures/holdout.
Do not tune algorithms against holdout."""
from __future__ import annotations

import json
import math
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT / "fixtures" / "dev"
HOLD = ROOT / "fixtures" / "holdout"
MAL = ROOT / "fixtures" / "malformed"


def midi_to_hz(m: float, a4: float = 440.0) -> float:
    return a4 * (2.0 ** ((m - 69.0) / 12.0))


def write_wav(path: Path, samples: list[float], rate: int, channels: int = 1) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frames = []
    for i in range(0, len(samples), channels):
        for c in range(channels):
            s = samples[i + c] if i + c < len(samples) else 0.0
            s = max(-1.0, min(1.0, s))
            frames.append(int(s * 32767.0))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(struct.pack("<" + "h" * len(frames), *frames))


def write_gt(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n")


def tone(
    rate: int,
    dur_s: float,
    freq: float,
    amp: float = 0.5,
    wave_kind: str = "sine",
    harmonics: list[tuple[int, float]] | None = None,
) -> list[float]:
    n = int(rate * dur_s)
    out = []
    for i in range(n):
        t = i / rate
        if wave_kind == "sine":
            v = math.sin(2 * math.pi * freq * t)
        elif wave_kind == "saw":
            ph = (freq * t) % 1.0
            v = 2.0 * ph - 1.0
        elif wave_kind == "square":
            v = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        else:
            v = math.sin(2 * math.pi * freq * t)
        if harmonics:
            for h, ha in harmonics:
                v += ha * math.sin(2 * math.pi * freq * h * t)
        out.append(amp * v)
    return out


def silence(rate: int, dur_s: float) -> list[float]:
    return [0.0] * int(rate * dur_s)


def noise(rate: int, dur_s: float, amp: float = 0.3, seed: int = 1) -> list[float]:
    # LCG deterministic noise
    x = seed & 0xFFFFFFFF
    out = []
    for _ in range(int(rate * dur_s)):
        x = (1664525 * x + 1013904223) & 0xFFFFFFFF
        out.append(amp * ((x / 0xFFFFFFFF) * 2.0 - 1.0))
    return out


def click(rate: int, amp: float = 0.9) -> list[float]:
    # short decaying burst
    n = int(rate * 0.01)
    out = []
    for i in range(n):
        out.append(amp * math.exp(-i / (rate * 0.002)) * (1.0 if i % 2 == 0 else -1.0))
    return out


def note_gt(onset_s: float, dur_s: float, midi: int, rate: int, pitched: bool = True) -> dict:
    return {
        "onset_frame": int(round(onset_s * rate)),
        "duration_frames": int(round(dur_s * rate)),
        "midi": midi if pitched else None,
        "pitched": pitched,
    }


def build_dev() -> None:
    rate = 44100
    # Pure sines MIDI 24..48 and A4
    for midi in [24, 28, 33, 36, 40, 45, 48, 60, 69]:
        hz = midi_to_hz(midi)
        samp = tone(rate, 0.6, hz, 0.55, "sine")
        name = f"sine_m{midi}_{rate}"
        write_wav(DEV / f"{name}.wav", samp, rate)
        write_gt(
            DEV / f"{name}.json",
            {
                "set": "dev",
                "category": "clean_tone",
                "rate": rate,
                "channels": 1,
                "mode": "melody",
                "notes": [note_gt(0.0, 0.6, midi, rate)],
            },
        )

    # Saw / square / harmonic bass
    for kind, midi in [("saw", 36), ("square", 40)]:
        hz = midi_to_hz(midi)
        samp = tone(rate, 0.7, hz, 0.4, kind)
        name = f"{kind}_m{midi}"
        write_wav(DEV / f"{name}.wav", samp, rate)
        write_gt(
            DEV / f"{name}.json",
            {
                "set": "dev",
                "category": "bassline",
                "rate": rate,
                "mode": "melody",
                "notes": [note_gt(0.0, 0.7, midi, rate)],
            },
        )

    # Weak fundamental: missing f0 energy, strong 2nd/3rd
    hz = midi_to_hz(36)
    n = int(rate * 0.7)
    samp = []
    for i in range(n):
        t = i / rate
        v = 0.05 * math.sin(2 * math.pi * hz * t)
        v += 0.45 * math.sin(2 * math.pi * hz * 2 * t)
        v += 0.35 * math.sin(2 * math.pi * hz * 3 * t)
        samp.append(v)
    write_wav(DEV / "weak_fund_m36.wav", samp, rate)
    write_gt(
        DEV / "weak_fund_m36.json",
        {
            "set": "dev",
            "category": "challenging",
            "rate": rate,
            "mode": "melody",
            "notes": [note_gt(0.0, 0.7, 36, rate)],
            "allow_octave_error": True,
        },
    )

    # Melody ascending C3-G3
    mel = [(48, 0.0), (50, 0.25), (52, 0.5), (53, 0.75), (55, 1.0)]
    samp = silence(rate, 1.4)
    notes = []
    for midi, on in mel:
        seg = tone(rate, 0.2, midi_to_hz(midi), 0.5)
        o = int(on * rate)
        for i, v in enumerate(seg):
            if o + i < len(samp):
                samp[o + i] = v
        notes.append(note_gt(on, 0.2, midi, rate))
    write_wav(DEV / "melody_asc.wav", samp, rate)
    write_gt(
        DEV / "melody_asc.json",
        {"set": "dev", "category": "melody", "rate": rate, "mode": "melody", "notes": notes},
    )

    # Repeated bass notes
    samp = []
    notes = []
    tcur = 0.0
    for _ in range(4):
        samp += tone(rate, 0.15, midi_to_hz(36), 0.55)
        notes.append(note_gt(tcur, 0.15, 36, rate))
        tcur += 0.15
        samp += silence(rate, 0.15)
        tcur += 0.15
    write_wav(DEV / "repeat_bass_m36.wav", samp, rate)
    write_gt(
        DEV / "repeat_bass_m36.json",
        {"set": "dev", "category": "bassline", "rate": rate, "mode": "melody", "notes": notes},
    )

    # Rhythm clicks @ 120bpm quarters
    bpm = 120
    beat = 60.0 / bpm
    samp = silence(rate, beat * 4 + 0.05)
    notes = []
    for i in range(4):
        on = i * beat
        c = click(rate, 0.95)
        o = int(on * rate)
        for j, v in enumerate(c):
            if o + j < len(samp):
                samp[o + j] = v
        notes.append(note_gt(on, 0.05, 36, rate, pitched=False))
    write_wav(DEV / "rhythm_4_120.wav", samp, rate)
    write_gt(
        DEV / "rhythm_4_120.json",
        {
            "set": "dev",
            "category": "rhythm",
            "rate": rate,
            "mode": "rhythm",
            "tempo_bpm": bpm,
            "notes": notes,
        },
    )

    # Silence / noise
    write_wav(DEV / "silence.wav", silence(rate, 1.0), rate)
    write_gt(
        DEV / "silence.json",
        {"set": "dev", "category": "silence", "rate": rate, "mode": "melody", "notes": []},
    )
    write_wav(DEV / "noise.wav", noise(rate, 0.5, 0.4, 7), rate)
    write_gt(
        DEV / "noise.json",
        {
            "set": "dev",
            "category": "challenging",
            "rate": rate,
            "mode": "melody",
            "notes": [],
            "max_false_notes": 2,
        },
    )

    # Vibrato A4
    n = int(rate * 0.8)
    samp = []
    for i in range(n):
        t = i / rate
        f = 440.0 * (2.0 ** (0.3 * math.sin(2 * math.pi * 5.0 * t) / 12.0))
        samp.append(0.5 * math.sin(2 * math.pi * f * t))
    write_wav(DEV / "vibrato_a4.wav", samp, rate)
    write_gt(
        DEV / "vibrato_a4.json",
        {
            "set": "dev",
            "category": "challenging",
            "rate": rate,
            "mode": "melody",
            "notes": [note_gt(0.0, 0.8, 69, rate)],
            "cent_tolerance": 80,
        },
    )

    # Pitch bend up one semitone
    n = int(rate * 0.6)
    samp = []
    for i in range(n):
        t = i / rate
        f = midi_to_hz(60 + t / 0.6)
        samp.append(0.5 * math.sin(2 * math.pi * f * t))
    write_wav(DEV / "bend_c4_up.wav", samp, rate)
    write_gt(
        DEV / "bend_c4_up.json",
        {
            "set": "dev",
            "category": "challenging",
            "rate": rate,
            "mode": "melody",
            "notes": [note_gt(0.0, 0.6, 60, rate)],
            "soft": True,
        },
    )

    # Stereo phase cancel almost
    L = tone(rate, 0.5, 440.0, 0.5)
    stereo = []
    for v in L:
        stereo.append(v)
        stereo.append(-v * 0.95)
    write_wav(DEV / "stereo_phase_cancel.wav", stereo, rate, channels=2)
    write_gt(
        DEV / "stereo_phase_cancel.json",
        {
            "set": "dev",
            "category": "challenging",
            "rate": rate,
            "channels": 2,
            "mode": "melody",
            "notes": [note_gt(0.0, 0.5, 69, rate)],
            "soft": True,
            "phase_cancel": True,
        },
    )

    # Clipped sine
    samp = [max(-1.0, min(1.0, v * 3.0)) for v in tone(rate, 0.4, 220.0, 0.5)]
    write_wav(DEV / "clipped_a3.wav", samp, rate)
    write_gt(
        DEV / "clipped_a3.json",
        {
            "set": "dev",
            "category": "challenging",
            "rate": rate,
            "mode": "melody",
            "notes": [note_gt(0.0, 0.4, 57, rate)],
        },
    )

    # Overlapping pitches (polyphonic hint)
    n = int(rate * 0.6)
    samp = []
    for i in range(n):
        t = i / rate
        samp.append(
            0.35 * math.sin(2 * math.pi * midi_to_hz(48) * t)
            + 0.35 * math.sin(2 * math.pi * midi_to_hz(55) * t)
        )
    write_wav(DEV / "poly_c3_g3.wav", samp, rate)
    write_gt(
        DEV / "poly_c3_g3.json",
        {
            "set": "dev",
            "category": "challenging",
            "rate": rate,
            "mode": "melody",
            "notes": [note_gt(0.0, 0.6, 48, rate)],
            "polyphonic": True,
            "soft": True,
        },
    )

    # Multiple rates
    for rate2 in (22050, 48000):
        midi = 40
        samp = tone(rate2, 0.5, midi_to_hz(midi), 0.5)
        name = f"sine_m{midi}_{rate2}"
        write_wav(DEV / f"{name}.wav", samp, rate2)
        write_gt(
            DEV / f"{name}.json",
            {
                "set": "dev",
                "category": "clean_tone",
                "rate": rate2,
                "mode": "melody",
                "notes": [note_gt(0.0, 0.5, midi, rate2)],
            },
        )


def build_holdout() -> None:
    rate = 44100
    # Held-out melody descending
    mel = [(60, 0.0), (59, 0.2), (57, 0.4), (55, 0.6), (53, 0.8)]
    samp = silence(rate, 1.1)
    notes = []
    for midi, on in mel:
        seg = tone(rate, 0.18, midi_to_hz(midi), 0.5)
        o = int(on * rate)
        for i, v in enumerate(seg):
            if o + i < len(samp):
                samp[o + i] = v
        notes.append(note_gt(on, 0.18, midi, rate))
    write_wav(HOLD / "melody_desc.wav", samp, rate)
    write_gt(
        HOLD / "melody_desc.json",
        {"set": "holdout", "category": "melody", "rate": rate, "mode": "melody", "notes": notes},
    )

    # Held-out bass MIDI 28
    write_wav(HOLD / "sine_m28.wav", tone(rate, 0.55, midi_to_hz(28), 0.55), rate)
    write_gt(
        HOLD / "sine_m28.json",
        {
            "set": "holdout",
            "category": "bassline",
            "rate": rate,
            "mode": "melody",
            "notes": [note_gt(0.0, 0.55, 28, rate)],
        },
    )

    # Held-out rhythm 8ths
    bpm = 100
    beat = 60.0 / bpm / 2.0
    samp = silence(rate, beat * 8 + 0.05)
    notes = []
    for i in range(8):
        on = i * beat
        c = click(rate, 0.9)
        o = int(on * rate)
        for j, v in enumerate(c):
            if o + j < len(samp):
                samp[o + j] = v
        notes.append(note_gt(on, 0.04, 36, rate, pitched=False))
    write_wav(HOLD / "rhythm_8_100.wav", samp, rate)
    write_gt(
        HOLD / "rhythm_8_100.json",
        {
            "set": "holdout",
            "category": "rhythm",
            "rate": rate,
            "mode": "rhythm",
            "notes": notes,
        },
    )

    write_wav(HOLD / "silence2.wav", silence(rate, 0.8), rate)
    write_gt(
        HOLD / "silence2.json",
        {"set": "holdout", "category": "silence", "rate": rate, "mode": "melody", "notes": []},
    )


def build_malformed() -> None:
    MAL.mkdir(parents=True, exist_ok=True)
    (MAL / "not_riff.bin").write_bytes(b"XXXX" + b"\0" * 40)
    # Truncated RIFF
    (MAL / "trunc.wav").write_bytes(b"RIFF\x00\x00\x00\x00WAVE")
    # Bad format float WAV header-ish
    (MAL / "empty.wav").write_bytes(b"")


def main() -> None:
    build_dev()
    build_holdout()
    build_malformed()
    print(f"wrote fixtures under {DEV}, {HOLD}, {MAL}")


if __name__ == "__main__":
    main()
