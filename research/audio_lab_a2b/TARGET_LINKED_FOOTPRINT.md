# Target linked footprint

## 1. Individual object footprint (`-Oz`, measured)

| Object | `.text` |
|---|---:|
| al_analyze | 3366 |
| al_pitch | 1040 |
| al_map | 704 |
| al_util | 362 |
| al_source_mem | 214 |
| **Core sum** | **5686** |
| al_sample_source (A2A) | 860 |
| **Core + acquisition adapter** | **6546** |
| thumb_stubs (offline only) | 272 |

Source: `results/thumb_link_sizes.txt`. `.data`/`.bss` 0 on these objects.

## 2. Isolated linked footprint

**BLOCKED** on this host: clang defaults to `ld.lld` for the Thumb triple; `ld.lld` is missing; host `ld.bfd` rejects ARM `--target2`. Status: `results/thumb_link_status.txt`.

Archive of objects written: `results/thumb/al_core_Oz.a` (not an executable image).

## 3. Projected linked (not measured)

| Bundle | Projected text |
|---|---:|
| Core + stubs | ≈5958 |
| Core + sample_source + stubs | ≈6818 |

Projection = object sums. **Not** a Play+ packaging measurement. Real device libm may add more than stub text.

## 4. Incremental vs Genesis tip

G6D tip feature budget **2212 B**. Core 5686 B alone ⇒ **cannot place** as a tip feature without size recovery or a different region strategy.

Incremental CFW rebuild delta: **not measured** (would require `cfw/tools/build.py` with Audio Lab sources added — out of A2B safety: no production integration).

## 5. Projected complete Audio Lab (estimate only)

| Piece | Order |
|---|---|
| DSP core | ~5.7 KiB |
| Acquisition adapter | ~0.9 KiB |
| UI (Genesis-lab class) | large (unknown; Chord/Melody UI already substantial) |
| Strings / tables | hundreds of bytes |

UI not prototyped in A2B. Do not treat estimates as measured.
