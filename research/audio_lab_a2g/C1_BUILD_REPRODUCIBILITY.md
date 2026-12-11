# A2G §5: C1 merged-IR build, frozen and reproduced

**Result: PASS.** Eight builds were made from fresh, isolated worktrees of the frozen G6D commit
`5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c`, with the production `build.py`, `link.py` and `verify.py`.
- Every build verifies: `verify.py` PASS with 43/43 emulated end-to-end tests.
- Each configuration built twice, from two different worktree paths, gives **byte-identical**
  candidate images, extensions and merged objects.

C1 is the research build. C2 was not used, and `verify.py` is unchanged.

## 1. Frozen definition

| Item | Value |
|---|---|
| Base | G6D `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` (image `b2150ceb…9121` with plain codegen) |
| Stock input | `PlayPlus_v1.3.0.ppf`, SHA-256 `535a903d…94876`, 4 098 017 B. Gitignored; never committed |
| C1 patch | `src/patches/c1_build_irmerge.patch`, SHA-256 `500b1c4c…11c53c3`. It adds `CFW_EXT_CODEGEN=irmerge` to `build.py`. Extension sources are compiled to bitcode with the production flags, merged with `llvm-link`, and code is generated once with the same target and flags. No internalization (that would be C2). With the variable unset, the production compile path is unchanged |
| `build.py` | Unpatched `20461e88…883e`; with C1 `38fc3cc8…1e98` |
| `link.py` | `dde307e3…283b` (unchanged from G6D) |
| `verify.py` | `30019d8d…3c5d` (unchanged from G6D) |
| Toolchain | Ubuntu clang/LLVM 18.1.3 (`clang`, `llvm-link`), `CFW_SKIP_LLD=1` (production linker `link.py`), Python 3.12.3, Unicorn 2.1.4, Capstone 5.0.7 |
| Flags | Production `CFLAGS` from `build.py` (`-Oz`, Thumb-2 Cortex-M7 hard-float, `-ffunction-sections -fdata-sections`, …), unchanged |
| Driver | `tools/a2g_build.sh CONFIG CODEGEN WORKDIR OUTDIR [INTEGRATION]` (records provenance) and `tools/artifact_hashes.py` (hashes inputs, intermediates and outputs) |

## 2. Builds

Provenance, artifact hashes and build logs for each build are in `results/builds/<label>/`.

| Label | Configuration | Codegen | Worktree | Extension | vs 2048 B reserve | Candidate SHA-256 | Extension SHA-256 | verify |
|---|---|---|---|---|---|---|---|---|
| F0p | G6D | plain | `/tmp/a2g-wt/F0p` | 61 276 | +2 212 | `b2150ceb…` (= G6D release) | `554a0b49…` | PASS 43/43 |
| F1a | G6D | C1 | `/tmp/a2g-wt/F1a` | 60 840 | +2 648 | `774de1e7…` | `d382d792…` | PASS 43/43 |
| F1b | G6D | C1 | `/tmp/a2g-wt/deep/path/F1b` | 60 840 | +2 648 | `774de1e7…` | `d382d792…` | PASS 43/43 |
| F6p | A2F Audio Lab | plain | `/tmp/a2g-wt/F6p` | 63 896 | **−408** | `567b3091…` | `69fafdd4…` | PASS 43/43 |
| F6a | A2F Audio Lab | C1 | `/tmp/a2g-wt/F6a` | 63 228 | +260 | `aa432e80…` | `ad5b6daa…` | PASS 43/43 |
| F6b | A2F Audio Lab | C1 | `/tmp/a2g-wt/deep/path/F6b` | 63 228 | +260 | `aa432e80…` | `ad5b6daa…` | PASS 43/43 |
| **F6g** | **A2G candidate** | C1 | `/tmp/a2g-wt/F6g` | **63 256** | **+232** | `0aea6919…5e6e` | `51599691…3903` | PASS 43/43 |
| **F6h** | **A2G candidate** | C1 | `/tmp/a2g-wt/deep/path/F6h` | **63 256** | **+232** | `0aea6919…5e6e` | `51599691…3903` | PASS 43/43 |

- **A2F reproduced.** A2F's figures (63 228 B, +260; G6D C1 60 840 B; per-file −408) reproduce
  exactly.
- **Path-independent output.** The two A2G builds from different worktree paths agree in the
  candidate image, the extension, the cave, `rt1062_ext_merged.bc` and `rt1062_ext_merged.o`. Only the
  per-file bitcode differs: each file records its absolute `source_filename` (checked with
  `llvm-dis`). That string is not carried into the merged module or into code.
- **Discarded candidates.** The `.ppf` outputs existed only under `/tmp/a2g-build/` for emulator use
  and were deleted at the end of the phase. None was committed, uploaded or flashed.

## 3. C1 versus per-file codegen

From the link maps, using `research/audio_lab_a2f/tools/map_diff.py`. Outputs are in `results/mapdiff_*.txt`.

| Comparison | Extension | Notes |
|---|---|---|
| G6D: per-file F0p → C1 F1a | 61 276 → 60 840 (**−436 B**) | Cave unchanged (15 910 B) in every build |
| A2F Audio Lab: per-file F6p → C1 F6a | 63 896 → 63 228 (**−668 B**) | Turns the −408 B overrun into +260 B |
| A2F → A2G (both C1): F6a → F6g | 63 228 → 63 256 (**+28 B**) | `genesis_heap_fits` +20 B, `genesis_audio_get` +8 B; nothing else moves |
| G6D C1 → A2G (both C1): F1a → F6g | 60 840 → 63 256 (+2 416 B) | The complete Audio Lab under C1 |

**ABI is preserved.** C1 changes code generation only. The extension's exported entry points, hooks
and patch records are those `verify.py` checks: hooks retargeted, the menu literal, and 43/43
emulated tests. The F1a image passes the complete G6D emulator suites (G5C-2 84/84, scale/seed 44/44;
`results/genesis_emu/`).
