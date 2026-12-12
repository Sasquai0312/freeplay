# C2-R: independent jump-table validation (`cfw_lfo_input` TBB)

Evidence scope: **S** (static reconstruction of A2F F1int from retained `PlayPlus_FreePlay_01.patch.json`). Transient PPF was shredded after analysis.

## Table

| Field | Value |
|---|---|
| `tbb` address | `0x601959e6` |
| Table base `t0` | `0x601959ea` (= instr+4) |
| Index | `sl`, constrained by `cmp.w sl, #4` / `bhi` → domain `{0,1,2,3,4}` |
| Entry width | 1 byte (`tbb`) |
| Bytes | `04 a7 03 03 86` |

## Targets (`t0 + 2 * entry[i]`)

| i | entry | target | In ext region | Thumb-aligned | First instruction |
|---|---|---|---|---|---|
| 0 | `0x04` | `0x601959f2` | yes | yes | `movs r0, #0x14` |
| 1 | `0xa7` | `0x60195b38` | yes | yes | `ldr r1, [sp, #0x64]` |
| 2 | `0x03` | `0x601959f0` | yes | yes | `b #0x601959c4` |
| 3 | `0x03` | `0x601959f0` | yes | yes | `b #0x601959c4` |
| 4 | `0x86` | `0x60195af6` | yes | yes | `ldrb.w r0, [fp, #4]` |

Ext span on F1int: `0x60190b00..0x6019f438`. All five targets decode as Thumb instructions inside that span.

## Control-flow / ABI notes

- Preceding `bhi` fail-closes out-of-range indices before the table is consulted.
- Duplicate targets for indices 2 and 3 are intentional early-outs.
- No evidence of PC-relative table relocation errors in the linked image.
- Executable permissions follow the extension region model used by all FreePlay builds.

## Verdict

For this site: **table is structurally well-formed and bounds-checked**. Production verifier rejection is explained by the `cmp` vs `cmp.w` tracking gap (`C2_FAILURE_ANALYSIS.md`). This is **not** a general whitelist of computed jumps.

## C2-R label

**VERIFIER_LIMITATION** (not unsafe codegen) for the F1int `0x601959e6` site.
