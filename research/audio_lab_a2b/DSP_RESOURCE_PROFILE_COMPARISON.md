# DSP resource profile comparison

Experiments are **config-only** against frozen A1 (`tools/profile_runner.c`). No algorithm edits.

Source: `results/profiles/profile_report.txt` (host x86_64).

| Profile | window | hop | min_hz | max_notes | notes (4 s E2) | host_ms | code path |
|---|---:|---:|---:|---:|---:|---:|---|
| reference_a1_default | auto | auto | 32.7 | 256 | 1 | ~397 | shared |
| low_memory_config | 2048 | 512 | 55 | 64 | 1 | ~227 | shared |
| high_accuracy_config | 4096 | 256 | 32.7 | 256 | 1 | ~1573 | shared |

## Trade-offs

- **Low-memory:** raises `min_hz` to 55 (documents loss of deepest C1–B0 band relative to reference). Faster host time. Scratch bytes reported still 41280 due to compile-time buffers.
- **High-accuracy:** denser hops → ~4× host time on this fixture. Same Thumb code size.
- **Code size:** profiles do not fork binaries; Thumb core remains ~5686 B `-Oz`.

Default production config: unchanged (reference). Device runtime: **UNKNOWN**.
