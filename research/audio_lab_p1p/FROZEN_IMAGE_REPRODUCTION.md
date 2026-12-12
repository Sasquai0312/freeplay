# Frozen image reproduction

## What the frozen hash covers

The accepted digest

`d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100`

is the SHA-256 of the **entire Intel HEX container** (`PPF.text`). `PPF.sha256()` is `hashlib.sha256(self.text)`. It covers every HEX record, including data and record checksums, from the first byte of the file to the last.

It is not a hash of the decoded firmware payload. The payload digest is recorded separately in `PACKAGED_PAYLOAD_VERIFICATION.md`.

| Object | Bytes | SHA-256 |
|---|---:|---|
| HEX container (frozen and rebuilt) | 4,270,809 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |
| Decoded payload (all segments concatenated) | 1,505,888 | `851dded86868448064679a26f60b0536f96786cc226e1af5bcd6242d89177c67` |

## Provenance checked before the rebuild

| Item | Required | Observed |
|---|---|---|
| P1AS-F branch | `cursor/audio-lab-p1asf-flush-safety-3a35` | tip `05407efab93686f51e13ae9a761146a62c6e7b52` |
| Immediate git parent of that tip | (not the brief's named parent) | `39fc7ff6ceebc556daa961c9ffb3127fc423a806` |
| Named parent in the brief | `5676bfb0d9e659eba26adbb809ba0aec7008da49` | ancestor: P1AS-R tip. Yes, it is contained in `05407ef` |
| Frozen C2-A | `cf73079b8c874903039c9542d7430ddce1dce9f3` | ancestor, unmodified (`git diff` of `research/audio_lab_c2a` is empty) |
| This branch | `cursor/audio-lab-p1p-diagnostic-package` | created as `cursor/audio-lab-p1p-diagnostic-package-3a35` at `05407ef`. Ancestry unchanged |

### Intended PR base

P1AS-F's closeout names `cursor/audio-lab-a0-feasibility` (`e46de7a442afc7cb4e66a64c8a73ca2c29e9328f`) as its proposed PR base. That commit is an ancestor of `05407ef`. A pull request based there would show the whole diagnostic stack (P1AS-R, P1AS-F, and this packaging work).

The git parent of the P1AS-F tip is `39fc7ff`, on `cursor/audio-lab-p1asf-flush-safety-3a35`. The brief's parent `5676bfb` is the P1AS-R tip, one commit further back, and is also an ancestor.

This phase does not merge and does not retarget ancestry. The review base for the P1P diff alone is `cursor/audio-lab-p1asf-flush-safety-3a35`. The A0 base remains the historical name from the P1AS-F report and is recorded so the discrepancy stays visible.

## Replay of the frozen patch

`research/audio_lab_p1asf/tools/p1asf_memimage.py` rebuilds the container in memory from stock `PlayPlus_v1.3.0.ppf` plus the frozen `PlayPlus_FreePlay_01.patch.json`. It writes no file. It printed the frozen digest and 4,270,809 bytes.

## Clean rebuild

Toolchain: Ubuntu clang 18.1.3, `-Oz`, `thumbv7em-none-eabihf`, `CFW_EXT_CODEGEN=irmerge`, `CFW_SKIP_LLD=1`.

```bash
P1ASR_KEEP_PPF=1 bash research/audio_lab_p1asr/tools/p1asr_build.sh present \
  /tmp/p1p-wt-present /tmp/p1p-out-present
```

Worktree base: G6D tree at `/tmp/freeplay-g6d`, injected from the P1AS-R sources already on `05407ef`. No source edit in this phase.

| Check | Result |
|---|---|
| Build exit | 0 |
| Extension span | 61,436 bytes (`0x60190b00` .. `0x6019fafc`) |
| Feature margin | 2,052 bytes (ceiling 63,488) |
| Executable reserve | 2,048 bytes |
| Report SHA-256 | `a9e1baa1e177449f8dbb345d7cc480b5845fa48a642f67d6fe4fbb2ba822716c` |
| Container SHA-256 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` **MATCH** |
| `tbb`/`tbh` count | 19, same sites as the frozen present image |
| `verify.py` | `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` |
| Stock input | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Rebuild time | 2026-12-12 15:25 Phoenix (MST, UTC−7) (`2026-12-12T22:25:42Z`) |
| Repo head at rebuild | `05407efab93686f51e13ae9a761146a62c6e7b52` |

Byte-identical reconstruction of the hashed container succeeded. The implementation was not modified to obtain the match.

`results/rebuild_provenance.txt` records `no_ppf=1`. That counter is the number of `.ppf` files left in the output directory. `P1ASR_KEEP_PPF=1` skipped the shred, so one container remained.
