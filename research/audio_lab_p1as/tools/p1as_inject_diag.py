#!/usr/bin/env python3
"""Research-only: inject P1A-S diagnostic capture into a disposable G6D worktree.

- Adds heap symbols to symbols.ld
- Adds genesis_heap_probe.c to target.json sources (preserves audio gc_keep)
- Optionally adds diag symbols to gc_keep for harness binding
- Patches genesis_ui.c: include, Shift+Top capture (no toast), deferred text_f
"""
from __future__ import annotations

import json
import pathlib
import sys


SYMS = """
fw_malloc_free_list    = 0x20039b54; /* newlib-nano __malloc_free_list */
fw_heap_lo             = 0x2003b264; /* _sbrk initial heap end = end of .bss */
fw_heap_hi             = 0x2005ca64; /* _sbrk limit */
fw_sbrk_end            = 0x2003b198; /* _sbrk heap end word */
"""

INCLUDE = '#include "genesis_heap_probe.h"\n'

CAPTURE_BLOCK = '''\
            /* P1A-S: Shift+Top in CFG stores a numeric heap probe into this UI
             * object (no extension .bss, no toast/say, no firmware string format).
             * On-panel presentation is not claimed allocation-free (FLUSH residual). */
            if (v->shift && g->st == ST_CFG) {
                genesis_heap_probe_run(&g->diag);
                g->diag_valid = 1;
                return 1;
            }
'''

STRUCT_APPEND = '''\
    /* P1A-S numeric diagnostic capture (appended; early offsets unchanged). */
    genesis_heap_probe diag; /* 32 B */
    u8 diag_valid;
    u8 diag_pad[3];
'''
def patch_symbols(path: pathlib.Path) -> None:
    t = path.read_text()
    added = []
    for line in SYMS.strip().splitlines():
        name = line.split("=", 1)[0].strip()
        if name and name not in t:
            if not t.endswith("\n"):
                t += "\n"
            t += line + "\n"
            added.append(name)
    if added:
        path.write_text(t)
        print("patched symbols.ld:", ", ".join(added))
    else:
        print("symbols.ld already has required heap symbols")


def patch_target(path: pathlib.Path, keep_diag: bool) -> None:
    t = json.loads(path.read_text())
    probe = "../../src/genesis_heap_probe.c"
    added = False
    for img in t["images"]:
        # Extension sources live under images[].ext.sources on Play+ 1.3.0.
        for key in ("ext",):
            ext = img.get(key) or {}
            files = ext.get("sources")
            if isinstance(files, list) and any(str(f).endswith("genesis_ui.c") for f in files):
                if probe not in files:
                    idx = next(i for i, f in enumerate(files) if str(f).endswith("genesis_ui.c"))
                    files.insert(idx, probe)
                    added = True
        # Also tolerate a flat sources list containing genesis_ui.c
        files = img.get("sources")
        if isinstance(files, list) and any(str(f).endswith("genesis_ui.c") for f in files):
            if probe not in files:
                idx = next(i for i, f in enumerate(files) if str(f).endswith("genesis_ui.c"))
                files.insert(idx, probe)
                added = True
    if added:
        print("added genesis_heap_probe.c to sources")
    else:
        print("genesis_heap_probe.c already listed or genesis_ui.c not found")

    audio_keep = [
        "genesis_audio_begin",
        "genesis_audio_step",
        "genesis_audio_cancel",
        "genesis_audio_get",
        "genesis_audio_source_matches",
    ]
    for img in t["images"]:
        gk = set(img.get("gc_keep", []))
        gk.update(audio_keep)
        # Do not gc_keep probe symbols — allow irint internalize; saves capacity.
        img["gc_keep"] = sorted(gk)
    path.write_text(json.dumps(t, indent=2) + "\n")
    print("target.json sources/gc_keep updated; audio keep preserved; probe not kept")

def patch_ui(path: pathlib.Path) -> None:
    t = path.read_text()
    if "genesis_heap_probe.h" not in t:
        needle = '#include "genesis_evo.h"\n'
        if needle not in t:
            raise SystemExit("cannot find genesis_evo include")
        t = t.replace(needle, needle + INCLUDE, 1)
    else:
        print("include already present")

    if "genesis_heap_probe diag;" not in t:
        # Append fields before closing of struct genesis_ui; update sizeof assert.
        marker = "    u32 dest_fp_hash;\n};\n"
        if marker not in t:
            raise SystemExit("cannot find dest_fp_hash struct tail")
        t = t.replace(marker, "    u32 dest_fp_hash;\n" + STRUCT_APPEND + "};\n", 1)
        # probe 32 B + valid 1 + pad 3 = +36 → 3252
        old_sz = '_Static_assert(sizeof(struct genesis_ui) == 3216, "genesis ui size");'
        new_sz = '_Static_assert(sizeof(struct genesis_ui) == 3252, "genesis ui size");'
        if old_sz not in t:
            raise SystemExit("cannot find sizeof assert 3216")
        t = t.replace(old_sz, new_sz, 1)
        anchor = '_Static_assert(sizeof(struct genesis_ui) == 3252, "genesis ui size");'
        extra = (
            '\n_Static_assert(offsetof(struct genesis_ui, diag) == 3216, "genesis diag offset");'
            '\n_Static_assert(offsetof(struct genesis_ui, diag_valid) == 3248, "genesis diag_valid offset");'
        )
        t = t.replace(anchor, anchor + extra, 1)
        print("appended diag fields; sizeof 3216→3252")
    else:
        print("diag fields already present")

    if "genesis_heap_probe_run(&g->diag)" not in t:
        key = (
            "            if (g->recovery) {\n"
            '                say(ctx, "Recovery required", "");\n'
            "                return 1;\n"
            "            }\n"
            "            g->lab = (u8)((g->lab + 1) % LAB_N);\n"
        )
        if key not in t:
            raise SystemExit("cannot find BTN_TOP lab-cycle site")
        t = t.replace(
            key,
            "            if (g->recovery) {\n"
            '                say(ctx, "Recovery required", "");\n'
            "                return 1;\n"
            "            }\n"
            + CAPTURE_BLOCK
            + "            g->lab = (u8)((g->lab + 1) % LAB_N);\n",
            1,
        )
        print("injected Shift+Top capture")
    else:
        print("capture already present")

    path.write_text(t)
def main() -> int:
    wt = pathlib.Path(sys.argv[1])
    keep_diag = sys.argv[2] != "0" if len(sys.argv) > 2 else True
    patch_symbols(wt / "cfw/targets/playplus-1.3.0/symbols.ld")
    patch_target(wt / "cfw/targets/playplus-1.3.0/target.json", keep_diag=keep_diag)
    patch_ui(wt / "cfw/src/genesis_ui.c")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
