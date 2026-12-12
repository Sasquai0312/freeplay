#!/usr/bin/env python3
"""Experimental research-only verifier helper for C2-R.

Does NOT replace cfw/tools/verify.py. Production verify.py remains unchanged.

Extends the production TBB/TBH sizing heuristic to also honour Capstone's
`cmp.w` mnemonic (production only tracks `cmp`). Fail-closed otherwise:
same sweep, same region rules; no blanket exemption for cfw_lfo_input.

Usage:
  experimental_verify_tbb.py <reconstructed_or_built.ppf> <lo_hex> <hi_hex>
Prints sweep errors for [lo, hi) under (a) production rule and (b) cmp.w-aware rule.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from capstone import CS_ARCH_ARM, CS_MODE_MCLASS, CS_MODE_THUMB, Cs
from capstone.arm import ARM_OP_IMM, ARM_OP_MEM, ARM_REG_PC


def _load_ppf(path: Path):
    tools = Path(__file__).resolve().parents[3] / "cfw" / "tools"
    sys.path.insert(0, str(tools))
    from ppf import PPF  # noqa: WPS433

    return PPF(str(path))


def _pc_rel(i):
    if not i.operands:
        return None
    op = i.operands[-1]
    m = i.mnemonic
    if op.type != ARM_OP_MEM or op.mem.base != ARM_REG_PC:
        return None
    a = ((i.address + 4) & ~3) + op.mem.disp
    if m == "ldrd" or (m == "vldr" and i.op_str.startswith("d")):
        return a, 8
    if m in ("ldrh", "ldrsh"):
        return a, 2
    if m in ("ldrb", "ldrsb"):
        return a, 1
    return a, 4


def sweep(img, lo, hi, accept_cmp_w: bool):
    """Mirror of production verify.sweep with optional cmp.w tracking."""
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    md.detail = True
    lits, skips = {}, {}
    for _ in range(8):
        errs, a, last_cmp = [], lo, {}
        before = (dict(lits), dict(skips))
        while a < hi:
            if a in lits:
                a += max(lits[a], 2) if lits[a] >= 2 else 2
                continue
            if a in skips:
                a += skips[a]
                continue
            got = list(md.disasm(img(a, min(4, hi - a)), a, count=1))
            if not got:
                if not any(la <= a < la + n for la, n in lits.items()):
                    errs.append(f"undecodable code at {a:#x} in {lo:#x}..{hi:#x}")
                a += 2
                continue
            i = got[0]
            r = _pc_rel(i)
            if r and lo <= r[0] < hi:
                lits.setdefault(r[0], r[1])
            is_cmp = i.mnemonic == "cmp" or (accept_cmp_w and i.mnemonic == "cmp.w")
            if is_cmp and len(i.operands) == 2 and i.operands[1].type == ARM_OP_IMM:
                last_cmp[i.op_str.split(",")[0]] = i.operands[1].imm
            if i.mnemonic in ("tbb", "tbh"):
                idx = i.op_str.split(",")[1].strip(" ]").split()[0]
                n = last_cmp.get(idx)
                w = 1 if i.mnemonic == "tbb" else 2
                t0 = i.address + 4
                if n is None:
                    end, k = hi, 0
                    while t0 + k * w < min(end, hi):
                        e = img(t0 + k * w, w)
                        end = min(end, t0 + 2 * int.from_bytes(e, "little"))
                        k += 1
                    size = k * w
                    if end <= t0:
                        errs.append(f"{i.address:#x}: {i.mnemonic} table could not be sized")
                else:
                    size = (n + 1) * w
                skips[t0] = (size + 1) & ~1
            a += i.size
        if (dict(lits), dict(skips)) == before:
            break
    return errs, skips


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(2)
    ppf = _load_ppf(Path(sys.argv[1]))
    lo, hi = int(sys.argv[2], 16), int(sys.argv[3], 16)

    def img(a, n):
        return ppf.read(a, n)

    # Production rule (cmp only)
    e0, _ = sweep(img, lo, hi, accept_cmp_w=False)
    # Experimental (cmp + cmp.w)
    e1, sk = sweep(img, lo, hi, accept_cmp_w=True)
    print("production_cmp_only_errors", e0)
    print("experimental_cmp_w_errors", e1)
    print("experimental_skip_entries", {hex(k): v for k, v in sorted(sk.items()) if lo <= k < hi})
    # Fail closed: experimental must not invent success by deleting checks
    if e1 and not e0:
        print("UNEXPECTED: experimental introduced new errors")
        sys.exit(1)
    sys.exit(0 if not e1 else 1)


if __name__ == "__main__":
    main()
