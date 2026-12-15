# A2J-H3 evidence index

## Decision

| Item | Value |
|---|---|
| Primary decision | `A2JH3_STORAGE_LIFETIME_OFFLINE_SUPPORTED` |
| Next action | Preserve physical storage completion + media/FS concurrency blockers; no firmware correction; no hardware test |
| Firmware changed | No |

## Commands

```bash
python3 research/audio_lab_a2jh1g3a/tools/make_matched_snap.py \
  --work /tmp/a2jh3-work \
  --ppf <H2A.ppf> --map <H2A.link.map> \
  --sd-src /tmp/a2jh1f-vplay/sd.img --gar s64.gar --seconds 50

# miss / trail / trunc: --gar none | corrupt trail | corrupt trunc + stage

A2JH3_WORK=/tmp/a2jh3-work python3 research/audio_lab_a2jh3/tools/a2jh3_storage.py
python3 research/audio_lab_a2jh3/tools/a2jh3_storage_resume.py
```

## Artifact hashes (selected)

| Artifact | SHA-256 |
|---|---|
| H2A PPF | `3fe9405180ccee66ad6c38350112c0c4d6f07780322e00bb7ec221f833c2fef3` |
| Valid snap | `588af11f15ebb420abd430aedb6894bbacde5f5597f92ea2e90a9ca486ccaaa9` |
| `s64.gar` | `6c69fcdf0e750c5f7ca6a7c6beeedc8096a2017163d46ff680d81e92b1e3d158` |
| `STORAGE_EXPERIMENT_RESULTS.tsv` | `3d52f16017159ce0bf702dbc40d51eacc2c8651981c2d0aaddda998424dff685` |
| `STORAGE_DESTINATION_TRACE.tsv` | `1cb5ef34acd92a0d719484b42518086256ebbcc5b164667b6356b4143f3b545d` |

## Native addresses (H2A image verified)

| Symbol / path | Address |
|---|---|
| `fw_file_open` / `read` / `close` | `0x600aa8d0` / `0x600aa920` / `0x600aa894` |
| `f_open` / `f_read` / `f_close` | `0x600be558` / `0x600be90c` / `0x600bef04` |
| `disk_read` / body | `0x600bbcd0` / `0x600bbc08` |
| Card read / transfer wrap / host | `0x600c04c4` / `0x600bfa30` / `0x600c0f14` |
| Transfer start / wait / sample | `0x600babb8` / `0x600c0b94` / `0x600b6764` |
| Cache inv / clean | `0x600b74c8` / `0x600b74f4` |
| `genesis_audio_load` / `heap_fits` | `0x6019a8a9` / `0x6019a74d` |
| Inlined open/read/read/close sites | `0x6019a916` / `0x6019a928` / `0x6019a93c` / `0x6019a944` |

## Experiment matrix

See `STORAGE_EXPERIMENT_RESULTS.tsv`: H3-01..09 PASS; H3-10 NOT_TESTED; H3-11 PARTIAL; H3-12 BLOCKED; H3-13 PASS.

## Limitations

- Emulator disk-fill ≠ physical DMA.
- Completion-event producer not located.
- Direct/bounce runtime flag not measured.
- H3-10 alternate sector placement not tested.
- First harness pass double-fired some hooks; resume harness uses replace-only hooks (H3-06+).
