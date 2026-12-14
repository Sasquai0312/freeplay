# Persistent owner validation

Correction not linked. Validation is limited to defect reproduction.

| Requirement | Status |
|---|---|
| Prior-lifetime owner roots invalidated before use | **Fail on early miss** (reproduced). Detect path still clears |
| No prior-lifetime heap object freed | Holds for both paths (no CFW deallocator) |
| Valid current owner not unnecessarily abandoned | Not re-tested; no correction that could abandon |
| New boot can establish fresh ownership | Holds on detect and on cold start (A2J-H1G) |
| No stale preview eligible for Apply | Not demonstrated for early miss through a live Lab after the process boundary |

Address match is not ownership. Magic alone is not ownership. The early miss leaves a pages root that is not cleared by `cfw_ram_check` while the allocator lifetime is new.
