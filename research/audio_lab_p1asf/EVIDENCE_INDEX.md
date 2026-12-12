# P1AS-F evidence index

## Provenance

| Item | Value |
|---|---|
| P1AS-R branch | `cursor/audio-lab-p1asr-independent-diagnostic-3a35` |
| P1AS-R tip | `5676bfb0d9e659eba26adbb809ba0aec7008da49` |
| P1AS | `d43c1e40510bdba7ad2318f25e35f041a1aad3d3` |
| C2-A | `cf73079b8c874903039c9542d7430ddce1dce9f3` (`c2noj_keep`) |
| Present image sha256 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |
| verify.py | `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` |

## Tools

| Path | Role |
|---|---|
| `tools/p1asf_memimage.py` | Reconstruct the frozen image in memory. Refuses to continue if the hash mismatches. Writes no file |
| `tools/p1asf_flush_audit.py` | Comparative scenarios and allocator hooks |

## Results

| Path | Role |
|---|---|
| `results/flush_audit.json` | Per-scenario counts, allocator events, free-list samples |
| `results/compose_followup.json` | Present vs undiagnosed Back: compose / FLUSH / malloc |
| `results/lifecycle_extra.json` | Shrunk-chunk line `n17 f472 L48N` |
| `results/host_probe.txt` | Host heap-probe test |
| `results/genesis_emu/` | G5C-2 and scale/seed logs |

## Reproduce

```bash
python3 research/audio_lab_p1asf/tools/p1asf_memimage.py
# prints sha256 and "no_file_written"

VPLAY_DIR=/tmp/p1asr-vplay \
  python3 research/audio_lab_p1asf/tools/p1asf_flush_audit.py \
  research/audio_lab_p1asf/results

python3 research/audio_lab_p1asr/tests/test_heap_probe_host.py
```

emu_slice uses the worktree target so the expected version string matches the image:

```bash
# after install_hook(), argv ppf path ending in MEMIMAGE
# target: the P1AS-R present worktree target.json
# link.map directory: /tmp/p1asr-out-pres
```

No `.ppf` is created. Existing historical hashes are provenance only.
