#!/usr/bin/env python3
"""Inject P1AS-R diagnostic capture+presentation into a G6D worktree (no Audio Lab).

Capture stores numeric probe fields only (allocation-free). Presentation formats a
stack line with existing put_u during cfw_genesis_render and draws via text_f.
"""
from __future__ import annotations

import json
import pathlib
import sys

SYMS = [
    "fw_malloc_free_list    = 0x20039b54; /* newlib-nano __malloc_free_list */",
    "fw_heap_lo             = 0x2003b264; /* _sbrk initial heap end */",
    "fw_heap_hi             = 0x2005ca64; /* _sbrk limit */",
    "fw_sbrk_end            = 0x2003b198; /* _sbrk heap end word */",
]

INCLUDE = '#include "genesis_heap_probe.h"\n'

STRUCT_APPEND = """\
    /* P1AS-R diagnostic capture (independent image; no Audio Lab fields). */
    genesis_heap_probe diag; /* 32 B @ 3208 */
    u8 diag_valid;
    u8 diag_pad[3];
"""

CAPTURE = """\
            /* P1AS-R: Shift+Top captures numeric probe into UI-owned fields.
             * No toast/say. Presentation formats later in render (put_u+text_f).
             * dirty marks panel redraw; FLUSH/type-7 residual is a separate gate. */
            if (v->shift && g->st == ST_CFG) {
                genesis_heap_probe_run(&g->diag);
                g->diag_valid = 1;
                g->dirty = 1;
                return 1;
            }
"""

# The display widget is destroyed on leave. The genesis_ui object is not.
# Clear the visit's diagnostic arm at the same tick boundary that drops lit.
LEAVE_CLEAR_OLD = """\
        g->lit = 0;
        g->scr = 0;
        return;
"""

LEAVE_CLEAR_NEW = """\
        g->lit = 0;
        g->scr = 0;
        /* P1BR: object outlives the widget. Drop this visit's diagnostic arm
         * here so the next enter does not paint the previous line. */
        g->diag_valid = 0;
        {
            u32 di;
            for (di = 0; di < sizeof g->diag; di++)
                ((volatile u8 *)&g->diag)[di] = 0;
        }
        return;
"""

RENDER = """\
        /* Deferred numeric diagnostic line (presentation gate separate). */
        if (g->diag_valid) {
            char line[24], tmp[8], *p = line, *e = line + 23;
            u32 i;
            if (g->diag.magic != GHP_MAGIC || g->diag.status != GHP_OK) {
                text_f(&d, TILE_TEXT_X, 194, FONT_SMALL, C_ACC, 0, "heap bad");
            } else {
                *p++ = 'n';
                put_u(tmp, g->diag.count);
                for (i = 0; tmp[i] && p < e; i++) *p++ = tmp[i];
                if (p < e) *p++ = ' ';
                *p++ = 'f';
                put_u(tmp, g->diag.total);
                for (i = 0; tmp[i] && p < e; i++) *p++ = tmp[i];
                if (p < e) *p++ = ' ';
                *p++ = 'L';
                put_u(tmp, g->diag.largest);
                for (i = 0; tmp[i] && p < e; i++) *p++ = tmp[i];
                if (p < e) *p++ = (char)(g->diag.fits_need ? 'Y' : 'N');
                *p = 0;
                text_f(&d, TILE_TEXT_X, 194, FONT_SMALL, C_ACC, 0, line);
            }
        }

"""


def patch_symbols(path: pathlib.Path) -> None:
    t = path.read_text()
    added = []
    for line in SYMS:
        name = line.split("=", 1)[0].strip()
        if name not in t:
            if not t.endswith("\n"):
                t += "\n"
            t += line + "\n"
            added.append(name)
    path.write_text(t)
    print("symbols:", ", ".join(added) if added else "already present")


