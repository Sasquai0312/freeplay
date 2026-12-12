# C2-A WP5: remaining safety gate register

C2 offline baseline adoption **does not close** these independent gates.

| Gate | Status | Origin |
|---|---|---|
| Dirty type-7 widget allocation via display **FLUSH** | **Unresolved** | P1A-R toast redraw |
| Toast as allocation-free diagnostic path | **Rejected** | P1A-R |
| Firmware-backed UI activation (diagnostic) | **NOT_TESTED** | P1A-R |
| Diagnostic packaging | **BLOCKED** | P1A / P1A-R |
| Hardware / device validation | **BLOCKED** | A2I / P0 scope limits |
| Allocator concurrency / empty `_malloc_r` locks | **BLOCKED** for device | A2I |
| Warm-reset / persistence residuals | Open (A2I) | A2I |
| P2 activation | **BLOCKED** | Owner policy |
| A2J implementation | **Not started** | Explicit non-goal |
| Production release / flash from this branch | **Not authorized** | C2-A scope |

Adopted baseline (`c2noj_keep`) preserves production verifier strength and Audio Lab Apply offline coverage; it is not a packaging or hardware clearance.
