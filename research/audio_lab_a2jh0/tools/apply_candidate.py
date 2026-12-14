#!/usr/bin/env python3
"""Install one A2J-H0 measurement body into an already patched A2J-A worktree.

h0 is not handled here. h1, h2, and h3 replace the session sources, drop the
rhythm-engine translation unit, and leave the seven labs and the destination
checks in place.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

HEADERS = {
    "h1": ["#define A2JH0_H1 1\n"],
    "h2": ["#define A2JH0_H1 1\n", "#define A2JH0_RHYTHM 1\n"],
    "h3": ["#define A2JH0_H1 1\n", "#define A2JH0_EVENTS 1\n"],
}

ENGINE = '          "../../../genesis/engine/al_rhythm.c",\n'
AUDIO = '          "../../src/genesis_audio.c",\n'


def main() -> int:
    if len(sys.argv) != 4:
        print("usage: apply_candidate.py MODE WORKTREE REPO", file=sys.stderr)
        return 2
    mode, wt, repo = sys.argv[1:]
    if mode not in HEADERS:
        print("unknown mode", mode, file=sys.stderr)
        return 2
    root = Path(wt)
    src = Path(repo) / "research" / "audio_lab_a2jh0" / "src"
    target = root / "cfw/targets/playplus-1.3.0/target.json"
    text = target.read_text()
    if ENGINE not in text:
        print("rhythm engine source line missing", file=sys.stderr)
        return 2
    text = text.replace(ENGINE, "", 1)
    if mode in ("h2", "h3"):
        if AUDIO not in text:
            print("genesis_audio source line missing", file=sys.stderr)
            return 2
        text = text.replace(AUDIO, AUDIO + '          "../../src/snapshot_load.c",\n', 1)
        shutil.copy(src / "snapshot_load.c", root / "cfw/src/snapshot_load.c")
    target.write_text(text)
    (root / "cfw/src/a2jh0_mode.h").write_text("".join(HEADERS[mode]))
    shutil.copy(src / "genesis_audio.c", root / "cfw/src/genesis_audio.c")
    shutil.copy(src / "genesis_audio.h", root / "cfw/src/genesis_audio.h")
    print("candidate", mode, "applied; rhythm engine omitted")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