def patch_target(path: pathlib.Path) -> None:
    t = json.loads(path.read_text())
    probe = "../../src/genesis_heap_probe.c"
    for img in t["images"]:
        files = (img.get("ext") or {}).get("sources")
        if isinstance(files, list) and any(str(f).endswith("genesis_ui.c") for f in files):
            if probe not in files:
                idx = next(i for i, f in enumerate(files) if str(f).endswith("genesis_ui.c"))
                files.insert(idx, probe)
                print("added probe source")
    path.write_text(json.dumps(t, indent=2) + "\n")


def patch_ui(path: pathlib.Path) -> None:
    t = path.read_text()
    if "genesis_heap_probe.h" not in t:
        needle = '#include "genesis_evo.h"\n'
        if needle not in t:
            raise SystemExit("missing genesis_evo include")
        t = t.replace(needle, needle + INCLUDE, 1)

    if "genesis_heap_probe diag;" not in t:
        marker = "    u8 csource, seed_dir;\n};\n"
        if marker not in t:
            raise SystemExit("unexpected genesis_ui tail (Audio Lab fields present?)")
        t = t.replace(marker, "    u8 csource, seed_dir;\n" + STRUCT_APPEND + "};\n", 1)
        old = '_Static_assert(sizeof(struct genesis_ui) == 3208, "genesis ui size");'
        new = '_Static_assert(sizeof(struct genesis_ui) == 3244, "genesis ui size");'
        if old not in t:
            raise SystemExit("sizeof 3208 assert missing")
        t = t.replace(old, new, 1)
        t = t.replace(
            new,
            new
            + '\n_Static_assert(offsetof(struct genesis_ui, diag) == 3208, "diag offset");'
            + '\n_Static_assert(offsetof(struct genesis_ui, diag_valid) == 3240, "diag_valid offset");',
            1,
        )
        print("appended diag fields 3208→3244")

    if "static void put_u(char *buf, u32 v);" not in t:
        t = t.replace(
            '#include "genesis_heap_probe.h"\n',
            '#include "genesis_heap_probe.h"\nstatic void put_u(char *buf, u32 v);\n',
            1,
        )
        print("forward-declared put_u")

    if "genesis_heap_probe_run(&g->diag)" not in t:
        key = (
            "            if (g->recovery) {\n"
            '                say(ctx, "Recovery required", "");\n'
            "                return 1;\n"
            "            }\n"
            "            g->lab = (u8)((g->lab + 1) % LAB_N);\n"
        )
        if key not in t:
            raise SystemExit("BTN_TOP site missing")
        t = t.replace(
            key,
            "            if (g->recovery) {\n"
            '                say(ctx, "Recovery required", "");\n'
            "                return 1;\n"
            "            }\n"
            + CAPTURE
            + "            g->lab = (u8)((g->lab + 1) % LAB_N);\n",
            1,
        )
        print("injected Shift+Top capture")

    if "P1BR: object outlives the widget" not in t:
        if LEAVE_CLEAR_OLD not in t:
            raise SystemExit("genesis leave boundary missing")
        t = t.replace(LEAVE_CLEAR_OLD, LEAVE_CLEAR_NEW, 1)
        print("clear diag_valid on view leave")

    if "Deferred numeric diagnostic line" not in t:
        marker = '        text(&d, TILE_TEXT_X, 176, C_DIM, 0, "Shift+Click: Regen");\n'
        if marker not in t:
            raise SystemExit("render hints missing")
        t = t.replace(marker, marker + "\n" + RENDER, 1)
        print("injected text_f presentation")

    if "LAB_AUDIO" in t or '"Audio"' in t:
        raise SystemExit("Audio Lab strings found — wrong base image")

    path.write_text(t)


def main() -> int:
    wt = pathlib.Path(sys.argv[1])
    patch_symbols(wt / "cfw/targets/playplus-1.3.0/symbols.ld")
    patch_target(wt / "cfw/targets/playplus-1.3.0/target.json")
    patch_ui(wt / "cfw/src/genesis_ui.c")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
