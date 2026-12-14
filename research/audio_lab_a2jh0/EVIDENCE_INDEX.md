# A2J-H0 evidence index

Branch `cursor/audio-lab-a2jh0-hybrid-feasibility-3a35`, parent `47576ea6a073b4dfc7a786d9dc9edfd651443f38`.

H0 was linked at 7:42 PM America/Phoenix on December 13, 2026 (`2026-12-14T02:42:49Z`). H2 was linked at 7:43 PM (`2026-12-14T02:43:48Z`).

## Deliverables

| File | Role |
|---|---|
| `BASELINE_PROVENANCE.md` | Accepted decision, frozen commits, reproduced image |
| `NATIVE_TRANSFER_CAPABILITY_AUDIT.md` | H-A and H-D |
| `DERIVED_SNAPSHOT_DATA_REQUIREMENTS.md` | Fields the preview still needs |
| `HOST_SNAPSHOT_FEASIBILITY.md` | Host reconstruction on two fixtures |
| `ANALYSIS_CODE_RETIREMENT_MAP.tsv` | What left the image and what stayed |
| `HYBRID_RESOURCE_CANDIDATES.tsv` | H0 through H4 |
| `NET_EXECUTABLE_RESOURCE_REPORT.md` | Linked spans and margins |
| `RUNTIME_MEMORY_REPORT.md` | Session, stack, `FIL`, records |
| `SNAPSHOT_VALIDATION_CONTRACT.md` | Untrusted-record rules |
| `ARCHITECTURE_COMPARISON.md` | Six configurations, none adopted |
| `REMAINING_DEPENDENCY_MATRIX.md` | Which blockers each architecture retires |
| `NEXT_PHASE_RECOMMENDATION.md` | `A2JH0_TRANSFER_MECHANISM_BLOCKED` |
| `EVIDENCE_INDEX.md` | This file |

## Sources

| File | SHA-256 |
|---|---|
| `src/genesis_audio.c` | `8a16360a6d36e2728ade695abcf13c4a7c543666ab761a4ba0a3406c9af57718` |
| `src/genesis_audio.h` | `a599355bfa90c4649ea1b10fc6b34ee2e70c2a4a86624ce7f351d49fc230e3d0` |
| `src/snapshot_load.c` | `ffb08f6e61f2dcc7fcf62cc2e29002568a2ea78508a384781349ca103c019083` |
| `tools/a2jh0_build.sh` | `bf4aa800ef14870661a6fc955cc0b7ae205a9d6d08e7459d7999d3758b5931f6` |
| `tools/apply_candidate.py` | `e13939dd0c11f377a6ae8b6f1949ee69d6cc3e565ce65224a49ecff8fecca7d0` |
| `tools/host_snapshot.c` | `e4bbe9007fad06f48e7b0412953b13d503207312e7614ab45f57790611886a21` |

## Provenance

`no_ppf=0` means the container was shredded. `patch.json` and `link.map` stayed in `/tmp` and are not committed.

| Image | File | SHA-256 |
|---|---|---|
| H0 | `evidence/h0_provenance.txt` | `5df30f914053d808e4b539c8addf5032ccb79fa7a717b90c66fec9d2365c9f5a` |
| H1 | `evidence/h1_provenance.txt` | `055f9a111597e576c903bfc831542153b54bdc3fe04e7be1de4d0142689073cb` |
| H2 | `evidence/h2_provenance.txt` | `949cb315ad46ce809731cb933c8952ed94f5928a9ee6071cc053d5df4ef258aa` |
| H3 | `evidence/h3_provenance.txt` | `41a378bb13415a9ec82dbdc9c1ee10ad51d1876a9b85b4ca0958b702b5457eb7` |
| H2 `check_code` | `evidence/h2_check_code.txt` | `91c5b3059a43661d6ebf0164b93ede355f878797961e8b22bac663f293ce6a70` |

## Reproduce

```text
clang -DA2JH0_HOST -I research/audio_lab_a2c/include -O2 -Wall -Wextra -Werror \
  research/audio_lab_a2jh0/tools/host_snapshot.c \
  research/audio_lab_a2f/src/al_rhythm_s1.c -o /tmp/a2jh0-host -lm

STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh0/tools/a2jh0_build.sh h2 /tmp/a2jh0-wt-h2 /tmp/a2jh0-out-h2
```

The worktree and the output directory must not already exist. Leave `C2A_KEEP_PPF` unset.

## Limitations

The host result does not show a device load. The linked images disable analysis on purpose and were shredded. H4 was not linked because no supported transfer was found. Historical emulator and Apply counts were not re-run.
