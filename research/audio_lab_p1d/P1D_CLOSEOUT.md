# P1D closeout — artifact delivery

## Decisions

| Kind | Value |
|---|---|
| Delivery | **`P1_DIAGNOSTIC_DELIVERY_VALIDATED`** |
| Installation | **BLOCKED** |

Accepted: `P1_DIAGNOSTIC_PACKAGE_PARTIAL`, `DIAGNOSTIC_INSTALLATION_BLOCKED`, and PK1–PK8, PK11, PK12 inside the P1P evidence. No firmware was rebuilt, repackaged, modified, installed, or flashed. P2 and the Audio Lab device allocation gate stay **BLOCKED**.

## Gates updated here

| Gate | Status | Why |
|---|---|---|
| PK9 Recovery verification | **PENDING_OWNER** | Stock digest still matches the copy on this machine. The 0.2g parts are still in the owner's private folder. The owner has not confirmed the digest of the local files they would use. This phase does not mark PK9 passed. |
| PK10 Artifact availability and integrity | **PASS** | Seven private parts were uploaded, downloaded back, and joined. The join equals the frozen artifact byte for byte. |

Pending owner verification:

- Run `reconstruct_p1_diagnostic.ps1` on the downloaded parts and keep the file only if it prints `SUCCESS`.
- Hash the local stock ppf and the joined 0.2g ppf and send those digests back.
- Do not install.

## What was delivered

Private folder, owner-only: https://drive.google.com/drive/folders/1BQZm8WqXoShU97nM-fGu9cLq4et2OKe3

| | |
|---|---|
| Filename after join | `PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` |
| Size | 4,270,809 |
| Container SHA-256 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |
| Payload SHA-256 | `851dded86868448064679a26f60b0536f96786cc226e1af5bcd6242d89177c67` |
| Version string in the frozen image | `1.3.0-FreePlay0.2h` |
| Parts | 7, listed in `PART_MANIFEST.md` |

## Provenance

| Item | Value |
|---|---|
| Source artifact | `/opt/cursor/artifacts/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` |
| P1P branch | `cursor/audio-lab-p1p-diagnostic-package-3a35` |
| P1P commit | `ec72f0aa58929f921ca4e6a7de415efb31165475` |
| This branch | `cursor/audio-lab-p1d-artifact-delivery-3a35` |

The documentation commit sits on that P1P commit. Firmware sources were not edited.

GitHub PR creation was refused: **must be a collaborator**. The branch is pushed. Open it against `cursor/audio-lab-p1p-diagnostic-package-3a35`:

https://github.com/Sasquai0312/freeplay/compare/cursor/audio-lab-p1p-diagnostic-package-3a35...cursor/audio-lab-p1d-artifact-delivery-3a35

## Stop

Delivery and the verification instructions stop here. A physical install still needs a separate owner authorization after PK9 is confirmed on the owner's own files.
