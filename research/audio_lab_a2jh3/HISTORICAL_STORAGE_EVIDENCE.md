# A2J-H3 historical storage / DMA evidence (A2J-F0A)

Reconciled from `research/audio_lab_a2jf0a/` and the A2J-F0 parent map. This document freezes what was already established about native file open/read/close and stock `disk_read`. It does not claim hardware validation.

Primary sources:

| Doc | Role |
|---|---|
| `research/audio_lab_a2jf0a/DISK_READ_COMPLETION_AUDIT.md` | Static stock `disk_read` / USDHC wait / bounce / cache |
| `research/audio_lab_a2jf0a/NATIVE_FILE_WRAPPER_CONTRACT.md` | Wrapper ABI, 592-byte FIL, returns |
| `research/audio_lab_a2jf0a/FILE_HANDLE_LIFETIME.md` | Handle across ticks; position in FIL |
| `research/audio_lab_a2jf0a/BUFFER_COMPLETION_EVIDENCE.md` | Emulator destination reuse after return |
| `research/audio_lab_a2jf0a/SEQUENTIAL_WAV_READER_REQUIREMENTS.md` | Historical PCM sequential reader shape |
| `research/audio_lab_a2jf0a/CANCELLATION_AND_FAILURE_CONTRACT.md` | Fail-closed publish rules |
| `research/audio_lab_a2jf0a/RESOURCE_RECOVERY_TARGET.md` | 592-byte heap vs executable margin |
| `research/audio_lab_a2jf0a/ACCEPTANCE_GATE_MATRIX.md` | F0A gates |
| `research/audio_lab_a2jf0a/NEXT_PHASE_RECOMMENDATION.md` | Offline contract decision |
| `research/audio_lab_a2jf0a/EVIDENCE_INDEX.md` | Address table and fixtures |
| `research/audio_lab_a2jf0/NATIVE_FILESYSTEM_API_MAP.md` | Parent wrapper map (note: F0A corrects close result 9) |
| `research/audio_lab_a2jf0/STORAGE_READ_EXECUTION_MODEL.md` | Emulator hook vs physical completion |

## Established findings (exact)

These claims are established by A2J-F0A static disassembly and/or controlled emulator runs. Do not promote them to hardware facts.

1. **Native file open allocates a 592-byte FIL.**  
   `fw_file_open` (`0x600aa8d0`) always calls `operator new` (`0x600aab64`) for `0x250` (592) bytes. The `FIL*` is stored at wrapper `+0x68`. The wrapper is caller-owned (`≥ 0x70` bytes). Reads do not allocate. Sources: `NATIVE_FILE_WRAPPER_CONTRACT.md`, `RESOURCE_RECOVERY_TARGET.md`, `ALLOCATION_AND_CLEANUP_TRACE.tsv`.

2. **Returning close paths release the FIL.**  
   `fw_file_close` (`0x600aa894`) calls `f_close`, then sized-deletes a non-null FIL through `0x601546d8` (`0x250`) and stores 0 at wrapper `+0x68`. Every 592-byte allocation in the F0A trace was freed by the matching close, including missing-file open and read-error close. A second close on an already-cleared wrapper does not free again. Sources: `NATIVE_FILE_WRAPPER_CONTRACT.md`, `ALLOCATION_AND_CLEANUP_TRACE.tsv`, gate F0A8.

3. **Static successful disk-read paths wait for the completion event.**  
   On every disassembled success path, `disk_read` returns only after the event wait in `0x600c0f14` has returned success, optional cache invalidate has finished, and any bounce `memcpy` has finished. No success path returns while that wait is still pending. An asynchronous completion (success return before the wait) was not found. Sources: `DISK_READ_COMPLETION_AUDIT.md`, gate F0A2 PARTIAL.

4. **Destination may be direct or bounce buffer.**  
   Direct path: destination is 4-byte aligned and card flag `+0x25` is clear. Otherwise the transfer targets a 32-byte-aligned bounce inside the card object (`(card+0x38)` aligned, plus `0x20`), then `memcpy` (`0x60150a40`) copies 512 bytes into the caller buffer. Sources: `DISK_READ_COMPLETION_AUDIT.md`.

5. **Emulator disk-fill hook bypasses the physical controller.**  
   The emulator replaces `disk_read` at `0x600bbcd0` and never enters `0x600c04c4`. Successful F0A / H1 bytes came from that hook (`mem_write` sector fill, return 0). A run with the hook removed did not return from `fw_file_open` within 50,000,000 instructions. Sources: `DISK_READ_COMPLETION_AUDIT.md`, `BUFFER_COMPLETION_EVIDENCE.md`, `research/audio_lab_a2jf0/STORAGE_READ_EXECUTION_MODEL.md`.

