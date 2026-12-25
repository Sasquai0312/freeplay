#!/usr/bin/env python3
"""Run the isolated CAP1 ARM image in Unicorn and compare it with the host digest."""
import json
import struct
import subprocess
import sys
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UcError
from unicorn.arm_const import UC_ARM_REG_SP, UC_ARM_REG_PC, UC_ARM_REG_LR

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"


def load_elf(mu, path):
    with open(path, "rb") as fh:
        elf = ELFFile(fh)
        entry = elf.header["e_entry"]
        for seg in elf.iter_segments():
            if seg["p_type"] != "PT_LOAD":
                continue
            vaddr = seg["p_vaddr"]
            memsz = seg["p_memsz"]
            start = vaddr & ~0xFFF
            end = (vaddr + memsz + 0xFFF) & ~0xFFF
            try:
                mu.mem_map(start, end - start)
            except UcError:
                pass
            mu.mem_write(vaddr, seg.data())
        symbols = {}
        symtab = elf.get_section_by_name(".symtab")
        if symtab:
            for sym in symtab.iter_symbols():
                symbols[sym.name] = sym["st_value"]
        return entry, symbols


def main():
    elf_path = OUT / "cap1_arm.elf"
    mu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    # Map the regions the linker script uses. Segment loading fills flash/RAM.
    for base, size in (
        (0x00010000, 256 * 1024),
        (0x20000000, 64 * 1024),
        (0x80000000, 8 * 1024 * 1024),
    ):
        mu.mem_map(base, size)
    entry, symbols = load_elf(mu, elf_path)
    sp = symbols.get("__stack_top", 0x20004000)
    stop = symbols.get("harness_main")
    mu.reg_write(UC_ARM_REG_SP, sp)
    mu.reg_write(UC_ARM_REG_LR, 0x0000FFF0 | 1)
    # Enable CP10/CP11 in case the compiler emits VFP spills.
    mu.mem_map(0xE000E000, 0x1000)
    mu.mem_write(0xE000ED88, struct.pack("<I", 0x00F00000))

    # The session is a few million Thumb instructions. Run in slices and stop
    # when the mailbox magic appears, without a per-instruction Python hook.
    stopped = False
    pc = entry | 1
    try:
        for _ in range(40):
            mu.emu_start(pc, 0, timeout=30_000_000, count=20_000_000)
            pc = mu.reg_read(UC_ARM_REG_PC) | 1
            magic = struct.unpack("<I", mu.mem_read(0x20000000, 4))[0]
            if magic == 0x43324231:
                stopped = True
                break
            if mu.reg_read(UC_ARM_REG_PC) == (entry & ~1):
                break
    except UcError as exc:
        pc = mu.reg_read(UC_ARM_REG_PC)
        print(json.dumps({"ok": False, "error": str(exc), "pc": pc}))
        return 1

    raw = bytes(mu.mem_read(0x20000000, 44))
    fields = struct.unpack("<11I", raw)
    names = [
        "magic", "rc", "digest", "loops", "keeps", "frames", "sizeof_cap1",
        "stack_used", "callback_calls", "align_ch0", "guard_ok",
    ]
    mail = dict(zip(names, fields))
    host = subprocess.check_output([str(OUT / "host_session")], text=True).strip()
    host_digest = int(host.split("digest=")[1].split()[0], 16)
    result = {
        "ok": bool(stopped and mail["rc"] == 0 and mail["digest"] == host_digest and mail["guard_ok"] == 1),
        "stopped": stopped,
        "mailbox": mail,
        "host": host,
        "host_digest": host_digest,
        "entry": entry,
        "sp": sp,
        "unused_stop_symbol": stop,
    }
    print(json.dumps(result, indent=2))
    (OUT / "arm_result.json").write_text(json.dumps(result, indent=2) + "\n")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
