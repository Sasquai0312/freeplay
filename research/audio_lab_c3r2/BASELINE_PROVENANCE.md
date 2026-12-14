# C3-R2 baseline provenance

Accepted input: `C3R_RESOURCE_CAPACITY_BLOCKED`.

Preserved decision: `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`.

File-based acquisition stays proposed. A2J-S1, A2J-B, and A2J-C stay unauthorized. P2 stays BLOCKED.

## Frozen commits

| Baseline | Commit |
|---|---|
| Frozen C2-A | `cf73079b8c874903039c9542d7430ddce1dce9f3` |
| A2J-A | `b964341e8635642cece9f521f7dd39a164791278` |
| A2J-F0A | `30e29d7692a154841265f8e688a40e7fb7eccdcd` |
| C3-R parent of this branch | `a8d68cd5d76de5ad507232783caaeb2ceebdf5db` |

Historical A2J-A implementation image SHA-256, reproduced by candidate R0 and then shredded:

`74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c`

R0 report SHA-256, identical to the A2J-A report:

`891ac926cfb0d1818ee80ab72aebf3fcfe797b22c9f824dd5638f19aab704993`

R0 link map SHA-256:

`667c5ba9555ddc44824f8d3ad8e7588e6d7bebaa8214d5a73279ea9162df2f39`

## Recorded resource facts

| Quantity | Bytes |
|---|---:|
| Total extension capacity | 65,536 |
| Maximum permitted extension span | 63,488 |
| Protected reserve | 2,048 |
| A2J-A extension span | 63,284 |
| A2J-A feature margin | 204 |
| Unadopted C3-R `step_keep` span | 63,240 |
| Unadopted `step_keep` margin | 248 |
| C3-R reader sizing-stub object text | 888 |
| Existing Audio Lab session | 1,256 |
| Existing streaming buffer | 1,024 |
| Native `FIL` heap request inside `fw_file_open` | 592 |
| Persistent file-wrapper storage in the measurement model | 112 |

The 888-byte figure is object text from the C3-R stub. It is not the linked cost of a replacement reader. The stub called its format check with a dummy length and filled the data path with a fixed rate. This phase replaced that stub with a link-level model. The stub remains a historical measurement, not a specification.

The `step_keep` candidate has no behavioral regression run. Candidate R1 cites the C3-R result and was not rebuilt. The kept-symbol set is the same condition C3-R already measured on the unchanged acquisition bodies.

## Capacity window

Cave start `0x60190b00`. Permitted end `0x601a0300` (start plus 63,488). The 2,048-byte reserve occupies `0x601a0300` through `0x601a0b00`. No candidate moved either boundary.

Feature margin is `63488 - measured span`. A negative margin means the linked image crosses the permitted end.

## Reproduction

R0 used the A2J-A sources, `c2noj_keep`, `CFW_EXT_CODEGEN=irint`, `-fno-jump-tables`, and `--no-verify`. The container hash matched the historical image. The container was shredded. `no_ppf=0` in `evidence/r0_provenance.txt` is the count of remaining `.ppf` files after shredding.

Production sources under `cfw/` were not edited on this branch. Measurement bodies live in `research/audio_lab_c3r2/src/` and are copied into disposable worktrees.
