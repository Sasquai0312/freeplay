# P1AS-R Evidence Index

## Source / tools

| Path | Role |
|---|---|
| `src/genesis_heap_probe.{c,h}` | Numeric capture |
| `tools/p1asr_inject.py` | G6D-only inject |
| `tools/p1asr_build.sh` | baseline/capture/present builds |
| `tools/p1asr_activation_vdev.py` | Firmware-backed UI activation |
| `tests/test_heap_probe_host.py` | Host model |

## Results

| Path | Role |
|---|---|
| `results/linked_sizes.json` | Machine-readable sizes/hashes |
| `results/{base,cap,pres}/provenance.txt` | Build provenance |
| `results/p1as/provenance.txt` | Frozen P1AS 63484 provenance |
| `results/c2a_keep_hash.txt` | Reconstructed C2-A keep hash |
| `results/activation/` | 14/14 activation JSON/log |
| `results/emu_slice_present.txt` | 43/43 |
| `results/check_code_*.txt` | Production check_code |
| `results/host_probe.txt` | Host probe PASS |
| `results/genesis_emu/` | Seven-lab + scale/seed |

## Reports

Architecture, capture, presentation, activation, heap consistency, resource comparison, linked resources, acceptance matrix, owner procedure, closeout.

## Repro commands

```bash
# Independent present image
P1ASR_KEEP_PPF=1 bash research/audio_lab_p1asr/tools/p1asr_build.sh present <wt> <out>

# Host
python3 research/audio_lab_p1asr/tests/test_heap_probe_host.py

# emu_slice
python3 cfw/tests/emu_slice.py <out>/PlayPlus_FreePlay_01.ppf cfw/targets/playplus-1.3.0/target.json rt1062

# check_code (production verify.py)
python3 research/audio_lab_c2s/tools/c2s_verify_static.py <out> <wt>

# Activation
python3 research/audio_lab_p1asr/tools/p1asr_activation_vdev.py <out>/PlayPlus_FreePlay_01.ppf --out research/audio_lab_p1asr/results/activation

# Genesis suites
bash research/audio_lab_a2f/tools/genesis_emu_regress.sh <ppf> p1asr_pres research/audio_lab_p1asr/results/genesis_emu /tmp/freeplay-g6d
```
