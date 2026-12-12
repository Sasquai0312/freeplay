# P1B closeout — final preflash review

## Decision

**`READY_FOR_EXPLICIT_OWNER_INSTALL_AUTHORIZATION`**

This review does not install the diagnostic and does not authorize installation. The next required act is a separate explicit owner authorization that names `PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf`. Until that message exists, do not copy the file to the card.

No procedural blocker remains inside the recorded evidence. P2 and the Audio Lab device-allocation gate stay **BLOCKED**.

## Owner verification accepted

| Artifact | Size | SHA-256 | Owner |
|---|---:|---|---|
| `PlayPlus_v1.3.0.ppf` | 4,098,017 | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` | MATCH |
| `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf` (`1.3.0-FreePlay0.2g`) | 4,267,913 | `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3` | MATCH |
| `PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` (`1.3.0-FreePlay0.2h`) | 4,270,809 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` | MATCH |

All seven diagnostic parts passed their individual SHA-256 checks on Windows. P0 stays **PASS, 7/7**. PK9 and PK10 are **PASS**. PK1–PK8, PK11, and PK12 stay **PASS** inside the scope already recorded. All twelve packaging gates pass in that scope.

## Evidence reviewed

| Source | What it supplies |
|---|---|
| `research/audio_lab_p1asf/` | Diagnostic paint is type-9. FLUSH and type-7 stay at 0 during the line. Leave-Genesis allocations match a leave with the diagnostic never armed |
| `research/audio_lab_p1p/OWNER_HARDWARE_TEST_PROTOCOL.md` | First hardware session: empty project, transport stopped, repeated Shift+Top, normal dismissal. Project loads, playback, synthesis, and MIDI stay deferred |
| `research/audio_lab_p1p/OWNER_RECOVERY_PROCEDURE.md` | Preferred rollback is the verified 0.2g file copied to `PlayPlus_FreePlay_01.ppf`. Stock is the last resort |
| `research/audio_lab_p1p/DIAGNOSTIC_ARTIFACT_MANIFEST.md` | Card name, version `1.3.0-FreePlay0.2h`, frozen hashes |
| `research/audio_lab_p1p/RECOVERY_ARTIFACT_MANIFEST.md` and `research/audio_lab_p1d/RECOVERY_ARTIFACT_MANIFEST.md` | Stock and 0.2g identities. P1D left PK9 pending; the owner match above closes it |
| `research/audio_lab_p1d/` | Private delivery, round-trip byte match, Windows reconstruction now confirmed by the owner |
| `research/g5c_3/07_owner_installation.md` | Card path `Firmware\PlayPlus_FreePlay_01.ppf`, menu update, eject, stock file left in place. Do not use the public installer |
| `README.md` and `research/g5d/01_release_manifest.md` | Rear reset only when the `Firmware` folder holds the stock file alone |

The procedure that uses those mechanisms is `OWNER_PREFLASH_PROCEDURE.md`.

## First session limits

Supported by the offline suites, and the only measurements in the first session:

- New empty project.
- Transport stopped.
- Shift+Top on the Genesis config screen, then the same gesture again.
- Back until Genesis closes, then a check that the line is gone.

Deferred until those results are reviewed: project switching, sample playback, synthesis, external MIDI, and any other expanded condition.

## Provenance

| Item | Value |
|---|---|
| Firmware | Unchanged. No rebuild, no repackage, no source edit |
| Parent | `cursor/audio-lab-p1d-artifact-delivery-3a35` at `b3259faa1ebe81094e0800abcdeb9302ab584e76` |
| This branch | `cursor/audio-lab-p1b-preflash-review-3a35` |

## PR restriction

GitHub PR creation was refused: **must be a collaborator**. The branch is pushed. Open it against `cursor/audio-lab-p1d-artifact-delivery-3a35`:

https://github.com/Sasquai0312/freeplay/compare/cursor/audio-lab-p1d-artifact-delivery-3a35...cursor/audio-lab-p1b-preflash-review-3a35

## Stop

Preflash review stops here.
