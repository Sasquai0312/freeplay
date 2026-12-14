# A2J-H1 baseline provenance

Authorization recorded for this phase: `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED`.

That approval is an isolated, nonproduction, offline prototype. It does not authorize production hybrid adoption, a companion application, removal of a Genesis lab, A2J-S1, A2J-B, A2J-C, or P2. P2 stays BLOCKED. `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` is unchanged. The accepted prior decision is `A2JH0_TRANSFER_MECHANISM_BLOCKED`.

No result in this directory authorizes physical execution.

## Frozen revisions

| Baseline | Revision |
|---|---|
| A2J-A implementation | `b964341e8635642cece9f521f7dd39a164791278` |
| A2J-F0A native filesystem research | `30e29d7692a154841265f8e688a40e7fb7eccdcd` |
| C3-R2 | `47576ea6a073b4dfc7a786d9dc9edfd651443f38` |
| A2J-H0 | `f6658d2baf4cf33c6bf24f99d7ea09cd46749705` |
| G6D worktree | `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` |
| This branch at measurement time | `f6658d2baf4cf33c6bf24f99d7ea09cd46749705` |

The prototype sources sit on top of that H0 commit. They do not edit the frozen research documents.

## Reproduced A2J-A image

Command, from `/tmp/a2ja2-repo`:

```
STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh0/tools/a2jh0_build.sh h0 /tmp/a2jh1-wt-h0 /tmp/a2jh1-out-h0
```

Linked at `2026-12-14T03:11:49Z` (8:11 PM America/Phoenix, December 13, 2026). Clang and LLD 18.1.3. Production `verify.py` SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`. Stock container SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`.

| Artifact | Value |
|---|---|
| Span | 63,284 bytes |
| Report SHA-256 | `891ac926cfb0d1818ee80ab72aebf3fcfe797b22c9f824dd5638f19aab704993` |
| Container SHA-256 | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` |
| Link map SHA-256 | `667c5ba9555ddc44824f8d3ad8e7588e6d7bebaa8214d5a73279ea9162df2f39` |
| `tbb` / `tbh` in the merged object | 0 |
| Container after the digest | shredded, `no_ppf=0` |

Those four hashes match the A2J-H0 reproduction of A2J-A. The copy of that provenance is `evidence/h0_repro_provenance.txt`.

## Recorded measurements that this phase did not re-derive

| Quantity | Bytes | Role |
|---|---:|---|
| Maximum permitted extension | 63,488 | Ceiling. Not raised. |
| Protected reserve | 2,048 | Not reduced. |
| A2J-A extension | 63,284 | Reproduced above. |
| H1 analysis subtraction | 61,872 | Prior measurement model. |
| H2 rhythm-record model | 62,232 | Prior model. Margin 1,256 is not a production margin. |
| H3 event-record model | 62,356 | Not used. |
| Hybrid session in the H1 model | 84 | Confirmed again on this image as `movs r0, #0x54`. |
| Candidate rhythm record | 80 | Used. |
| Native file wrapper | 112 | Stack buffer in the loader. |
| Native FIL allocation request | 592 | Observed again under the emulator hook. |
| H2 `check_code` | 0 errors | Prior result. Not a new execution. |
| H2 behavioral suites | NOT_TESTED | Still not a new execution of those suites. |

The H2 measurement image returned before its file calls. This prototype does not. A clean verifier result is not native integration.

## Prototype link

```
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh /tmp/a2jh1-wt-proto /tmp/a2jh1-out-proto
```

Linked at `2026-12-14T03:15:04Z` (8:15 PM America/Phoenix). The container was kept only so the emulator could boot it. It is not a firmware deliverable. Provenance: `evidence/prototype_provenance.txt`.

| Artifact | Value |
|---|---|
| Span | 62,832 bytes |
| Feature margin | 656 bytes (`63488 - 62832`) |
| Report SHA-256 | `00a14d7c43949f401f5ee4ece17bd077129bfa054de7c9eb7c6c55184e26f7c8` |
| Container SHA-256 | `02af177b161c4813e0edb4d7a5816abad207048d3c363b4f9167366dc9f8b6e8` |
| Link map SHA-256 | `6375754f9f03748858a1fb3ec2ff79cc0641d0f679317959e5be5844d9275ee7` |
| `tbb` / `tbh` | 0 |
| Cave | `0x60190b00` through `0x601a0300` |

The span ends at `0x601a0070`, 656 bytes before the existing ceiling. The ceiling was not moved.
