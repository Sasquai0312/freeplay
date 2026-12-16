#!/usr/bin/env python3
"""Regenerate disposable Gamma/Delta/Save project SD for A2J-H5A.

Does not invent project-format fields. SETTINGS bytes are the workspace
settings template with the length-prefixed project name rewritten.
Equivalent disposable fixtures — not a byte-identical a2js0c-vplay SD.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import struct
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / 'cfw' / 'vdev')]
import pyfat  # noqa: E402

OUT = Path(os.environ.get('A2JH5A_FX', '/tmp/a2jh5a-fx'))
FIX = Path(__file__).resolve().parents[1] / 'fixtures'
SD_SRC_CANDIDATES = [
    Path('/tmp/a2jh5-work/sd.img'),
    Path('/tmp/a2jh5-frozen/sd.img'),
]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def rename_settings(data: bytes, new_name: str) -> bytes:
    """Rewrite length-prefixed name in protobuf-ish SETTINGS (field 0x12)."""
    if data[0] != 0x12:
        raise ValueError('unexpected SETTINGS header')
    old_len = data[1]
    old = data[2:2 + old_len]
    nb = new_name.encode('ascii')
    if len(nb) > 32:
        raise ValueError('name too long')
    # Keep total size stable by padding/truncating trailing unused region when possible.
    body = data[2 + old_len:]
    out = bytes([0x12, len(nb)]) + nb + body
    if len(out) < len(data):
        out = out + b'\x00' * (len(data) - len(out))
    elif len(out) > len(data):
        # Prefer exact rewrite without inventing fields; allow +delta size.
        pass
    print(f'rename {old!r}->{new_name!r} {len(data)}->{len(out)}', flush=True)
    return out


def mini_wav(path: Path, frames: int = 800) -> None:
    with wave.open(str(path), 'w') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(44100)
        w.writeframes(b'\x00\x10' * frames)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    FIX.mkdir(parents=True, exist_ok=True)
    src = next((p for p in SD_SRC_CANDIDATES if p.exists()), None)
    if src is None:
        raise SystemExit('no base sd.img; stage one under /tmp/a2jh5-work first')
    dst = OUT / 'sd_projects.img'
    shutil.copy(src, dst)

    # Prefer committed fixture SETTINGS if present; else workspace card.
    ws = FIX / 'SETTINGS_Project'
    if not ws.exists():
        fs0 = pyfat.Fat32(str(dst))
        raw = fs0.read_file('/workspace/settings')
        fs0.close()
        if not raw:
            raise SystemExit('missing /workspace/settings on base SD')
        ws.write_bytes(raw)
    base = ws.read_bytes()
    g = rename_settings(base, 'Gamma01')
    d = rename_settings(base, 'Delta01')
    (OUT / 'SETTINGS_Gamma01').write_bytes(g)
    (OUT / 'SETTINGS_Delta01').write_bytes(d)
    (FIX / 'SETTINGS_Gamma01').write_bytes(g)
    (FIX / 'SETTINGS_Delta01').write_bytes(d)
    (FIX / 'SETTINGS_Project').write_bytes(base)

    mini_wav(OUT / 'gamma.wav')
    mini_wav(OUT / 'delta.wav')
    shutil.copy(OUT / 'gamma.wav', FIX / 'gamma.wav')
    shutil.copy(OUT / 'delta.wav', FIX / 'delta.wav')

    meta = None
    fs = pyfat.Fat32(str(dst))
    try:
        meta = fs.read_file('/workspace/samples/samplesMetadata')
    except Exception:
        meta = None
    if meta:
        (OUT / 'samplesMetadata').write_bytes(meta)
        (FIX / 'samplesMetadata').write_bytes(meta)

    def ensure_dir(path: str) -> None:
        # pyfat write_file creates parents in some builds; use mtools-style via write marker
        try:
            fs.write_file(path + '/.keep', b'')
        except Exception:
            pass

    for name, settings, wav in [
        ('Gamma', g, OUT / 'gamma.wav'),
        ('Delta', d, OUT / 'delta.wav'),
        ('Nope', base, OUT / 'gamma.wav'),
        ('Project', base, OUT / 'gamma.wav'),
    ]:
        # Write SETTINGS
        for p in (f'/Projects/{name}/SETTINGS',):
            try:
                fs.write_file(p, settings)
            except OSError as e:
                if 'exists' in str(e):
                    # overwrite via raw chain replace using mtools outside
                    pass
                else:
                    raise
        try:
            fs.write_file(f'/Projects/{name}/SAMPLES/tone.wav', (OUT / 'gamma.wav').read_bytes())
        except OSError:
            pass
        if meta:
            try:
                fs.write_file(f'/Projects/{name}/SAMPLES/samplesMetadata', meta)
            except OSError:
                pass

    # Save-path plant: /Project/settings (existing disposable dirty Save target)
    try:
        fs.write_file('/Project/settings', base)
    except OSError:
        pass
    try:
        fs.write_file('/Projects/Project/settings', base)
    except OSError:
        pass
    try:
        fs.write_file('/Samples/aa_short.wav', (OUT / 'gamma.wav').read_bytes())
    except OSError:
        pass
    fs.close()

    # Force overwrite SETTINGS with mcopy when available
    os.environ.setdefault('MTOOLS_SKIP_CHECK', '1')
    for name, blob in [('Gamma', g), ('Delta', d), ('Nope', base), ('Project', base)]:
        tmp = OUT / f'_set_{name}'
        tmp.write_bytes(blob)
        os.system(
            f'mcopy -o -i {dst} {tmp} ::/Projects/{name}/SETTINGS >/dev/null 2>&1'
        )
        os.system(
            f'mcopy -o -i {dst} {OUT / "gamma.wav"} ::/Projects/{name}/SAMPLES/tone.wav >/dev/null 2>&1'
        )
        if (OUT / 'samplesMetadata').exists():
            os.system(
                f'mcopy -o -i {dst} {OUT / "samplesMetadata"} '
                f'::/Projects/{name}/SAMPLES/samplesMetadata >/dev/null 2>&1'
            )
    os.system(f'mcopy -o -i {dst} {FIX / "SETTINGS_Project"} ::/Project/settings >/dev/null 2>&1')
    os.system(
        f'mcopy -o -i {dst} {FIX / "SETTINGS_Project"} ::/Projects/Project/settings >/dev/null 2>&1'
    )
    os.system(f'mcopy -o -i {dst} {OUT / "gamma.wav"} ::/Samples/aa_short.wav >/dev/null 2>&1')

    man = {
        'sd_sha256': sha256(dst),
        'settings_gamma_sha256': hashlib.sha256(g).hexdigest(),
        'settings_delta_sha256': hashlib.sha256(d).hexdigest(),
        'settings_project_sha256': hashlib.sha256(base).hexdigest(),
        'provenance': 'workspace SETTINGS rename; disposable equivalent of a2js0c projects',
        'not_byte_identical_to': 'historical a2js0c-vplay SD',
    }
    (OUT / 'project_fixture_manifest.json').write_text(
        __import__('json').dumps(man, indent=2) + '\n'
    )
    print(man, flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
