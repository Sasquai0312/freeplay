# Resource-budget comparison

Verified usable extension space for this release build is `fill_to` 143360 bytes from `0x60190b00`. The 256 KiB limit in `target.h` was not treated as verified usable space.

| Measurement | Baseline | Candidate |
|---|---|---|
| Cave `rt1062.bin` | 13397 / 16384 | 13397 / 16384 |
| Last extension byte | `0x601b3878` | `0x601b3ac0` |
| Extension bytes used | 142712 | 143296 |
| Margin under `fill_to` | 648 | 64 |
| `cfw_ram` window | `0x20002700`, 168-byte state | unchanged |
| `mod_save` | 2376 | unchanged |
| Scratch growth | none | none |
| Output `.ppf` size | 4501710 | 4501710 |
| Source image SHA-256 | `b312b5a8...2edf` | `959ad3af...db3b` |

Candidate growth is 584 bytes of linked extension. The first candidate overflowed `fill_to` at 143392 bytes. The accepted build drops the rotate pass and the 64-byte pattern buffers and fits.

## Stack

From `-fstack-usage` on the Play+ compile flags:

| Function | Baseline | Candidate |
|---|---|---|
| `cfw_fillx_run` | 64 | 96 |
| `euclid_track` | — | 56 |
| `cfw_euclid_hit` | — | 16 |
| `cfw_fillx_text` | 32 | 32 |

`euclid_run` and `euclid_set` were inlined into those frames. No dynamic allocation is used on the Fill path.

## Persistent state

No new project field. `CFW_RAM_VERSION` stays 17. The Euclidean path stores nothing between invocations.