6. **Completion-event producer NOT established.**  
   The ISR (or other producer) that sets the host event bits waited on by `0x600c0b94` / `0x600b6764` was not located. Sources: `DISK_READ_COMPLETION_AUDIT.md`, gate F0A2, `EVIDENCE_INDEX.md` limitations.

7. **Physical DMA quiescence NOT established.**  
   A DMA beat continuing after the completion interrupt is not ruled out by a USDHC register trace and is not modeled. Cache maintenance is conditional on host `+0x84`. Static completion ≠ physical completion. Only the static claim is made. Sources: `DISK_READ_COMPLETION_AUDIT.md`, `BUFFER_COMPLETION_EVIDENCE.md`, gate F0A6 PARTIAL, F0A blockers list.

## Related wrapper / buffer facts (supporting)

| Fact | Status | Source |
|---|---|---|
| Open/read/close returns: 1/0; count/0/-1; 1/0 | Established (emulator + static) | `NATIVE_FILE_WRAPPER_CONTRACT.md` |
| Open always closes wrapper first (null FIL → `f_close` result 9, no free) | Established | same |
| FatFs close result 0 → wrapper 1; result 9 → wrapper 0 (F0A corrects F0) | Established | same |
| `FIL+0x10` = size; `FIL+0x38` = bytes consumed | Established on this image | same; `FILE_HANDLE_LIFETIME.md` |
| Same FIL survives ~30 ms idle gaps and one other open/read/close | Established on emulator | `FILE_HANDLE_LIFETIME.md`, F0A5 |
| After `fw_file_read` returns on emulator, destination may be reused | Established on emulator | `BUFFER_COMPLETION_EVIDENCE.md`, F0A6 PARTIAL |
| Close does not cancel an in-flight `disk_read` | Established (contract) | `CANCELLATION_AND_FAILURE_CONTRACT.md`, F0A10 |
| Card removal / concurrent writer / unmount while open | NOT established | F0A blockers |

## Storage-related acceptance gates (A2J-F0A)

| Gate | Result | Storage meaning |
|---|---|---|
| F0A2 disk_read completion | PARTIAL | Static wait-before-return; ISR missing; stock body not executed |
| F0A3 Wrapper contract | PASS | Open/read/close returns; FIL freed on measured paths |
| F0A4 Sequential reads | PASS | Concatenated fixture bytes matched (emulator hook) |
| F0A5 Handle across ticks | PASS | Same FIL / position across gaps (emulator) |
| F0A6 Buffer reuse | PARTIAL | Emulator reuse OK; stock DMA-after-IRQ not shown |
| F0A7 EOF and errors | PASS | Short read → 0; missing open frees FIL; injected `disk_read` 4 → -1 |
| F0A8 Allocation | PASS | Eight 592 allocs / eight frees; no alloc during reads |
| F0A9 Sequential WAV reader | PASS | Requirements only; no production parser |
| F0A10 Cancel contract | PASS | Close after in-flight return; no publish on fail |
| F0A11 Resources | PARTIAL | 592 heap measured; executable reader size not measured |

Decision token: `A2JF0A_NATIVE_STREAMING_IO_OFFLINE_SUPPORTED` (`NEXT_PHASE_RECOMMENDATION.md`). Still required before hardware or a production reader: physical `disk_read` completion (event ISR + any DMA after it), card removal / writer races, and the pre-existing session/allocator blockers.

## Historical native address catalog

Thumb entry points are listed as even addresses (call sites may use `|1`).

### File wrapper / FatFs

