#!/usr/bin/env python3
"""Dry-link G6D-style CFW objects without producing a flashable PPF.

Measures cave + extension sizes via cfw/tools/link.py (production linker).
Optional experimental objects are retained through gc_keep.

Usage:
  dry_link_measure.py --tree /path/to/repo --out DIR [--extra-src FILE ...]
                       [--gc-keep SYM ...] [--label NAME]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def repo_paths(tree: str):
    tree = os.path.abspath(tree)
    cfw = os.path.join(tree, "cfw")
    tools = os.path.join(cfw, "tools")
    sys.path.insert(0, tools)
    from link import Linker, load_symbols  # noqa: E402

    return tree, cfw, tools, Linker, load_symbols


def h(x):
    return int(x, 0) if isinstance(x, str) else x


CFLAGS = [
    "-mthumb",
    "-Oz",
    "-ffreestanding",
    "-fno-builtin",
    "-fno-pic",
    "-fno-exceptions",
    "-fno-unwind-tables",
    "-fno-asynchronous-unwind-tables",
    "-ffunction-sections",
    "-fdata-sections",
    "-fno-common",
    "-fshort-enums",
    "-std=c11",
    "-Wall",
    "-Wextra",
    "-Werror",
]


def compile_one(cc, cpu, includes, src, out_o):
    cmd = [cc] + cpu + CFLAGS + includes + ["-c", src, "-o", out_o]
    subprocess.run(cmd, check=True)
    return out_o


def compile_list(cc, cpu, includes, sources, bdir, prefix):
    objs = []
    for src in sources:
        sp = os.path.normpath(src)
        op = os.path.join(bdir, f"{prefix}_{os.path.splitext(os.path.basename(sp))[0]}.o")
        objs.append(compile_one(cc, cpu, includes, sp, op))
    return objs


def section_stats(lk):
    text = rodata = pad_est = 0
    by_obj = {}
    for addr, size, path, name in lk.sections:
        base = os.path.basename(path)
        by_obj.setdefault(base, {"text": 0, "rodata": 0, "other": 0, "sections": []})
        kind = "text" if ".text" in name else ("rodata" if ".rodata" in name else "other")
        by_obj[base][kind] += size
        by_obj[base]["sections"].append({"name": name, "addr": addr, "size": size})
        if kind == "text":
            text += size
        elif kind == "rodata":
            rodata += size
    return {"text_sections": text, "rodata_sections": rodata, "by_obj": by_obj}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True, help="repo root (G6D worktree or current)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="L0")
    ap.add_argument("--extra-src", action="append", default=[], help="extra .c paths (abs or relative to cwd)")
    ap.add_argument("--extra-inc", action="append", default=[])
    ap.add_argument("--gc-keep", action="append", default=[])
    ap.add_argument("--skip-lld", action="store_true", default=True)
    args = ap.parse_args()

    tree, cfw, tools, Linker, load_symbols = repo_paths(args.tree)
    tdir = os.path.join(cfw, "targets", "playplus-1.3.0")
    t = json.load(open(os.path.join(tdir, "target.json")))
    img = t["images"][0]
    ext = img["ext"]
    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)

    cc = os.environ.get("CC", "clang")
    cpu = img["cpu"]
    includes = [f"-I{os.path.join(cfw, 'src')}"] + [
        f"-I{os.path.normpath(os.path.join(tdir, d))}" for d in img.get("include", ["."])
    ]
    for inc in args.extra_inc:
        includes.append(f"-I{os.path.abspath(inc)}")

    # Resolve stock-relative sources against tdir
    def resolve(srcs):
        return [os.path.normpath(os.path.join(tdir, s)) for s in srcs]

    cave_srcs = resolve(img["sources"])
    ext_srcs = resolve(ext["sources"])

    cave_objs = compile_list(cc, cpu, includes, cave_srcs, out_dir, f"{args.label}_cave")
    ext_objs = compile_list(cc, cpu, includes, ext_srcs, out_dir, f"{args.label}_ext")

    extra_objs = []
    for src in args.extra_src:
        sp = os.path.abspath(src)
        op = os.path.join(out_dir, f"{args.label}_x_{os.path.splitext(os.path.basename(sp))[0]}.o")
        # Experimental objects join the extension set so GC can keep them via gc_keep.
        extra_objs.append(compile_one(cc, cpu, includes, sp, op))

    all_ext_objs = set(ext_objs + extra_objs)

    syms = {}
    for s in img["symbols"]:
        syms.update(load_symbols(os.path.join(tdir, s)))

    base, limit = h(img["cave"][0]), h(img["cave"][1])
    gc_keep = set(img.get("gc_keep", [])) | set(args.gc_keep)

    lk = Linker(
        base,
        syms,
        limit,
        {},
        (h(ext["at"]), h(ext["limit"]), all_ext_objs),
        gc=bool(img.get("gc")),
        gc_keep=gc_keep,
    )
    for o in cave_objs + ext_objs + extra_objs:
        lk.add(o)
    code = lk.link()
    ea, eb = lk.ext_out
    # finalize header like build.py
    if struct.unpack_from("<I", eb, 0)[0] != h(ext["magic"]):
        raise SystemExit("ext header magic missing — .ext_hdr not produced")
    struct.pack_into("<I", eb, 4, len(eb))
    struct.pack_into(
        "<I",
        eb,
        8,
        sum(struct.unpack_from(f"<{len(eb) // 4 - 3}I", eb, 12)) & 0xFFFFFFFF,
    )

    cave_size = len(code)
    ext_size = len(eb)
    ext_cap = h(ext["limit"]) - h(ext["at"])
    cave_cap = limit - base
    free_ext = ext_cap - ext_size
    reserve = 2048
    feature_budget = free_ext - reserve

    stats = section_stats(lk)
    # Which experimental symbols survived?
    retained = {n: v for n, v in lk.symbols.items() if n.startswith("a2d_") or n.startswith("alr_")}

    report = {
        "label": args.label,
        "tree": tree,
        "clang": subprocess.check_output([cc, "--version"], text=True).splitlines()[0],
        "cpu": cpu,
        "linker": "cfw/tools/link.py",
        "ld_lld": os.path.exists("/usr/bin/ld.lld"),
        "cave": {
            "base": base,
            "limit": limit,
            "size": cave_size,
            "capacity": cave_cap,
            "free": cave_cap - cave_size,
        },
        "extension": {
            "base": h(ext["at"]),
            "limit": h(ext["limit"]),
            "size": ext_size,
            "capacity": ext_cap,
            "free": free_ext,
            "reserve": reserve,
            "feature_budget": feature_budget,
            "sha256": hashlib.sha256(bytes(eb)).hexdigest(),
        },
        "gc_dropped_bytes": getattr(lk, "gc_dropped", 0),
        "gc_keep": sorted(gc_keep),
        "retained_experimental_symbols": {k: f"{v:#010x}" for k, v in sorted(retained.items())},
        "writable_sections": "rejected_by_linker_policy",
        "section_stats": {
            "text_sections": stats["text_sections"],
            "rodata_sections": stats["rodata_sections"],
            "by_obj_summary": {
                k: {"text": v["text"], "rodata": v["rodata"], "other": v["other"]}
                for k, v in sorted(stats["by_obj"].items())
            },
        },
        "extra_objects": [os.path.basename(o) for o in extra_objs],
    }

    with open(os.path.join(out_dir, f"{args.label}_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    with open(os.path.join(out_dir, f"{args.label}_ext.bin"), "wb") as f:
        f.write(bytes(eb))
    with open(os.path.join(out_dir, f"{args.label}_cave.bin"), "wb") as f:
        f.write(code)
    with open(os.path.join(out_dir, f"{args.label}_link.map"), "w") as f:
        for n, v in sorted(lk.symbols.items(), key=lambda kv: kv[1]):
            f.write(f"{v:#010x} {n}\n")
        for addr, size, path, name in lk.sections:
            f.write(f"section {addr:#010x} {size:#x} {os.path.basename(path)} {name}\n")

    print(
        f"{args.label}: cave={cave_size}/{cave_cap} ext={ext_size}/{ext_cap} "
        f"free_ext={free_ext} feature_budget={feature_budget} gc_dropped={report['gc_dropped_bytes']}"
    )
    print(f"wrote {out_dir}/{args.label}_report.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
