#!/usr/bin/env python3
"""Boot the corrected prototype and save a disposable RAM snapshot."""
import os
import sys

os.environ['VPLAY_DIR'] = '/tmp/a2jh1b-vplay'
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'cfw', 'vdev'))
import boot  # noqa: E402
import stage  # noqa: E402

boot.fnnames = lambda: (lambda pc: hex(pc))
ppf = '/tmp/a2jh1b-fix-out/PlayPlus_FreePlay_01.ppf'
dst = '/tmp/a2jh1b-vplay/proto.boot.snap'
os.makedirs('/tmp/a2jh1b-vplay', exist_ok=True)
stage.stage(ppf, None, dst, seconds=40, quiet=True)
print('boot snap ready', dst)
