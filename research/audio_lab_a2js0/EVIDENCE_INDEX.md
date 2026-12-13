# Evidence index

Phase: A2J-S0 snapshot architecture specification and PCM acquisition safety research.

Decision: `A2JS0_NATIVE_ACQUISITION_LIFETIME_BLOCKED`

Next phase: targeted native PCM ownership research. Not A2J-S1.

Branch: `cursor/audio-lab-a2js0-snapshot-acquisition-3a35`

Parent: `3547cef3937087740a93a7d1748edc7057ae768d`

Worktree: `/tmp/a2ja2-repo`. The checkout at `/agent/repos/freeplay` was not used.

## Recorded decisions

- `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`
- Accepted: `A2JD0_DEPENDENCY_AUDIT_COMPLETE`
- A2J-B unauthorized. P2 BLOCKED. No implementation, no link, no flash, no hook, no PCM dereference.

## Commands

Layout, host only. Clang 18.1.3. Not a firmware link.

```
clang --target=thumbv7em-none-eabi -mfloat-abi=soft -mcpu=cortex-m7 \
  -std=c11 -ffreestanding -c
```

`sizeof(struct genesis_audio)` from that compile is 1,256, alignment 8. `alr_state` is 80. `alr_event` is 12. `alr_config` is 24. Session offsets: `ch0` 4, `ch1` 8, `vel` 36, `st` 104, `ev` 184, `buf` 232.

File hashes below are SHA-256 of the deliverables before this index was added. This index is covered by the git commit that adds the directory.

## Deliverable hashes

| File | SHA-256 |
|---|---|
| `OWNER_ARCHITECTURAL_DECISION.md` | `17766604540e6aca61f9634eead401450c03f82c0905c73d4639d98684550d52` |
| `BASELINE_PROVENANCE.md` | `b83c8aa993467c2379484f6eb1f32c4fbc4bf6a6266113577ce24390ad9501fb` |
| `SNAPSHOT_PRODUCT_CONTRACT.md` | `ab8e468cb81dc0bb8f07841f25fda95620f1625f9ae0173ebb593950b502ad2d` |
| `SNAPSHOT_STATE_TRANSITIONS.tsv` | `8fca348b012f4e1a273692c305a1cab4ede2bfdab66aba67bc6efbaeda162bb3` |
| `SESSION_FIELD_CLASSIFICATION.tsv` | `71481e2a2027d1f7164a1a64089d42a29b85592c5de47eefe8e2d8cf5aa858d2` |
| `SNAPSHOT_DATA_INDEPENDENCE.md` | `de23f952fe69db0608b480ed1a50a93778b89cee4f8acd05d3c33b1368e4b226` |
| `PCM_ACQUISITION_ACCESS_MAP.tsv` | `1066a6443a8ae6ef198246921d0fe98b0167e338fddfda170dd19f5a702d7702` |
| `NATIVE_OWNERSHIP_RESEARCH.md` | `530aeeca8f5a8ba8e04c5d1ad1910ce24995f8de58d2b9ea0de6ecbdde139eac` |
| `ACQUISITION_CONSISTENCY_REQUIREMENTS.md` | `ef7d4eeae456c5fcd53a4be22310f0516eaaa42f8960705ae9f510136788e60d` |
| `CANCELLATION_AND_PUBLICATION_ORDERING.md` | `62a81bcc6a767ab816c2063da7f2f065074de534d574b5497198721a0800d8a2` |
| `PROJECT_TRANSITION_REQUIREMENTS.md` | `58774b40246cea170d45fc7c146663012e1a0cb305e990855f82453ffe74f446` |
| `GENERATE_REGENERATE_APPLY_CONTRACT.md` | `90d8d02f50ec40f400f8192aad7275ef70ccd302bb2133be49f6124a76029f7a` |
| `SNAPSHOT_REGRESSION_SPECIFICATION.tsv` | `f5a7e9955890abbeec2015136a88cb387b57ba0ac961da3aae1c219a22095095` |
| `RESOURCE_FEASIBILITY.md` | `359e58c2bc6b60802e422a7c2de3bdba6e4e3644e1ee8a9e07ef00fd8544f2b3` |
| `ACCEPTANCE_GATE_MATRIX.md` | `4cdaab8409379ac001c1f676b6c97786124df4bb088db803e142ab116654d4c6` |
| `NEXT_PHASE_RECOMMENDATION.md` | `d65b3e22f34250325d4c7b1b33ddf5b3bf5ddc42062ccee86d6b8534545b9693` |

