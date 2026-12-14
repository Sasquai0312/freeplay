#!/usr/bin/env python3
"""Apply one C3-R2 measurement candidate onto an already patched A2J-A worktree.

r0 leaves the worktree untouched. Every other mode replaces cfw/src/genesis_audio.c
and writes cfw/src/c3r2_mode.h. Identity-subtraction modes delete the two
live-bound source_matches call sites and leave destination, recovery, and
configuration checks in place. Reader modes add cfw/src/reader_model.c.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

UI_CALLS = [
    (
        "    if (g->lab == LAB_AUDIO && !genesis_audio_source_matches(g->audio, ctx))\n"
        "        return GEN_MIDI_ERR_BUSY; /* analysis source no longer matches the preview binding */\n",
        "    /* C3-R2 measurement: pool-pointer identity check removed. Destination hash stays. */\n",
    ),
    (
        "    if (!genesis_audio_source_matches(a, ctx))\n"
        "        return 0;\n",
        "    /* C3-R2 measurement: pointer identity removed. Slot, length, sensitivity, tempo stay. */\n",
    ),
]

HEADERS = {
    "r2": ["#define C3R2_R2 1\n"],
    "r3": ["#define C3R2_R3 1\n"],
    "r4": ["#define C3R2_R2 1\n", "#define C3R2_R3 1\n"],
    "r5": ["#define C3R2_R2 1\n", "#define C3R2_R3 1\n", "#define C3R2_READER 1\n", "#define C3R2_FMT 1\n"],
    "r6": ["#define C3R2_R2 1\n", "#define C3R2_R3 1\n", "#define C3R2_READER 1\n", "#define C3R2_FMT 1\n"],
    "r7": ["#define C3R2_R2 1\n", "#define C3R2_R3 1\n", "#define C3R2_READER 1\n", "#define C3R2_FMT 3\n"],
    "r7b": ["#define C3R2_R2 1\n", "#define C3R2_R3 1\n", "#define C3R2_READER 1\n", "#define C3R2_FMT 2\n"],
}


def main() -> int:
    if len(sys.argv) != 4:
        print("usage: apply_candidate.py MODE WORKTREE REPO", file=sys.stderr)
        return 2
    mode, wt, repo = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    if mode == "r0":
        print("candidate r0 baseline, no source delta")
        return 0
    if mode not in HEADERS:
        print(f"unknown candidate {mode}", file=sys.stderr)
        return 2
    src = repo / "research" / "audio_lab_c3r2" / "src"
    cfw = wt / "cfw" / "src"
    (cfw / "c3r2_mode.h").write_text("".join(HEADERS[mode]))
    shutil.copyfile(src / "genesis_audio.c", cfw / "genesis_audio.c")
    if "C3R2_R3" in "".join(HEADERS[mode]):
        ui = cfw / "genesis_ui.c"
        text = ui.read_text()
        for old, new in UI_CALLS:
            if old not in text:
                print("ui pattern missing", file=sys.stderr)
                return 3
            text = text.replace(old, new, 1)
        ui.write_text(text)
        print("removed two source_matches call sites")
    if "C3R2_READER" in "".join(HEADERS[mode]):
        hdr = cfw / "genesis_audio.h"
        htext = hdr.read_text()
        old = "    s16 buf[GA_CHUNK * 2];\n};\n"
        new = "    s16 buf[GA_CHUNK * 2];\n    u8 fil[0x70];\n};\n"
        if old not in htext:
            print("session struct tail missing", file=sys.stderr)
            return 3
        hdr.write_text(htext.replace(old, new, 1))
        print("session wrapper field added")
    if "C3R2_READER" in "".join(HEADERS[mode]):
        shutil.copyfile(src / "reader_model.c", cfw / "reader_model.c")
        tj = wt / "cfw" / "targets" / "playplus-1.3.0" / "target.json"
        lines = tj.read_text().splitlines(keepends=True)
        out = []
        found = 0
        for line in lines:
            out.append(line)
            if "genesis_audio.c" in line and "reader_model" not in line:
                found += 1
                pad = line[: len(line) - len(line.lstrip())]
                out.append(f'{pad}"../../src/reader_model.c",\n')
        if found != 1:
            print(f"genesis_audio.c source entries: {found}", file=sys.stderr)
            return 3
        tj.write_text("".join(out))
        print("reader_model.c added to the extension sources")
    print(f"candidate {mode} applied")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
