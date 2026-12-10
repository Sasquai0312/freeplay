#!/usr/bin/env python3
"""Synthetic, license-free WAV fixtures for A0 host DSP experiments."""
from __future__ import annotations

import math
import struct
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE / "fixtures"


def write_mono(path: Path, rate: int, samples: list[float]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        frames = b"".join(struct.pack("<h", max(-32767, min(32767, int(x * 32767)))) for x in samples)
        w.writeframes(frames)


def write_stereo(path: Path, rate: int, left: list[float], right: list[float]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "w") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(rate)
        out = bytearray()
        for a, b in zip(left, right):
            out += struct.pack(
                "<hh",
                max(-32767, min(32767, int(a * 32767))),
                max(-32767, min(32767, int(b * 32767))),
            )
        w.writeframes(out)


def sine(rate: int, hz: float, seconds: float, amp: float = 0.4) -> list[float]:
    n = int(rate * seconds)
    return [amp * math.sin(2 * math.pi * hz * i / rate) for i in range(n)]


def silence(rate: int, seconds: float) -> list[float]:
    return [0.0] * int(rate * seconds)


def noise(rate: int, seconds: float, amp: float = 0.2) -> list[float]:
    # Deterministic LCG noise (no random module dependency on seed quality).
    x = 1234567
    out = []
    for _ in range(int(rate * seconds)):
        x = (1103515245 * x + 12345) & 0x7FFFFFFF
        out.append(amp * ((x / 0x7FFFFFFF) * 2.0 - 1.0))
    return out


def envelope(samples: list[float], attack: int, release: int) -> list[float]:
    n = len(samples)
    out = samples[:]
    for i in range(min(attack, n)):
        out[i] *= i / max(1, attack)
    for i in range(min(release, n)):
        out[n - 1 - i] *= i / max(1, release)
    return out


def main() -> None:
    FIX.mkdir(parents=True, exist_ok=True)
    # Known frequencies (A4=440, C4=261.63, E2 bass ~82.41)
    write_mono(FIX / "sine_a4_44100.wav", 44100, envelope(sine(44100, 440.0, 0.5), 200, 400))
    write_mono(FIX / "sine_c4_48000.wav", 48000, envelope(sine(48000, 261.6256, 0.4), 200, 400))
    write_mono(FIX / "bass_e2_44100.wav", 44100, envelope(sine(44100, 82.4069, 0.6), 300, 600))

    # Melodic phrase: C4 E4 G4 C5
    phrase = []
    for hz in (261.63, 329.63, 392.00, 523.25):
        phrase += envelope(sine(44100, hz, 0.25), 150, 300)
        phrase += silence(44100, 0.05)
    write_mono(FIX / "melody_cmaj_44100.wav", 44100, phrase)

    # Percussive: short noise bursts
    perc = silence(44100, 0.05)
    for _ in range(4):
        perc += envelope(noise(44100, 0.04, 0.7), 10, 200)
        perc += silence(44100, 0.20)
    write_mono(FIX / "perc_bursts_44100.wav", 44100, perc)

    write_mono(FIX / "silence_1s_44100.wav", 44100, silence(44100, 1.0))
    write_mono(FIX / "noise_0s5_44100.wav", 44100, noise(44100, 0.5, 0.25))

    # Overlapping harmonics: fundamental + 3rd + 5th (still monophonic-ish)
    rate = 44100
    n = int(rate * 0.5)
    mix = []
    for i in range(n):
        t = i / rate
        mix.append(
            0.35 * math.sin(2 * math.pi * 220 * t)
            + 0.2 * math.sin(2 * math.pi * 660 * t)
            + 0.1 * math.sin(2 * math.pi * 1100 * t)
        )
    write_mono(FIX / "harmonics_a3_44100.wav", rate, envelope(mix, 200, 400))

    # Repeated identical pitch
    rep = []
    for _ in range(3):
        rep += envelope(sine(44100, 330.0, 0.2), 100, 200)
        rep += silence(44100, 0.15)
    write_mono(FIX / "repeat_e4_44100.wav", 44100, rep)

    # Vibrato around 440
    vib = []
    for i in range(int(44100 * 0.6)):
        t = i / 44100
        hz = 440.0 + 8.0 * math.sin(2 * math.pi * 5.0 * t)
        vib.append(0.35 * math.sin(2 * math.pi * hz * t))
    write_mono(FIX / "vibrato_a4_44100.wav", 44100, envelope(vib, 200, 400))

    # Short / long
    write_mono(FIX / "short_g4_44100.wav", 44100, envelope(sine(44100, 392.0, 0.05), 20, 40))
    write_mono(FIX / "long_d4_22050.wav", 22050, envelope(sine(22050, 293.66, 2.0), 400, 800))

    # Stereo
    L = envelope(sine(44100, 440.0, 0.4), 200, 400)
    R = envelope(sine(44100, 440.0, 0.4), 200, 400)
    write_stereo(FIX / "stereo_a4_44100.wav", 44100, L, R)

    print(f"wrote fixtures under {FIX}")


if __name__ == "__main__":
    main()