| Site | Address | Documented in |
|---|---|---|
| `fw_file_open` | `0x600aa8d0` | F0A `EVIDENCE_INDEX`, `NATIVE_FILE_WRAPPER_CONTRACT`; F0 `NATIVE_FILESYSTEM_API_MAP`; H1C `CALL_CHAIN_AUDIT` |
| `fw_file_read` | `0x600aa920` | same |
| `fw_file_close` | `0x600aa894` | same |
| `fw_file_write` | `0x600aa95c` | F0 `NATIVE_FILESYSTEM_API_MAP` (not exercised by F0A reader) |
| Open-time close call | `0x600aa8da` → ret `0x600aa8de` | H1C `CALL_CHAIN_AUDIT` |
| FIL size load / `operator new` call | `0x600aa8de` / `0x600aa8e2` → ret `0x600aa8e6` | H1C `CALL_CHAIN_AUDIT`; F0A alloc LR `0x600aa8e6` |
| Path / FIL store | `0x600aa8ea` (wrapper `+0x68` / `+0x6c`) | H1C `CALL_CHAIN_AUDIT` |
| Failed-open close | `0x600aa912` → ret `0x600aa916` | H1C `CALL_CHAIN_AUDIT` |
| Close null-FIL skip | `0x600aa8a2` (`cbz`) | H1C `CALL_CHAIN_AUDIT` |
| `operator new` thunk | `0x600aab64` | F0A / F0 / H1C |
| `operator new` body | `0x600ad664` | H1C `CALL_CHAIN_AUDIT` |
| `_malloc_r` return site inside new | `0x600ad670` | H1C (not an open caller) |
| Sized delete thunk | `0x601546d8` | F0A `NATIVE_FILE_WRAPPER_CONTRACT` |
| `f_open` | `0x600be558` | F0A / F0 |
| `f_read` | `0x600be90c` | F0A / F0 |
| `f_close` | `0x600bef04` | F0A / F0 |
| `f_close(NULL)` early | `0x600bed3a` (result 9) | `NATIVE_FILE_WRAPPER_CONTRACT` |
| Log stub | `0x600aa68c` (`bx lr`) | F0A `EVIDENCE_INDEX` |
| Native WAV checker (not accept fn) | `0x600cb21c` | `SEQUENTIAL_WAV_READER_REQUIREMENTS.md` |

### disk_read / card / bounce / completion / cache

| Site | Address | Documented in |
|---|---|---|
| `disk_read` entry | `0x600bbcd0` | `DISK_READ_COMPLETION_AUDIT`, F0A / F0 indexes |
| `disk_read` body (drive 2) | `0x600bbc08` | same |
| Card object | `0x20006d28` | `DISK_READ_COMPLETION_AUDIT` |
| Card transfer | `0x600c04c4` | same |
| Card lock helper | `0x600c0bf8` (lock at `card+0x2b8`) | same |
| Host transfer wrapper | `0x600bfa30` | same |
| Host transfer + wait | `0x600c0f14` | same |
| Transfer start | `0x600babb8` | same |
| Event wait | `0x600c0b94` (masks `0xf`, then `0xc`; timeout arg `0x7d0`) | same |
| Event sample primitive | `0x600b6764` | same |
| Yield from wait | `0x600ad658` | same |
| Post-transfer card check | `0x600bf98c(card, 0x258)` expect `0x734` | same |
| Cache invalidate (DCIMVAC) | `0x600b74c8` via `0xE000ED5C` | same |
| Cache clean (pre-transfer) | `0x600b74f4` | same |
| Bounce `memcpy` | `0x60150a40` (512 bytes) | same |
| Emulator-open hang PC (hook off) | `0x6010b8a4` | same |

### Live objects from F0A trace (emulator only)

| Object | Address | Documented in |
|---|---|---|
| Live FIL | `0x2004ced0` | `EVIDENCE_INDEX`, `FILE_HANDLE_LIFETIME` |
| FIL sector window | `0x2004cf20` (`FIL+0x50`) | `BUFFER_COMPLETION_EVIDENCE` |
| Caller buffer | `0x2004a828` | same |
| FS metadata window | `0x200062c0` | same |
| Harness wrapper block | `0x20048960` (0x80) | `FILE_HANDLE_LIFETIME` |

## Historical PCM streaming shape (contrast baseline)

F0A specified a sequential WAV reader, not a GAR loader:

- Path: fixture `/Samples/probe.wav` (4140 bytes), not `/AudioLab/source.gar`.
- Open once; forward `fw_file_read` only (no seek wrapper).
- Header walk: 12-byte RIFF/WAVE, 8-byte chunks, `fmt ` then `data`.
- Payload: at most **1024 bytes** per read into session `buf[GA_CHUNK * 2]`, fed to `alr_process`.
- Publish only after declared data length and close; fail-closed otherwise.
- Runtime heap: one 592-byte FIL for the life of the acquisition.

Sources: `SEQUENTIAL_WAV_READER_REQUIREMENTS.md`, `RESOURCE_RECOVERY_TARGET.md`, `CANCELLATION_AND_FAILURE_CONTRACT.md`.
