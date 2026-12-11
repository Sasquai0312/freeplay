# A2G §17: proposed read-only hardware preflight (for owner review)

**This is a proposal. Nothing in it was executed.** A2G built no flashable candidate, ran nothing on
hardware, and flashed nothing. Every step needs explicit owner approval. Stages P1 and later also need
a separately built and reviewed diagnostic image.

No step may perform an allocation, call an unverified native function, write samples or patterns, or
mask interrupts.

## 0. Current knowledge (emulator, not device)

| Quantity | Virtual Play+ value | Source |
|---|---|---|
| Heap arena | `0x2003b264`–`0x2005ca64`, 137 216 B | static |
| After boot | 20 free chunks, 60 588 B free, largest 54 108 B; heap end `0x2005ca4c` (24 B of sbrk headroom) | emulator, booted F6a snapshot |
| After the stock import of six fixtures | 15 chunks, 60 232 B, largest 54 108 B | A2E/A2F harness |
| Before the first Audio Lab analysis (R2) | 14 chunks, 56 928 B, largest 54 108 B | R2 on F6g |
| After it | 14 chunks, 55 664 B, largest 54 108 B (−1 264 B) | R2 on F6g |
| `errno` in the reent block at boot | already 12 (ENOMEM). Stock code has already taken a nonfatal allocation-failure path, most likely `_sbrk_r` with 24 B of headroom | emulator |
| OOM flag `0x20004c94` | 1 after boot (every later `operator new` failure is fatal) | emulator, static |

These numbers depend on the project, the samples loaded and the usage history. A real device with
owner projects may differ widely. That is the main thing the preflight would measure.

## 1. Stage P0: no firmware change (owner, read-only)

| Step | Method | Abort if |
|---|---|---|
| Firmware identity | Settings → Firmware: record the version line. On the card, record the SHA-256 and size of every `.ppf` in `Firmware` | Anything unexpected |
| Recovery artifacts | Confirm the card holds `PlayPlus_v1.3.0.ppf` (SHA-256 `535a903d…94876`, 4 098 017 B) and the last hardware-validated FreePlay image. Rollback: `research/g5c_3/09_rollback_procedure.md` | Either is missing |
| Backups | Full copy of the SD card (projects, samples) to a computer, verified by file count and size | Copy incomplete |
| Representative conditions | List the projects the owner uses: sample count, total sample size, pattern count | — |
| Main-loop feel | With the current firmware: UI responsiveness while the transport plays, as a baseline | — |

P0 cannot measure the heap: the stock firmware exposes no memory statistics.

## 2. Stage P1: diagnostic candidate (needs a separate phase to build and review)

A diagnostic CFW image without the Audio Lab allocation. Its only addition is a read-only heap probe
shown on the existing Genesis screen.

**The probe**
- The A2G `genesis_heap_fits` walk, extended to report chunk count, total free bytes, the largest chunk
  and the sbrk headroom (`fw_heap_hi` minus the `_sbrk` heap end), plus a "metadata well formed" flag.
- It reads only. It does not allocate (the Genesis UI object it draws in already exists in G6D), and
  it calls no unverified native function.
- Its output is text through the existing toast and draw path.

**Measurements**

| Measurement | Method | Abort if |
|---|---|---|
| Largest suitable chunk ≥ 1 264 B | Probe after boot, after loading each representative project, and after heavy use (sample loads, pattern edits) | Metadata flag false, or largest chunk < 1 264 B in a normal project |
| Heap margin | Largest chunk and total free across those conditions; margin left for stock `operator new` after a hypothetical 1 264 B allocation | Margin < 8 KiB (proposed threshold, owner to confirm) |
| Main-loop cadence | Count `cfw_app_update` calls per second through the existing millisecond timer (`fw_millis`) | — |
| Watchdog | None is documented or found statically. Observe whether long main-loop work causes a reset; no deliberate stalls | Any unexplained reset |

## 3. Stage P2: Audio Lab on device (blocked)

Only once the device allocation gate is lifted by the owner (`ACCEPTANCE_GATE_MATRIX.md`, G2/G3 and
P1 results):
- an Audio Lab analysis of synthetic fixtures copied to the card, in a scratch project;
- cancellation responsiveness (Back while analysing);
- audio coexistence (analysis while the transport plays; listen for dropouts);
- per-slice duration from the timer;
- one allocation per power cycle, checked with the P1 probe before and after.

**Abort criteria:** any audio dropout, UI stall, reset, metadata flag false, or "No memory" in a normal
project.

## 4. Recovery

`research/g5c_3/09_rollback_procedure.md`:
- menu reinstall of the last validated FreePlay image;
- otherwise, a bootloader install of stock `PlayPlus_v1.3.0.ppf`, alone in `Firmware`, by reset.

The bootloader is never modified. A power loss during an update remains a risk the procedure cannot
remove.

## 5. Separation

| Needs no firmware change | Needs a diagnostic candidate |
|---|---|
| Firmware identity, recovery files, backups, project inventory, subjective UI baseline | Heap state, largest chunk, margin, main-loop cadence, slice duration, audio coexistence |
