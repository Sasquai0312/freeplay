# P1P closeout — diagnostic package

## Decisions

| Kind | Value |
|---|---|
| Packaging | **`P1_DIAGNOSTIC_PACKAGE_PARTIAL`** |
| Readiness | **`DIAGNOSTIC_INSTALLATION_BLOCKED`** |

Accepted from P1AS-F, inside the offline evidence already recorded there: `P1ASF_DIAGNOSTIC_OFFLINE_VALIDATED`, `READY_FOR_OWNER_DIAGNOSTIC_PACKAGE_REVIEW`, and closure of R6.

One diagnostic candidate was built, checked, and copied. It was not installed, flashed, or executed on hardware. The production Audio Lab tree was not modified. P2 and the device allocation gate stay **BLOCKED**.

The packaging rollup is partial because two owner-side gates are open: the known-working `1.3.0-FreePlay0.2g` file was not re-hashed on this machine, and the candidate has no public download URL. The firmware image itself matched the frozen hash and passed the offline suites. Installation is not authorized. A later install needs a separate approval after PK9 and PK10 close.

## Provenance

| Ref | SHA |
|---|---|
| Firmware tree | `05407efab93686f51e13ae9a761146a62c6e7b52` on `cursor/audio-lab-p1p-diagnostic-package-3a35` |
| Immediate parent of that tip | `39fc7ff6ceebc556daa961c9ffb3127fc423a806` |
| P1AS-R tip (ancestor named in the brief) | `5676bfb0d9e659eba26adbb809ba0aec7008da49` |
| Frozen C2-A | `cf73079b8c874903039c9542d7430ddce1dce9f3` |
| A0 feasibility (ancestor, P1AS-F's named PR base) | `e46de7a442afc7cb4e66a64c8a73ca2c29e9328f` |

Review base for the P1P diff: `cursor/audio-lab-p1asf-flush-safety-3a35`. A pull request against A0 would include the whole diagnostic stack. Ancestry was not merged or rewritten. The cloud branch suffix `-3a35` is why the branch name is longer than the brief's `cursor/audio-lab-p1p-diagnostic-package`.

## Candidate

| Field | Value |
|---|---|
| Filename | `PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` |
| Size | 4,270,809 bytes |
| Container SHA-256 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |
| Payload SHA-256 | `851dded86868448064679a26f60b0536f96786cc226e1af5bcd6242d89177c67` |
| Version string | `1.3.0-FreePlay0.2h` |
| Extension | 61,436 bytes, margin 2,052, reserve 2,048 |
| Location | `/opt/cursor/artifacts/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` |
| Git | not committed |

The container hash is the SHA-256 of the entire Intel HEX file. The payload hash is the decoded segment bytes. They are different objects and both were checked. The decoded payload matches the frozen patch replay.

Expected Genesis configuration: Melody, Euclid, Arp, Turing, Markov, Mutate, Chords. Shift+Top on the config screen arms the heap line. No Audio Lab.

No general release. No Drive link. The upload tool cannot accept this file in one request, and split parts would make the owner reconstruct it. If the artifact path is not visible in the session, delivery is unavailable.

## What the line means

Example from the packaged image, idle emulator, transport stopped:

`n17 f57048 L54108Y`

| Mark | Meaning | Unit |
|---|---|---|
| `n` | Number of free chunks the probe walked | count |
| `f` | Sum of those chunks' sizes | bytes |
| `L` | Largest single free chunk | bytes |
| `Y` | That largest chunk is at least 1264 bytes | flag |
| `N` | That largest chunk is smaller than 1264 bytes | flag |
| `heap bad` | The probe refused the metadata. No numbers are shown | — |

`heap bad` is what the panel shows when `magic` is not `GHP1` or `status` is not OK. Status 1 is bad metadata (pointer, alignment, size, or sbrk range). A walk that exceeds 1024 nodes, including a cycle, is status 2. Two walks that disagree are status 3. The invalid-head run on this image showed `heap bad` with status 1.

`Y` / `N` compare the largest free chunk with **1264 bytes**. 1264 is the nano-malloc chunk for the 1256-byte Audio Lab session object (1256 bytes rounded up, plus the 8-byte chunk header). The diagnostic image does not contain that object. The flag only says whether a free chunk at least that large was observed on **this** heap.

The insufficient-chunk run rewrote free-chunk sizes on a disposable emulator snapshot and showed `n17 f472 L48N` with no allocation during paint.

## Limits, stated directly

- The diagnostic measures the heap of the independent diagnostic firmware.
- It does not directly measure the complete Audio Lab firmware.
- A large contiguous chunk does not guarantee a future allocation.
- A quiet observation interval does not establish allocator concurrency safety.
- Physical measurements do not authorize P2.

## Offline results

| Check | Result |
|---|---|
| Frozen container match | PASS |
| `check_code` | 0 errors |
| emu_slice | 43/43 |
| G5C-2 | 84/84 |
| Scale/seed | 44/44 |
| Activation | 14/14 |
| FLUSH / type-7 during paint | 0 / 0, malloc 0 |
| Undiagnosed leave vs diagnosed leave | both malloc 10, FLUSH 1, type-7 0 |
| C2-A tree | unmodified |

## Recovery

| Artifact | Status |
|---|---|
| A. `PlayPlus_v1.3.0.ppf` | Hashed here. 4,098,017 bytes. `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| B. `1.3.0-FreePlay0.2g` | Documented, not re-hashed. Expected 4,267,913 bytes, `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3`. **Pending preflash recovery gate.** |
| C. This diagnostic | Hashed. Not a recovery image |

P0 confirmed the device version string. P0 did not hash the card file. Do not invent a replacement 0.2g image.

## Owner action

Do not install this file during P1P.

When a later authorization exists, follow `OWNER_HARDWARE_TEST_PROTOCOL.md` and `OWNER_RECOVERY_PROCEDURE.md`. Hash the diagnostic and both recovery files first. Supported observations from the existing offline evidence are: fresh boot with an empty project, transport stopped, repeated Shift+Top, and normal dismissal. Project loads, playback, synthesis, and external MIDI stay deferred for a separate review. Do not modify original projects or samples. Do not fill the heap on purpose.

## PR restriction

GitHub PR creation from this agent was refused: **must be a collaborator** on `Sasquai0312/freeplay`. The branch is pushed. Open the PR from the GitHub UI against `cursor/audio-lab-p1asf-flush-safety-3a35`:

https://github.com/Sasquai0312/freeplay/compare/cursor/audio-lab-p1asf-flush-safety-3a35...cursor/audio-lab-p1p-diagnostic-package-3a35

## Stop

Package preparation and offline validation stop here. No physical-device access, no flashing, no Audio Lab allocation, no P2, no A2J, no production merge, no verifier edit, no reserve reduction, no allocator patch.
