# Evidence index

| File | Role |
|---|---|
| `evidence/trace.json` | HE1–HE12. VTOR `0x60030000`. Every hooked entry has IPSR 0. GPT holders stayed 0 |
| `evidence/check_code.txt` | Production `check_code`, 0 errors. SHA-256 `dd66dce83e4438ab0350d61c83e1c1e7011758babfd22ad476d8cdf11dae2d73` |
| `tools/a2jh1e_trace.py` | Hooks on the unchanged image. HE6 is the only behavioral injection |
| `ALLOCATION_CONTEXT_TRACE.tsv` | One row per scenario |

The container `3840fb65d8532c4ae0740f0d2310cd7480b196f4bd584c5979b0e758e25e08cb` was shredded. `disk_read` is the emulator card fill. The audio callback ran from the host millisecond tick, with `ipsr` left at 0, which is not exception entry. Pattern readback was not used. `emu_slice` was not started.

Historical inventories reused, not re-derived: `research/audio_lab_a2h/results/irq/irq_inventory.json` and `research/audio_lab_a2i/REMAINING_INTERRUPT_REACHABILITY.md`. The vector slots and the lock tails were read again from the stock image.
