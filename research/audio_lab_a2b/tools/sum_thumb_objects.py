#!/usr/bin/env python3
"""Sum Thumb -Oz object text sizes from size(1) table in results/thumb_link_sizes.txt stdin or files."""
from __future__ import annotations

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
objs = sorted((ROOT / "results" / "thumb").glob("*_Oz.o"))
core = [
    "al_util_Oz.o",
    "al_source_mem_Oz.o",
    "al_pitch_Oz.o",
    "al_analyze_Oz.o",
    "al_map_Oz.o",
]
rows = []
for o in objs:
    out = subprocess.check_output(["size", str(o)], text=True).splitlines()[1].split()
    text, data, bss = int(out[0]), int(out[1]), int(out[2])
    rows.append((o.name, text, data, bss))

core_text = sum(t for n, t, d, b in rows if n in core)
acq_text = sum(t for n, t, d, b in rows if n in core or n == "al_sample_source_Oz.o")
stubs = sum(t for n, t, d, b in rows if n == "thumb_stubs_Oz.o")
print(f"CORE_OBJ_TEXT_Oz {core_text}")
print(f"CORE_PLUS_ACQ_OBJ_TEXT_Oz {acq_text}")
print(f"STUBS_OBJ_TEXT_Oz {stubs}")
print(f"PROJECTED_LINKED_CORE_PLUS_STUBS_Oz {core_text + stubs}  # projected, not measured ELF")
print(f"PROJECTED_LINKED_CORE_ACQ_PLUS_STUBS_Oz {acq_text + stubs}")
print("COMPARE_G6D_FEATURE_BUDGET_2212  # core alone exceeds tip free feature budget")
