# Diagnostic vs Frozen C2-A Audio Lab Resource Comparison

## Images compared

| Image | Config | Ext B | Margin | Notes |
|---|---|---|---|---|
| Independent diagnostic baseline | G6D + C1 irmerge | 60840 | +2648 | No Audio Lab |
| Independent capture+present | + probe + text_f | 61436 | +2052 | This phase candidate |
| Frozen C2-A Audio Lab | c2noj_keep irint + no-jump-tables + gc_keep | 63056 | +432 | Unmodified |
| P1AS on C2-A (capture only) | C2-A + probe | 63484 | +4 | Frozen presentation-partial |

Hashes: C2-A keep `4485aa14…` MATCH reconstructed; P1AS diag `d1d0c30e…` MATCH reconstructed.

## Difference accounting

| Factor | Measurable? | Boundable? | Notes |
|---|---|---|---|
| Extension code size | Yes | Yes | Table above |
| Genesis UI object size | Yes | Yes | Diagnostic 3244 B vs G6D 3208; C2-A/P1AS larger with Audio Lab trailers |
| Persistent native allocations at Genesis open | Partially | Partially | Prior G6 lineage: ~3200 B Genesis object; Audio Lab adds session alloc when entered |
| Audio Lab session allocation (1264 need) | Prior phases | Prior | Not present in diagnostic image |
| Allocator metadata / free-list shape | Snapshot only | No exact | Diagnostic snapshot ≠ Audio Lab heap |
| Stack usage of probe | Bounded | Yes | Locals only; no VLAs |
| Compiler configuration | Yes | Yes | C1 irmerge vs C2 irint/`-fno-jump-tables` — different codegen; sizes not subtractable as like-for-like |
| Initialization behavior | Partially | Partially | Diagnostic never constructs Audio Lab engine |
| BSS / static data in extension | Yes | Yes | No extension BSS for probe; line on stack |

## Forbidden inferences

- Do **not** treat diagnostic free bytes as exact Audio Lab free bytes.
- Do **not** claim `(diagnostic_largest - 1264)` proves safe Audio Lab allocation.
- Device allocation gate and P2 remain **BLOCKED**.
