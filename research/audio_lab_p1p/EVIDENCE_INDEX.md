# Evidence index

Branch: `cursor/audio-lab-p1p-diagnostic-package-3a35`  
Firmware sources: `05407efab93686f51e13ae9a761146a62c6e7b52` (`cursor/audio-lab-p1asf-flush-safety-3a35`). This phase adds documentation only.  
Intended PR base for this diff: `cursor/audio-lab-p1asf-flush-safety-3a35`  
Historical base named by the P1AS-F report: `cursor/audio-lab-a0-feasibility` (`e46de7a442afc7cb4e66a64c8a73ca2c29e9328f`)  
Ancestry was not changed.

## Reports

| File | Contents |
|---|---|
| `P1P_CLOSEOUT.md` | Decisions, interpretation, restrictions |
| `FROZEN_IMAGE_REPRODUCTION.md` | What the hash covers, rebuild command, match |
| `PPF_PACKAGING_REPORT.md` | One candidate, packer checks |
| `PACKAGED_PAYLOAD_VERIFICATION.md` | Decoded payload vs replay |
| `FINAL_OFFLINE_REGRESSION.md` | Verifier, suites, FLUSH, malformed heap |
| `RECOVERY_ARTIFACT_MANIFEST.md` | Stock, 0.2g, diagnostic roles |
| `DIAGNOSTIC_ARTIFACT_MANIFEST.md` | Filename, hashes, delivery limit |
| `OWNER_HARDWARE_TEST_PROTOCOL.md` | Later procedure and test matrix |
| `OWNER_RECOVERY_PROCEDURE.md` | Rollback order |
| `ACCEPTANCE_GATE_MATRIX.md` | PK1–PK12 |

## Machine-readable results

| File | Contents |
|---|---|
| `results/payload_identity.json` | Container and payload hashes |
| `results/rebuild_provenance.txt` | Build head, toolchain, extension, hashes |
| `results/check_code.txt` | `check_code_errors 0` |
| `results/emu_slice.txt` | 43/43 |
| `results/genesis_emu/g5c2.log` | 84/84 |
| `results/genesis_emu/scale.log` | 44/44 |
| `results/activation/activation.json` | 14/14 and the captured line |
| `results/host_probe.txt` | Host probe ok |
| `results/flush/flush_audit.json` | Paint vs dismiss counters |
| `results/flush/console.log` | Audit stdout |
| `results/malformed_and_leave.json` | Undiagnosed leave and `L48N` |
| `results/gates.json` | Gate rollup |

## Commands

```bash
# Frozen in-memory replay (writes nothing)
python3 research/audio_lab_p1asf/tools/p1asf_memimage.py

# Clean rebuild. Keep the container.
P1ASR_KEEP_PPF=1 bash research/audio_lab_p1asr/tools/p1asr_build.sh present \
  /tmp/p1p-wt-present /tmp/p1p-out-present

# Suites against the renamed byte copy
PPF=/tmp/p1p-package/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf
python3 cfw/tests/emu_slice.py "$PPF" cfw/targets/playplus-1.3.0/target.json rt1062
python3 research/audio_lab_p1asr/tools/p1asr_activation_vdev.py "$PPF" \
  --out research/audio_lab_p1p/results/activation --g6d /tmp/freeplay-g6d
python3 /tmp/freeplay-g6d/research/g5c_2/diagnostics/g5c2_interact.py "$PPF"
python3 /tmp/freeplay-g6d/research/g6d/diagnostics/g6d_scale_seed.py "$PPF"
python3 research/audio_lab_p1asf/tools/p1asf_flush_audit.py research/audio_lab_p1p/results/flush
python3 research/audio_lab_p1p/tools/p1p_repeat_malformed.py research/audio_lab_p1p/results
python3 research/audio_lab_p1asr/tests/test_heap_probe_host.py
```

`g5c2_interact.py` and `g6d_scale_seed.py` resolve `link.map` next to the PPF. The working copy directory has that map. `VPLAY_DIR=/tmp/p1asr-vplay`.

## Not in git

| File | Why |
|---|---|
| `PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` | Controlled candidate. Held at `/opt/cursor/artifacts/` and `/tmp/p1p-package/` |
| `PlayPlus_v1.3.0.ppf` | Stock firmware. Already outside this commit |
| `1.3.0-FreePlay0.2g` image | Not on this machine |
