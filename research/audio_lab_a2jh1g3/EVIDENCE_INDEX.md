# EVIDENCE_INDEX — A2J-H1G3

## Decision

`A2JH1G3_STARTUP_OWNERSHIP_CORRECTION_OFFLINE_VALIDATED`

## Key artifacts

| Artifact | SHA-256 / note |
|---|---|
| Unchanged baseline PPF | `3840fb65d8532c4ae0740f0d2310cd7480b196f4bd584c5979b0e758e25e08cb` |
| Corrected PPF (nonflashable) | `23637235314dbb9afc3a85c0ed563961c8a69c64fd64abe23f6f7076981f6766` |
| `cfw_reset_init` | `0x6018f950`, size 28 |
| Patch site | `0x600303a0` → stub |

## Local evidence files

- `evidence/baseline_defect.json`
- `evidence/validation.json` / `validation_summary.json`
- `evidence/ordinary_checks.json`
- `evidence/artifact_hashes.json`
- `STARTUP_EXECUTION_TRACE.tsv`
- `RESET_REGRESSION_RESULTS.tsv`

## Build

```bash
C2A_KEEP_PPF=1 bash research/audio_lab_a2jh1g3/tools/a2jh1g3_build.sh /tmp/a2jh1g3-corr-wt /tmp/a2jh1g3-corr
python3 research/audio_lab_a2jh1g3/tools/a2jh1g3_validate.py
```

## Limitations

- Synthetic warm-reset ≠ physical validation.
- Genesis UI / G5C-2 harnesses NOT_TESTED (fixture/snap faults).
- Verifier static analysis is slow (~14 min) but PASS.
