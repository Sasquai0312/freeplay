# P0 owner hardware preflight closeout

**Decision: `P0_OWNER_HARDWARE_PREFLIGHT_PASSED`**

| Item | Value |
|---|---|
| Date | 11 December 2026 (America/Phoenix) |
| Scope | Physical-device baseline and recovery preparedness only |
| Reporter | Owner (Justin Jacobs) |
| Evidence class | **Owner-confirmed.** The research agent did not observe the device, did not compute artifact hashes on the owner's media, and did not re-run the checks |
| Last hardware-validated firmware | **`1.3.0-FreePlay0.2g`** (unchanged) |

This closeout is the P1A track's record of the same owner P0 results. Frozen A2H and A2G research results are not modified. The A2I copy of this closeout is `research/audio_lab_a2i/P0_OWNER_HARDWARE_PREFLIGHT.md` (same decision; kept with each track so either branch can be reviewed alone).

## 1. Owner-confirmed checklist

| # | Item | Result | What was confirmed |
|---|---|---|---|
| 1 | Installed firmware | **PASS** | Device reports **`1.3.0-FreePlay0.2g`** |
| 2 | Genesis Alpha 2 Hardened build | **PASS** | The Alpha 2 Hardened build is present as an owner-accessible install artifact |
| 3 | Current SD card and project backup | **PASS** | A backup of the current card and projects exists |
| 4 | Stock recovery artifact accessible | **PASS** | `PlayPlus_v1.3.0.ppf` is accessible for rollback |
| 5 | Known-working Genesis 0.2g artifact accessible | **PASS** | The last hardware-validated `1.3.0-FreePlay0.2g` install artifact is accessible |
| 6 | Normal device boot and operation | **PASS** | The device boots and operates normally on the installed firmware |
| 7 | Playback baseline | **PASS** | Sample playback, internal synthesis and external MIDI operation each pass on the installed firmware |

## 2. Artifact availability versus independent hash verification

| Claim | Status after P0 |
|---|---|
| Recovery and install artifacts are **accessible** to the owner | **Owner-confirmed PASS** (§1 items 2, 4, 5) |
| The files the owner can reach are the **same bytes** recorded in research (full SHA-256 match) | **Not established by P0.** No independent hash of the owner's copies was reported |
| The installed image on the device matches a research SHA-256 | **Not established by P0.** The version string was confirmed; a digest was not |

**P1A must not treat P0 as hash verification.** Before any diagnostic packaging decision or physical diagnostic deployment, full SHA-256 verification of:

1. the exact diagnostic artifact proposed for install, and  
2. the stock and `1.3.0-FreePlay0.2g` recovery copies that would be used to roll back,

remains required. Owner-confirmed accessibility is necessary and not sufficient.

Reference for the stock image size and partial digest: `research/audio_lab_a2g/HARDWARE_PREFLIGHT_PLAN.md` (`PlayPlus_v1.3.0.ppf`, SHA-256 `535a903d…94876`, 4 098 017 B).

## 3. Effect on the P1 diagnostic path

| Stage | Status after P0 |
|---|---|
| P0 baseline / recovery preparedness | **`P0_OWNER_HARDWARE_PREFLIGHT_PASSED`** |
| P1A offline preparation (specification review, allocation-free probe, offline validation, non-flashable ELF) | **Authorised** (existing offline scope) |
| Diagnostic PPF packaging | **Not authorised** |
| Physical diagnostic execution | **Not authorised** |
| Audio Lab session allocation on hardware | **Not authorised** (device allocation gate still BLOCKED) |
| P2 | **BLOCKED** |

The A2H specification in `research/audio_lab_a2h/P1_DIAGNOSTIC_SPECIFICATION.md` remains the design baseline for P1A. P0 completion does not change that specification's "build nothing flashable / run nothing on hardware" stance.

## 4. What P0 does not authorise

`P0_OWNER_HARDWARE_PREFLIGHT_PASSED` does **not** authorise:

- diagnostic firmware packaging or flashing;
- physical-device diagnostic execution;
- Audio Lab session allocation on hardware;
- P2 hardware testing;
- production release or merge.

## 5. Owner review gate

P1A continues offline preparation only. Any later readiness label such as `READY_FOR_OWNER_DIAGNOSTIC_PACKAGE_REVIEW` (when earned) still means **review**, not packaging or execution. Physical steps wait on a separate owner decision after hash-verified artifacts exist.
