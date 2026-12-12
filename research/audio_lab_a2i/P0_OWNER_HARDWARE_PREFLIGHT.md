# P0 owner hardware preflight closeout

**Decision: `P0_OWNER_HARDWARE_PREFLIGHT_PASSED`**

| Item | Value |
|---|---|
| Date | 11 December 2026 (America/Phoenix) |
| Scope | Physical-device baseline and recovery preparedness only |
| Reporter | Owner (Justin Jacobs) |
| Evidence class | **Owner-confirmed.** The research agent did not observe the device, did not compute artifact hashes on the owner's media, and did not re-run the checks |
| Last hardware-validated firmware | **`1.3.0-FreePlay0.2g`** (unchanged) |

This closeout records the owner's P0 results for the A2I and P1A tracks. It does **not** change any frozen A2H, A2G or earlier research result. Emulator evidence stays emulator evidence.

## 1. Owner-confirmed checklist

The owner reports that every P0 checklist item passed:

| # | Item | Result | What was confirmed |
|---|---|---|---|
| 1 | Installed firmware | **PASS** | Device reports **`1.3.0-FreePlay0.2g`** |
| 2 | Genesis Alpha 2 Hardened build | **PASS** | The Alpha 2 Hardened build is present as an owner-accessible install artifact |
| 3 | Current SD card and project backup | **PASS** | A backup of the current card and projects exists |
| 4 | Stock recovery artifact accessible | **PASS** | `PlayPlus_v1.3.0.ppf` is accessible for rollback |
| 5 | Known-working Genesis 0.2g artifact accessible | **PASS** | The last hardware-validated `1.3.0-FreePlay0.2g` install artifact is accessible |
| 6 | Normal device boot and operation | **PASS** | The device boots and operates normally on the installed firmware |
| 7 | Playback baseline | **PASS** | Sample playback, internal synthesis and external MIDI operation each pass on the installed firmware |

Items 6 and 7 together are the owner-confirmed normal-operation baseline. Item 7's three sub-checks (sample playback, internal synthesis, external MIDI) are listed separately in the owner report and are all PASS.

## 2. Artifact availability versus independent hash verification

| Claim | Status after P0 |
|---|---|
| Recovery and install artifacts are **accessible** to the owner | **Owner-confirmed PASS** (§1 items 2, 4, 5) |
| The files the owner can reach are the **same bytes** recorded in research (full SHA-256 match) | **Not established by P0.** No independent hash of the owner's copies was reported |
| The installed image on the device matches a research SHA-256 | **Not established by P0.** The version string `1.3.0-FreePlay0.2g` was confirmed; a device-side or card-side digest was not |

**Before any diagnostic packaging or physical diagnostic deployment, full SHA-256 verification of the exact artifact to be installed (and of the recovery copies that would be used to roll back) remains required.** Owner-confirmed availability does not satisfy that requirement.

Reference digests that still need to be checked against the owner's media when a later phase authorises that check:

| Artifact | Research reference |
|---|---|
| Stock `PlayPlus_v1.3.0.ppf` | A2G preflight plan: SHA-256 `535a903d…94876`, 4 098 017 B (`research/audio_lab_a2g/HARDWARE_PREFLIGHT_PLAN.md`) |
| `1.3.0-FreePlay0.2g` | Last hardware-validated FreePlay image; digest to be taken from the owner's known-good install media at verification time |
| Any later diagnostic image | Digest of the reviewed non-flashable build, recorded only after a separate packaging authorisation |

## 3. Mapping to the A2G P0 proposal

A2G proposed P0 as a no-firmware-change, owner-only stage (`research/audio_lab_a2g/HARDWARE_PREFLIGHT_PLAN.md` §1). The owner closeout covers that stage's intent:

| A2G P0 step | Covered by |
|---|---|
| Firmware identity | Items 1–2 |
| Recovery artifacts | Items 4–5 (availability only; see §2) |
| Backups | Item 3 |
| Representative conditions / project inventory | Not separately itemised in the owner report; not claimed complete here |
| Main-loop / normal-operation feel | Items 6–7 |

P0 still cannot measure the heap: stock firmware exposes no memory statistics. That measurement remains a P1 diagnostic concern.

## 4. What P0 does not authorise

`P0_OWNER_HARDWARE_PREFLIGHT_PASSED` does **not** authorise:

- diagnostic firmware packaging or flashing;
- physical-device diagnostic execution;
- Audio Lab session allocation on hardware;
- P2 hardware testing;
- production release or merge.

Offline A2I hardening and offline P1A diagnostic preparation remain the authorised research scope until a separate owner decision.

## 5. Effect on A2I readiness

| Before P0 | After P0 |
|---|---|
| A2H readiness `READY_FOR_P1_DIAGNOSTIC_BUILD_REVIEW` (review of a proposed diagnostic only) | Unchanged for **diagnostic packaging and execution**: still not authorised |
| Physical baseline / recovery preparedness | Now **`P0_OWNER_HARDWARE_PREFLIGHT_PASSED`** |
| Device allocation gate (H6 / interrupt–allocator concurrency) | Still **BLOCKED** |
| P2 | Still **BLOCKED** |

A2I continues offline: remaining interrupt sites, preview staleness, source binding, identity, early warm reset, and capacity. See `HARDWARE_READINESS.md`.
