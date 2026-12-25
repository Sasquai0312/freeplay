# GNI-0 closeout

## Primary decision

`GNI0_NATIVE_INTEGRATION_PARTIAL`

FreePlay 1.0.2 can host additional Fill and Randomize generators without replacing the native screens. The current parameter surface, preview rules, persistent state, and unmeasured 1.0.2 link do not yet support a full Genesis 0.3 migration. The owner's installed firmware file was not independently hashed.

## Git provenance

| Ref | Commit |
|---|---|
| Upstream FreePlay 1.0.2 | `217be18dfb44949393e92af7273e9fbc5234ea43` (`v1.0.2`) |
| This fork `origin/main` | `5835b33745b5b6eca92466585f79ccb00fb28c0b` (0.1 beta) |
| Research branch | `cursor/gni-0-upstream-audit-b3e1` |
| Genesis owner-validated tag | `05dfd8d05eea93517ca9b14f9705364f20d13d86` |
| G6D | `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` |
| Audio Lab H5A, unmodified | `0091111299f2f88efc744ed0d4ae8fe5ed4cf343` |

## Validations executed

- Upstream tag and commit pin.
- Stock Play+ hash against the patch input.
- Patcher reproduction of `PlayPlus_FreePlay.ppf` against the published output hash.
- Decoded version string `1.3.0-FreePlay1.0.2`.
- Source review of Fill, Randomize, scale, selection, MIDI FX, USB audio, streaming, pool, and Slicer.
- Read-only comparison with preserved Genesis, G6D, and Audio Lab reports.
- Search for the owner firmware file and for CAP2B artifacts.

## Confirmed findings

- Published 1.0.2 Play+ firmware is reproducible from official 1.3.0 stock firmware and the upstream patch package.
- Fill extra types share stock undo, dirty state, pad refresh, and `cfw_sel_each`.
- Randomize extra types share stock amount, preview, apply, and undo, and they edit existing trigs.
- Track scale and root are already resolved by `cfw_scale_of`.
- 1.0.2 extension space is a 256 KiB region; the Genesis 0.2h ceiling was 64 KiB and nearly full.
- Upstream arp, Slicer, USB recording, and streaming overlap later Genesis and Audio Lab work and should be reused rather than copied.
- Licence duties are MIT plus the notices in `NOTICE.md` and the CC BY-SA exception.

## Unresolved questions

- SHA-256 of the owner's installed `PlayPlus_FreePlay.ppf`.
- Exact free extension and cave bytes from a 1.0.2 link map.
- Whether Fill should gain Randomize-style preview.
- Where a visible seed lives, and whether it is saved with the project.
- Markov Learn persistence.
- CAP2B location and contents.
- Hardware behaviour. The owner statement that 1.0.2 is installed and working is not a qualification of this audit.

## Resource constraints

- `cfw_ram` is 256 bytes and full.
- `mod_save` is 2,376 bytes with a fixed layout contract.
- Pool capacity is reduced by a 64 KiB arena and a Play+ stream reserve.
- Randomize preview runs in the audio interrupt.
- Fill currently exposes one extra parameter per type.
- No Genesis module has been linked into 1.0.2 in this audit.

## Recommended next step

Owner review. If implementation is later authorized, GNI-1 should follow `10_gni1_scope.md`: a 1.0.2 link baseline, then one Euclidean Fill type. Do not start GNI-1 from this closeout.

## Deliverables

1. `01_upstream_provenance.md`
2. `02_architectural_comparison.md`
3. `03_fill_randomize_paths.md`
4. `04_engine_portability.md`
5. `05_resource_budget.md`
6. `06_parameter_interface.md`
7. `07_scale_chord_ownership.md`
8. `08_audio_lab_cap2b.md`
9. `09_risk_register.md`
10. `10_gni1_scope.md`
11. `11_validation_evidence.md`

Stopped for owner review. Offline research is not hardware qualification.
