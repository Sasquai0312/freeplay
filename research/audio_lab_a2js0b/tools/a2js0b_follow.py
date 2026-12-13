#!/usr/bin/env python3
"""Follow-up: channel pointers, playback writes, boot alloc sizes, Open Project past the save prompt."""
import hashlib
import json
import os
import struct
import sys
import time

from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_R1

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests')]

ARENA, CURSOR, REMAIN = 0x20004D10, 0x20004D14, 0x20004D18
ALLOC, RESET = 0x600AB610, 0x600AB63C
BASE, END = 0x80000000, 0x82000000
ENTRY, SLOTS = 0x38, 8

OUT = '/tmp/a2js0b-run'
SNAP = '/tmp/a2js0b-vplay/stock.boot.snap'
PPF = '/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf'


def meta(vp):
    cur, rem = vp.r32(CURSOR), vp.r32(REMAIN)
    return dict(cursor=hex(cur), remaining=hex(rem), consistent=cur + rem == END)


def pool(vp):
    app = vp.profile['app']
    proj = vp.r32(app + 0x4430)
    ents = vp.r32(vp.r32(proj + 0x418) + 4)
    rows = []
    for i in range(SLOTS):
        e = ents + i * ENTRY
        words = [vp.r32(e + 4 * k) for k in range(8)]
        begin, end, frames = words[0], words[1], words[3]
        name = bytes(vp.mu.mem_read(e + 0x14, 24)).split(b'\0')[0].decode('latin1', 'replace')
        chans = []
        n = (end - begin) // 4
        if 0 < n <= 8 and 0x20000000 <= begin < 0x82000000:
            chans = [hex(vp.r32(begin + 4 * k)) for k in range(n)]
        if frames or name or any(words[:3]):
            rows.append(dict(slot=i, entry=hex(e), words=[hex(w) for w in words], name=name,
                             frames=hex(frames), chans=chans))
    return dict(entries=hex(ents), rows=rows)


def main():
    os.environ.setdefault('VPLAY_DIR', '/tmp/a2js0b-vplay')
    import flows
    import hle
    from vdev_slice import Device
    t0 = time.time()
    d = Device(PPF, SNAP)
    s, vp = d.s, d.vp
    vp.eve.max_log = 500_000
    writes = []

    def on_write(mu, access, addr, size, value, _):
        if len(writes) < 30:
            writes.append(dict(pc=hex(vp.pc()), addr=hex(addr), size=size,
                               ctx='audio' if getattr(vp, '_in_audio', False) else ('ipsr-%d' % vp.ipsr if vp.ipsr else 'thread'),
                               ms=vp.ms))
        writes.append(None) if False else None
        on_write.n = getattr(on_write, 'n', 0) + 1
    on_write.n = 0

    s.run_ms(100)
    before = pool(vp)
    flows.load_samples(s, [0], settle_ms=2000)
    flows.close_menu(s)
    after = pool(vp)
    span = None
    for row in after['rows']:
        for c in row['chans']:
            p = int(c, 16)
            if BASE <= p < END:
                frames = int(row['frames'], 16)
                span = (p, frames * 2)
                break
    checksums = {}
    if span:
        vp.mu.hook_add(UC_HOOK_MEM_WRITE, on_write, begin=span[0], end=span[0] + span[1] - 1)
        blob = bytes(vp.mu.mem_read(span[0], span[1]))
        checksums['after_import'] = hashlib.sha256(blob).hexdigest()
        # compare with the wav payload
        wav = open(os.path.join(OUT, 'probe.wav'), 'rb').read()
        checksums['file_payload'] = hashlib.sha256(wav[44:44 + span[1]]).hexdigest()
        checksums['match_file'] = checksums['after_import'] == checksums['file_payload']
    hle.enable_audio(vp)
    orig = vp.periodic[-1]

    def wrapped(v):
        v._in_audio = True
        try:
            orig(v)
        finally:
            v._in_audio = False
    vp.periodic[-1] = wrapped
    n0 = 0
    s.pad(0, 0, hold_ms=40, after_ms=60)
    s.tap(8, hold_ms=40, after_ms=150)
    s.run_ms(800)
    during = on_write.n
    if span:
        checksums['during_play'] = hashlib.sha256(bytes(vp.mu.mem_read(span[0], span[1]))).hexdigest()
    s.run_ms(1500)
    s.tap(8, hold_ms=40, after_ms=300)
    if span:
        checksums['after_stop'] = hashlib.sha256(bytes(vp.mu.mem_read(span[0], span[1]))).hexdigest()
    voices = []
    if span:
        needle = struct.pack('<I', span[0])
        blob = bytes(vp.mu.mem_read(0x20000000, 0x80000))
        start = 0
        while len(voices) < 12:
            i = blob.find(needle, start)
            if i < 0:
                break
            voices.append(dict(addr=hex(0x20000000 + i), active_byte=blob[i - 4] if i >= 4 else None))
            start = i + 4

    # Open Project: File is menu 0, Open Project is the second file item in the draw list.
    vp.eve.cmd_log.clear()
    flows.close_menu(s)
    s.tap(flows.BTN_MENU, after_ms=400)
    flows.enter_item(s, 0, after_ms=400)          # File
    flows.enter_item(s, 1, after_ms=800)          # Open Project (after New Project)
    dialog = d.texts()[-16:]
    # Prefer "No" so the current project is not written, then enter Beta.
    s.turn(-8, after_ms=80)
    for _ in range(4):
        if 'No' in d.texts()[-6:]:
            break
        s.turn(1, after_ms=80)
    s.tap(flows.BTN_ENTER, after_ms=500)
    mid = d.texts()[-16:]
    s.turn(-8, after_ms=60)
    s.turn(1, after_ms=80)                         # /.. then Beta, if the browser is showing
    s.tap(flows.BTN_ENTER, after_ms=5000)
    opened = dict(dialog=dialog, after_no=mid, after_enter=d.texts()[-16:],
                  meta=meta(vp), pool=pool(vp), stopped=vp.stopped)

    out = dict(meta_boot=meta(vp) if False else None, pool_before=before, pool_after_import=after,
               span=None if not span else dict(ptr=hex(span[0]), nbytes=span[1]),
               write_samples=writes[:30], write_count=on_write.n, during_play_writes=during,
               checksums=checksums, voices=voices, audio_blocks=getattr(vp, 'audio_blocks', 0),
               open_project=opened, elapsed=round(time.time() - t0, 1))
    # meta now is post-open; also record arena at this moment
    out['meta_end'] = meta(vp)
    with open(os.path.join(OUT, 'follow.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1)[:4000])
    print('elapsed', out['elapsed'], 'writes', on_write.n, 'span', out['span'])


if __name__ == '__main__':
    main()
