# Euclidean engine provenance

## Source

The validated generator is `gen_rhythm_euclidean` in `genesis/engine/rhythm.c`.

| Item | Value |
|---|---|
| Git blob | `9e27ae5c34cbbd43c9c5abe5b960d2e976ec93ef` |
| Also present at | `genesis-v0.2-alpha1-owner-validated`, `genesis-v0.2-alpha1-optimized-owner-validated` |
| Tree used for `make test` | `cursor/audio-lab-a2jh5a-acceptance-gap-closure-3a35` at `0091111299f2f88efc744ed0d4ae8fe5ed4cf343` |

The Genesis source was read and tested. Those branches and tags were not modified.

## Algorithm kept

Bresenham buckets: add `pulses` each step, and emit a pulse when the bucket reaches `steps`. Zero pulses emits nothing. Pulses equal to steps fills every step. One pulse on 16 steps lands on the last step.

The Genesis comment says the first pulse is index 0. The code does not do that. GNI-1 follows the code.

Genesis then rotates right by `rotate mod n`. GNI-1 fixes rotation at 0, so the firmware copy omits the rotate pass. Host comparison of the firmware function against Genesis at rotate 0: 91520 cases, 0 mismatches. See `logs/host_rotate0.txt`.

`make test` in the Genesis tree passed: genesis, evolution, and evolution session. See `logs/genesis_make_test.txt`.

## What was left behind

The Genesis function also takes ticks-per-step and writes a `gen_rhythm` object. The Lab UI, RNG, and event buffer are not used. The firmware function answers one step at a time and keeps no state between calls.

## Bounds

- Steps must be 1..64.
- Pulses are clamped to the effective target length before placement.
- No heap allocation.
- Static stack: `cfw_euclid_hit` 16 bytes. `euclid_set` and `euclid_run` were inlined. Candidate `cfw_fillx_run` uses 96 bytes, baseline 64 bytes. `euclid_track` uses 56 bytes.
