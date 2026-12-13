# Resource feasibility

Measured baseline, from the A2J-A image, not re-linked here:

| Item | Measured |
|---|---|
| Extension | 63,284 bytes |
| Ceiling | 63,488 bytes |
| Margin | 204 bytes |
| Reserve | 2,048 bytes |
| Session | 1,256 bytes |
| Chunk | 1,264 bytes |
| `tbb` / `tbh` | 0 |
| Verifier | unchanged |

## Estimates, labeled as estimates

| Alternative | Extra RAM | Executable | Capacity recovery first? |
|---|---|---|---|
| A, another tuple check | 0 | Already shipped. It does not see byte edits. | No |
| A, a PCM scan or hash | Unmeasured. A2J-A2 did not compile one. | Unmeasured. A full scan is also the wrong shape: it is an unbounded UI-thread read of an unverified pointer. | Do not recover capacity in order to build a check that fails the lifetime rule. |
| B, stop consulting the pool after `GA_DONE` | 0. `vel[]` is already stored. | Unmeasured. The edit is at two existing checks. A large addition is unlikely. The margin still has to be measured before adoption. | Not indicated by the estimate. Required if the measured patch exceeds 204 bytes. |
| C, retire every `GA_DONE` before consume | 0 | Unmeasured, likely a few stores. | Same rule: measure before adopt. |
| D, no new code | 0 | 0 | No. The demonstrated miss remains. |

A2F already spent the recovery that brought the feature under the ceiling (`c2noj_keep` at 63,056, then A2J-A at 63,284). This phase names no further byte to delete. Removing Genesis features is out of scope. Compiler or linker changes are out of scope.

The 204-byte margin and the missing native revision are different blockers. Fingerprinting was refused on pointer lifetime. The margin did not enter that decision. The empty malloc lock and the SDRAM lifetime are also different blockers. Neither one is fixed by shrinking the binary.
