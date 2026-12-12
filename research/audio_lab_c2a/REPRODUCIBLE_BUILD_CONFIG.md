# C2-A WP4: reproducible development baseline (selected: **c2noj_keep**)

## Compiler / linker configuration

| Item | Setting |
|---|---|
| Codegen | `CFW_EXT_CODEGEN=irint` (A2F IR merge + internalize + globaldce) |
| Jump tables | **Global** `CFW_EXT_CFLAGS=-fno-jump-tables` (C→bitcode **and** final IR→object) |
| Selective globs | **Not used** |
| `gc_keep` audio symbols | **Yes** — `genesis_audio_{begin,step,cancel,get,source_matches}` (sole delta vs c2noj) |
| Production verifier | Unchanged `cfw/tools/verify.py` sha `30019d8d…` |
| Experimental `cmp.w` | **Not** introduced |
| Toolchain | Ubuntu Clang **18.1.3** (1ubuntu1) |
| Stock input | PlayPlus 1.3.0 ppf sha `535a903d…` |
| Cave / limit | Ext start `0x60190b00`; ceiling **63 488 B**; reserve **2 048 B** kept |

## Build command

```bash
C2A_KEEP_PPF=1 bash research/audio_lab_c2a/tools/c2a_build.sh c2noj_keep /tmp/c2a-wt-keep /tmp/c2a-out-keep
```

C1 reference (preserved):

```bash
C2A_KEEP_PPF=1 bash research/audio_lab_c2a/tools/c2a_build.sh c1 /tmp/c2a-wt-c1 /tmp/c2a-out-c1
```

Capacity probe (not adopted):

```bash
C2A_KEEP_PPF=1 bash research/audio_lab_c2a/tools/c2a_build.sh c2noj /tmp/c2a-wt-c2noj /tmp/c2a-out-c2noj
```

## Expected artifacts (clean rebuild, C2-A)

| Mode | Ext B | Margin | tbb | ppf sha256 |
|---|---|---|---|---|
| **c2noj_keep (baseline)** | **63 056** | **+432** | **0** | `4485aa14846ca020181290f01e0e5e18a3cb4b4ade790a75e64f78da09fb70e0` |
| c2noj (not selected) | 62 984 | +504 | 0 | `85611cd2f8957061074d7e1beeec8fe1059b56839b1d101b5d71bc518de7065e` |
| C1 reference | 63 468 | +20 | 19 | `6caa65a6c925fc6e0b1a2dfe012c7dff599681ccfff680e270ced7fa3adb9fce` |

C2-A clean rebuilds matched C2-S digests byte-for-byte.

## Performance / stack uncertainties

- Jump-table lowering → compare/branch chains; cycle cost **not** quantified.
- Stack frame growth in formerly table-driven functions **not** measured beyond linked size.
- No claim of runtime cycle equivalence vs C1 from static inspection alone.
