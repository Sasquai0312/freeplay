# Offline integration results

## Harness

`tests/test_a2b_harness.c` + `make test`:

Native-compatible `al_sample_view` → sequential reads → frozen `al_analyze` → `al_map_to_genesis` → diagnostics.

| Check | Result |
|---|---|
| `>> 15` window math | Pass |
| Mock A4 → MIDI 69 | Pass |
| Quantized map | Pass |
| Apply / pattern write | Not invoked |
| Firmware-backed PCM | Not available |
| Target-linked execution | Not available |

Classification: **host mock offline integration**. Deterministic on host.

## Regressions

Frozen A1/A2A/Genesis host tests pass. Emulator vdev suites: **skipped** (PPF/unicorn). No production CFW changes.
