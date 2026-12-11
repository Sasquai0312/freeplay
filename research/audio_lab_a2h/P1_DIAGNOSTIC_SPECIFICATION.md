# A2H §19: P1 diagnostic specification (design only)

**Status: specification for owner review. A2H built no diagnostic image, built nothing flashable and
ran nothing on hardware.** P1 preparation and P2 are not authorised. This document replaces the P1
section of `research/audio_lab_a2g/HARDWARE_PREFLIGHT_PLAN.md` with a reviewable design. It does not
make the diagnostic safe to install: installing it is still a firmware update, and that needs its own
review and owner approval.

## 1. Purpose

P1 answers one question the emulator cannot: on the owner's device, in representative projects, is
there a free heap chunk large enough for the Audio Lab session, with margin? Specifically:

- the largest free chunk, compared with the 1 264 B the Audio Lab request needs;
- the total free bytes and the chunk count;
- the `sbrk` headroom;
- whether the free-list metadata is well formed.

P1 does not test Audio Lab, does not allocate and does not exercise any allocator path.

## 2. Base image

| Item | Specification |
|---|---|
| Base | G6D `5fbdddf9` built with C1, i.e. the F1a configuration (`774de1e7…`, 60 840 B extension, `verify.py` PASS 43/43). No Audio Lab, so no `_malloc_r` call from the extension |
| Addition | One read-only probe function and one trigger in the existing Genesis UI |
| Not included | `genesis_audio_get`, `fw_malloc_r`, the Audio Lab lab, any new allocation, any new hook, any interrupt-context code |
| Capacity | F1a leaves 2 648 B above the 2 048 B reserve. The probe must fit in that space without touching the reserve; the size is to be measured at build time, not estimated here |
| Version string | A distinct diagnostic version string so the build cannot be mistaken for a release |

## 3. The probe

### 3.1 Inputs (all static addresses in the stock v1.3.0 image)

| Datum | Address | Evidence |
|---|---|---|
| Free-list head `__malloc_free_list` | `0x20039b54` | `research/audio_lab_a2f/ALLOCATION_SAFETY_REPORT.md`; `symbols.ld` `fw_malloc_free_list` |
| Arena low (`_sbrk` initial end = end of `.bss`) | `0x2003b264` | `symbols.ld` `fw_heap_lo` (literal `0x60171418`) |
| Arena high (`_sbrk` limit) | `0x2005ca64` | `symbols.ld` `fw_heap_hi` (literal at `0x601714a4`, read by `0x60171490`) |
| `_sbrk` heap end | `0x2003b198` | A2H static: `_sbrk` `0x601713e0` loads it (`ldr r5, =0x2003b198`). Not yet in `symbols.ld`; P1 review must add and verify it |
| `errno` | reent block at `_impure_ptr` (`0x200015e8`) | `symbols.ld` `fw_impure_ptr` |
| OOM flag byte | `0x20004c94` | A2F report (read by `operator new` at `0x600ad676`) |

### 3.2 Walk (read-only, bounded, fail-closed)

The walk reuses the checks of the A2G `genesis_heap_fits`. It has been differential-tested against
`_malloc_r` (3 000 cases, 0 mismatches), and refused 193/193 injected corruptions without a fault. The
only difference is that it continues to the end of the list instead of stopping at the first fit:

```
count = 0; total = 0; largest = 0; ok = 1; end = heap_lo; c = free_list
while c:
    if count >= 1024 or c < end or c >= heap_hi or (c & 3): ok = 0; break
    sz = c[0]
    if sz < 12 or (sz & 3) or sz > heap_hi - c:            ok = 0; break
    count += 1; total += sz; largest = max(largest, sz)
    end = c + sz
    c = c[1]
sbrk_end = [0x2003b198]
headroom = heap_hi - sbrk_end   if heap_lo <= sbrk_end <= heap_hi  else  (ok = 0)
```