## Native addresses used

| Item | Address or offset | Source |
|---|---|---|
| Pool | `project + 0x418`, entries `pool + 0x04`, stride `0x38` | `cfw/targets/playplus-1.3.0/target.h` |
| Sample reader | `instrument + 0xd8`, `RD_DATA` `+0x1c`, `RD_GAIN` `+0x68` | `target.h`, used by `cfw/src/mod.c` |
| Reader gain hooks | `0x60112e3e`, `0x60113126` | `research/g0/02_architecture_map.md` |
| `cfw_edit_lock` | disables the audio IRQ via `fw_audio_irq_off` `0x600b1121` | `cfw/src/slice.c` |
| `operator new` | `0x600ad664`, thunk `0x600aab65` | A2G / A2F symbol lists |
| `fw_undo_push` | `0x600ecfb9` | Prior A2J-A2 audit. Sequencer, not PCM |
| Input swallow | `cfw_lfo_input` returns `cfw_genesis_input` when the Genesis view is alive. `POINTS` returns before the stock handler when that returns 1 | `cfw/src/lfoui.c`, `cfw/src/screen.c` |
| `ST_RUN` return 1 | `genesis_ui_audio_lab.patch` | Built into the A2J-A image. SI10 exercised Back |

## Source references

- `research/audio_lab_a2i/src/genesis_integration/genesis_audio.c` lines 65–146: `same_source`, `begin`, `step`, `cancel`.
- `research/audio_lab_a2i/src/genesis_integration/genesis_audio.h`: the 1,256-byte object.
- `research/audio_lab_a2i/src/genesis_integration/genesis_ui_audio_lab.patch`: `ST_RUN` tick, input swallow, `do_generate` on `GA_DONE`.
- `research/audio_lab_a2ja/src/a2ja_session.patch`: `audio_binding_ok`, leave retirement. Not modified.
- `research/audio_lab_a2i/src/genesis_integration/a2i_hardening.patch`: Apply `source_matches` and `dest_fp_hash`. Not modified.
- `cfw/src/sliceview.c` `cfw_pool_sample`: copies the channel vector, does not load PCM samples.
- `cfw/src/mod.c` `cfw_voice_heads`: `RD_DATA` compared with `smp->ch[0]`.
- `research/audio_lab_a2c/include/al_rhythm_min.h`: working state, no PCM pointer.
- A2J-D0 `research/audio_lab_a2jd0/`: ownership, acquisition model, cancellation audit. Not repeated except where this phase needed the voice and input gap.

## Limitations

- No firmware image was linked. The implementation SHA above is the A2J-A image, which still implements the live-bound contract.
- No historical suite was re-run. SI2, SI3, SI4, SI8, and SL4 stay FAIL under that contract.
- The stock function that loads sample frames in the audio IRQ, and the function that frees those frames, were not reconstructed. The CFW comparison that aliases `RD_DATA` to the pool left channel was read from source.
- Project open was not executed. The harness has no such gesture.
- Session field offsets are from the Thumb compile checked against the known 1,256-byte size, not from a new link map.
- UI offsets `asrc` 3206, `audio` 3208, and `dest_fp_hash` 3212 follow the static asserts and the A2I size asserts (UI size 3,216). `prev.valid` is inside `gen_preview` on the UI object. Harness byte 139 is not that field.

## Pull request

Creating the pull request against `cursor/audio-lab-a2jd0-dependency-audit-3a35` was refused: the GitHub account must be a collaborator. The branch is on the remote. Compare:

https://github.com/Sasquai0312/freeplay/compare/cursor/audio-lab-a2jd0-dependency-audit-3a35...cursor/audio-lab-a2js0-snapshot-acquisition-3a35
