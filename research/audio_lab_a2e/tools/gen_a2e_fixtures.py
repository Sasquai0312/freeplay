#!/usr/bin/env python3
"""Deterministic A2E Route A fixtures (16-bit PCM WAV, 44.1 kHz) plus raw interleaved copies.

usage: gen_a2e_fixtures.py OUTDIR   -> OUTDIR/*.wav, OUTDIR/*.raw, OUTDIR/manifest.txt
Rhythm fixtures reuse the committed A2C raw fixtures, so analysis is comparable to A1/A2C/A2D."""
import hashlib
import os
import sys
import wave

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
A2C = os.path.join(ROOT, 'research', 'audio_lab_a2c', 'fixtures')
SR = 44100


def ramp(n, mul, add):
    i = np.arange(n, dtype=np.int64)
    return (((i * mul + add) % 65536) - 32768).astype('<i2')


def fixtures():
    out = {}
    imp = np.zeros(30000, '<i2')                                     # < 32768 frames, impulses
    imp[1500::3000] = 30000
    out['a2e_imp_mono'] = (1, imp)
    out['a2e_ramp_mono'] = (1, ramp(40000, 7, 0))                    # > 32768 frames
    st = np.stack([ramp(20000, 3, 11), ramp(20000, -5, 12345)], 1)   # stereo, independent channels
    out['a2e_ramp_st'] = (2, st)
    clean = np.fromfile(os.path.join(A2C, 'rhythm_clean.raw'), '<i2')
    hard = np.fromfile(os.path.join(A2C, 'rhythm_hard.raw'), '<i2')
    out['a2e_rhy_clean'] = (1, clean)
    out['a2e_rhy_hard'] = (1, hard)
    out['a2e_rhy_st'] = (2, np.stack([clean, (np.roll(clean, 441) // 2).astype('<i2')], 1))
    return out


def main():
    d = sys.argv[1]
    os.makedirs(d, exist_ok=True)
    lines = ['# name channels frames wav_sha256 raw_sha256']
    for name, (ch, data) in sorted(fixtures().items()):
        data = np.ascontiguousarray(data, '<i2')
        frames = data.shape[0]
        wp = os.path.join(d, name + '.wav')
        with wave.open(wp, 'wb') as w:
            w.setnchannels(ch)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(data.tobytes())
        rp = os.path.join(d, name + '.raw')
        data.tofile(rp)
        hw = hashlib.sha256(open(wp, 'rb').read()).hexdigest()
        hr = hashlib.sha256(open(rp, 'rb').read()).hexdigest()
        lines.append(f'{name} {ch} {frames} {hw} {hr}')
    open(os.path.join(d, 'manifest.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