| Property | How it is met |
|---|---|
| No allocation | No call except the existing toast call (§4). Locals on the stack; the output string is a stack buffer of at most 32 bytes |
| Read-only | Reads only the free-list head, the chunk headers it reaches, `0x2003b198`, `errno` and the OOM byte. No store outside its own stack frame |
| Bounded | At most 1 024 iterations, the same guard as the allocation check |
| Fail-closed | Any check failure sets `ok = 0`, stops the walk and reports "heap ?" without partial numbers. A malformed list is reported, never followed out of the arena |
| Address order and range | Each node must lie above the end of the previous chunk and inside the arena, aligned to 4 |
| Size sanity | ≥ 12, a multiple of 4, and not past the arena end |

**Concurrency limit.** The walk runs in thread mode, in the main loop, like the Audio Lab check. An
interrupt that allocates or frees could change the list during the walk. A2G and A2H could not exclude
that (vectors 116, 128 and 129 stay partial). A torn read is therefore possible in principle. The walk
stays memory-safe because every pointer is range-checked before it is dereferenced. The result could be
inconsistent, so it must be taken several times and reported as a range, never as one exact figure.

### 3.3 Output

| Item | Specification |
|---|---|
| Mechanism | The existing Genesis toast: `say()` → stock `fw_toast_show` (`0x600d99c0`) |
| Device evidence that this path draws | On `1.3.0-FreePlay0.2g` the owner saw a Genesis generation error message on the device (`research/g6d/09_native_scale_interaction.md`). That message is drawn by the same `say` → `fw_toast_show` path |
| Allocation on the path (static) | `fw_toast_show` = `strncpy(toast+0x19, msg, 0x20)` with a terminator (`0x600ec040` → `0x60151a76`), then the redraw `0x600d9908`. No direct edge reaches an allocator (A2H direct-call closure: 4 functions, no allocator). The redraw makes 12 virtual calls through the display and timer objects. They are not resolved here; P1 review must resolve them or accept them as stock display behaviour that already runs for every toast in G6D |
| Format | Toasts are limited to 32 characters, so the result is split over two toasts shown on successive trigger presses, for example `H n14 f55664 L54108` and `H s24 e12 o1 ok`: n = chunk count, f = total free, L = largest, s = sbrk headroom, e = errno, o = OOM flag |
| Failure | `heap ?` when `ok = 0` |

No new screen, no file write, no USB or MIDI output. The SD card is not written, so the owner's
projects are not touched.

### 3.4 Trigger

The probe runs only on an explicit owner action, in thread mode, from a Genesis UI input handler. It
never runs from a timer, the main-loop tick or an interrupt. The exact input (for example a Shift
combination on the Genesis config screen that G6D does not use) is to be chosen in the P1 build review.
It must be checked against the G6D input map so that no existing binding changes.

## 4. Measurement protocol (for the later P1 execution phase, not authorised now)

| Step | Condition | Record |
|---|---|---|
| 1 | After boot, empty project | Two toasts, three times |
| 2 | After loading each representative owner project (read-only use) | Same |
| 3 | After loading samples into a scratch project | Same |
| 4 | After heavy pattern editing in a scratch project | Same |

**Abort:** any `heap ?`, any reset, any UI stall. A largest chunk below 1 264 B in a normal project
blocks P2 outright. A margin below a threshold the owner sets (A2G proposed 8 KiB) blocks it too.

## 5. Recovery

As in `research/g5c_3/09_rollback_procedure.md`:
- reinstall the last hardware-validated image (`1.3.0-FreePlay0.2g`) from the menu;
- otherwise, a bootloader install of stock `PlayPlus_v1.3.0.ppf`.

The probe changes nothing persistent, so removing the image restores the prior state. The risks of the
update itself (for example a power loss during flashing) are unchanged by the probe.

## 6. Review checklist before any P1 build is authorised

1. The probe source compiles into the F1a configuration with no new section, hook or patch record.
2. `verify.py` passes unchanged, and the reserve is kept.
3. The emulator shows the probe's numbers equal to a Python walk of the same heap. Malformed lists
   (the A2G corruption set) give `heap ?` without a fault.
4. An emulator allocation trace during the probe shows zero calls to `_malloc_r`, `operator new` or
   `_sbrk`.
5. The 12 virtual calls in the toast redraw are resolved, or explicitly accepted.
6. The trigger is checked against the G6D input map.
7. The `0x2003b198` address is added to `symbols.ld` with its evidence.

Items 3 to 5 are emulator and static work that a P1 preparation phase would do. None was done in A2H.
