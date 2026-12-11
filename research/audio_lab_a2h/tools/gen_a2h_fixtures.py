#!/usr/bin/env python3
"""Deterministic A2H native Apply fixtures (16-bit mono PCM WAV, 44.1 kHz) plus raw copies.

usage: gen_a2h_fixtures.py OUTDIR   -> OUTDIR/*.wav, OUTDIR/*.raw, OUTDIR/manifest.txt

Each fixture is silence with short decaying noise bursts placed on the 16th-note grid of the default
project tempo (120 BPM: one step = 5512.5 frames). The intended steps are listed in the manifest
comment block for reference only: the expected Genesis events in every test come from the S1 engine
reference run on the same PCM, never from these intentions."""
import hashlib
import os
import sys
import wave

import numpy as np

SR = 44100
STEP = SR * 15.0 / 120.0
BURST = 900


def burst(seed, amp):
    rng = np.random.default_rng(seed)
    env = np.exp(-np.arange(BURST) / 160.0)
    return rng.uniform(-1, 1, BURST) * env * amp


def place(frames, hits):
    """hits: (position in steps, amplitude)."""
    x = np.zeros(frames)
    for k, (pos, amp) in enumerate(hits):
        at = int(round(pos * STEP))
        b = burst(1000 + k, amp)
        n = min(BURST, frames - at)
        x[at:at + n] += b[:n]
    return np.clip(np.round(x), -32768, 32767).astype('<i2')


def fixtures():
    """Burst positions sit 0.2 step after the grid line and use two amplitudes: placements found by a
    greedy search against the S1 reference so that every intended step is detected (the onset
    detector itself is unchanged)."""
    out = {}
    edges = [0, 1, 7, 15, 16, 17, 31, 32, 33, 47, 48, 62, 63]
    out['a2h_edges'] = (place(int(64 * STEP), [(s + 0.2, 30000 if s in (16, 32) else 25000) for s in edges]), edges)
    loud = {4, 6, 16, 18, 24, 26, 28, 30, 36, 38, 40, 42, 52, 54, 58, 60}
    out['a2h_dense'] = (place(int(64 * STEP), [(s + 0.2, 30000 if s in loud else 25000) for s in range(64)]),
                        list(range(64)))
    multi = [(2.2, 20000), (2.35, 26000), (6.2, 15000), (6.45, 30000), (9.75, 8000), (10.2, 22000), (13.2, 25000)]
    out['a2h_multi'] = (place(int(16 * STEP), multi), [2, 6, 10, 13])
    long_ = [0, 40, 63, 64, 70]
    out['a2h_long'] = (place(int(72 * STEP), [(s + 0.2, 25000) for s in long_]), [0, 40, 63])
    return out


def main():
    d = sys.argv[1]
    os.makedirs(d, exist_ok=True)
    lines = ['# name channels frames wav_sha256 raw_sha256']
    notes = ['# intended steps at 120 BPM (informative only; tests use the S1 reference):']
    for name, (data, steps) in sorted(fixtures().items()):
        wp = os.path.join(d, name + '.wav')
        with wave.open(wp, 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(data.tobytes())
        rp = os.path.join(d, name + '.raw')
        data.tofile(rp)
        hw = hashlib.sha256(open(wp, 'rb').read()).hexdigest()
        hr = hashlib.sha256(open(rp, 'rb').read()).hexdigest()
        lines.append(f'{name} 1 {data.shape[0]} {hw} {hr}')
        notes.append(f'#   {name}: {steps}')
    open(os.path.join(d, 'manifest.txt'), 'w').write('\n'.join(lines) + '\n')
    open(os.path.join(d, 'intended_steps.txt'), 'w').write('\n'.join(notes) + '\n')
    print('\n'.join(lines + notes))


if __name__ == '__main__':
    main()
