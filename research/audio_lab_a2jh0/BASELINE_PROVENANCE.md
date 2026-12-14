# A2J-H0 baseline provenance

Accepted input: `C3R2_REPLACEMENT_CAPACITY_BLOCKED`.

Preserved decision: `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`.

Hybrid adoption is not authorized. A2J-S1, A2J-B, and A2J-C stay unauthorized. P2 stays blocked. No reader or optimization from C3-R2 was adopted.

## Frozen commits

| Baseline | Commit |
|---|---|
| A2J-A implementation | `b964341e8635642cece9f521f7dd39a164791278` |
| A2J-F0A | `30e29d7692a154841265f8e688a40e7fb7eccdcd` |
| C3-R | `a8d68cd5d76de5ad507232783caaeb2ceebdf5db` |
| C3-R2 parent of this branch | `47576ea6a073b4dfc7a786d9dc9edfd651443f38` |

H0, linked in this phase, reproduced the historical A2J-A container and report:

| Artifact | SHA-256 |
|---|---|
| Container, shredded after the digest | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` |
| Report | `891ac926cfb0d1818ee80ab72aebf3fcfe797b22c9f824dd5638f19aab704993` |
| Link map | `667c5ba9555ddc44824f8d3ad8e7588e6d7bebaa8214d5a73279ea9162df2f39` |

The link was recorded at `2026-12-14T02:42:49Z`, which is 7:42 PM America/Phoenix on December 13, 2026.

## Recorded resource facts

| Quantity | Bytes |
|---|---:|
| Maximum permitted extension span | 63,488 |
| Protected reserve | 2,048 |
| A2J-A baseline span | 63,284 |
| Current feature margin | 204 |
| C3-R2 combined acquisition subtraction | 63,128 |
| C3-R2 general RIFF replacement | 63,912 |
| C3-R2 canonical PCM16 replacement | 63,744 |
| Smallest measured on-device replacement shortfall | 256 |

The general reader's production `check_code` in C3-R2 reported two errors, both numeric bounds in literal pools. Those measurement images had no behavioral regression run. This phase does not adopt them.

## Window

Cave start `0x60190b00`. Permitted end `0x601a0300`. Feature margin is `63488 - measured span`. The reserve boundary was not moved.
