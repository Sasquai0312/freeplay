# P1AS-F closeout — FLUSH safety

## Decisions

| Kind | Value |
|---|---|
| Primary | **`P1ASF_DIAGNOSTIC_OFFLINE_VALIDATED`** |
| Readiness | **`READY_FOR_OWNER_DIAGNOSTIC_PACKAGE_REVIEW`** |

Accepted and preserved: `P1ASR_DIAGNOSTIC_OFFLINE_PARTIAL`, `DIAGNOSTIC_PACKAGING_BLOCKED`, and the eleven passing P1AS-R gates. R6 is now **PASS** (R6a–R6f).

This readiness decision does **not** authorize packaging, flashing, hardware execution, production merge, A2J, or P2. P0 stays passed (7/7, not re-run). Last hardware-validated firmware remains `1.3.0-FreePlay0.2g` (not re-run). Device allocation and P2 stay **BLOCKED**. Toast stays rejected.

## What changed about R6

The unresolved edge was “dirty → FLUSH → type-7 begin → `_malloc_r`”. On this image that chain is not the presentation path.

Diagnostic `g->dirty` calls `DISP_REFRESH` (`0x600ab134`), which enqueues the Genesis slot. The slot’s widget is stock **type-9** with `cfw_wave_render` → `cfw_genesis_render` → stack `put_u` + `text_f`. Across idle, ordinary redraw, capture, repeat, invalid metadata, and a shrunk free list:

- FLUSH method `0x600ab350`: **0** during paint
- type-7 begin `0x600b43c8`: **0**
- `sniprintf`: **0**
- `_malloc_r` / `operator new` / delete: **0**
- free-list head and sbrk end: **unchanged**

Leaving Genesis does call FLUSH once and malloc 10 times. The same numbers occur when Back is pressed with the diagnostic never armed. Those allocations are ordinary UI restoration, not type-7, and not caused by the numeric line.

Type-7 begin still reaches `_malloc_r` if a dirty type-7 widget is actually composed. That did not happen on this screen. Observed targets are not every target compose could reach on another screen.

## Git provenance

| Ref | SHA |
|---|---|
| P1AS-R tip | `5676bfb0d9e659eba26adbb809ba0aec7008da49` |
| P1AS | `d43c1e40510bdba7ad2318f25e35f041a1aad3d3` |
| C2-A `c2noj_keep` | `cf73079b8c874903039c9542d7430ddce1dce9f3` |
| This work | `cursor/audio-lab-p1asf-flush-safety-3a35` |

## Resources

Unchanged present image: **61436** bytes, margin **2052**, reserve **2048**. sha256 `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100`. No new PPF.

## Regressions

| Suite | Result |
|---|---|
| Host heap probe | PASS |
| emu_slice | **43/43** |
| G5C-2 | **84/84** |
| Scale/seed | **44/44** |
| Firmware paint / lifecycle | see comparative and lifecycle reports |

## Limitations

- Not an allocator concurrency proof.
- Not an Audio Lab heap measurement.
- Transport-playing presentation was not run.
- Compose is an indirect call pump; the type-7 conclusion is “not observed on this screen”, plus a static split between type-9 and type-7.

## PR restriction

Branch pushed: `cursor/audio-lab-p1asf-flush-safety-3a35` at `3e270350306e949ac8d2cf2097d2bfcb8d9347dc`.
GitHub PR creation failed: **must be a collaborator**. Open the PR from the GitHub UI if desired. Base: `cursor/audio-lab-a0-feasibility`.

## Owner action

Review `research/audio_lab_p1asf/`. A packaging review may now consider the diagnostic safety gates closed offline. Do not create, flash, or ship a package from this phase.
