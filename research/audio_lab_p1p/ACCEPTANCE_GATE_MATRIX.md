# P1P acceptance gates

| Gate | Status | Evidence |
|---|---|---|
| PK1 Frozen image reproduction | **PASS** | Clean `p1asr_build.sh present` container SHA-256 equals `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100`. Hash covers the full HEX text. No source edit to force the match. |
| PK2 Correct PPF packaging | **PASS** | Established packer output, copied without re-encoding. Play+ / stock 1.3.0, extension `0x60190b00` span 61436, bytes outside cave and hooks = 0, version `1.3.0-FreePlay0.2h`. |
| PK3 Packaged payload identity | **PASS** | Packaged `PPF.text` equals the patch replay. Payload SHA-256 `851dded86868448064679a26f60b0536f96786cc226e1af5bcd6242d89177c67`. |
| PK4 Production verifier | **PASS** | `check_code` 0 errors on the packaged file. `verify.py` `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`. |
| PK5 Firmware-backed regression | **PASS** | emu_slice 43/43, G5C-2 84/84, scale/seed 44/44, on the packaged file. |
| PK6 Diagnostic activation and presentation | **PASS** | 14/14. Line `n17 f57048 L54108Y`. Repeat, lab cycle, dismissal. |
| PK7 Transitive diagnostic allocation audit | **PASS** | Paint: FLUSH 0, type-7 0, malloc 0, free-list and sbrk unchanged. `heap bad` and `n17 f472 L48N` allocate nothing. Leave mallocs 10 with or without the diagnostic. |
| PK8 Executable reserve and resource integrity | **PASS** | Extension 61436, margin 2052, reserve 2048. No Audio Lab strings. `tbb`/`tbh` 19. |
| PK9 Recovery artifact identification | **PARTIAL** | Stock `PlayPlus_v1.3.0.ppf` re-hashed (`535a903d…`, 4098017). `1.3.0-FreePlay0.2g` is documented (`6b4ce1ae…`, 4267913) and was **not** re-read. Pending preflash recovery gate. |
| PK10 Owner artifact availability | **PARTIAL** | One file at `/opt/cursor/artifacts/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf`. Not in git. No public or Drive URL. Drive cannot take the 4.2 MB file in one upload. |
| PK11 Owner-facing test and recovery protocol | **PASS** | `OWNER_HARDWARE_TEST_PROTOCOL.md` and `OWNER_RECOVERY_PROCEDURE.md`. They do not authorize installation during P1P. |
| PK12 Frozen C2-A preservation | **PASS** | `research/audio_lab_c2a` matches `cf73079b8c874903039c9542d7430ddce1dce9f3`. Adopted image remains `c2noj_keep` `4485aa14846ca020181290f01e0e5e18a3cb4b4ade790a75e64f78da09fb70e0`. Not rebuilt and not modified. |

## Before any physical installation

These must be **PASS** first. They are PASS now: PK1, PK2, PK3, PK4, PK5, PK6, PK7, PK8, PK11, PK12.

These are still open:

- PK9: the owner hashes the exact 0.2g file and the exact stock file they would write to the card.
- PK10: the owner has the diagnostic file and its SHA-256 matches `d2a869cb…`.
- A separate written authorization to install. This phase does not provide it.

P2 and the Audio Lab device-allocation gate stay **BLOCKED** after those close. A diagnostic measurement does not open them.

## Decisions

| Kind | Value |
|---|---|
| Packaging | **`P1_DIAGNOSTIC_PACKAGE_PARTIAL`** |
| Readiness | **`DIAGNOSTIC_INSTALLATION_BLOCKED`** |

The image, the package, and the offline suites passed. The rollup stays partial because the 0.2g recovery file was not re-hashed here and the candidate has no owner download URL. Installation stays blocked. Neither decision authorizes flashing.
