# Resource gate matrix

Gates evaluated independently. Resource recovery success requires **R1 and R2 pass for at least one architecture**.

| Gate | Criterion | Arch A (full A1) | Arch C (rhythm) | Arch D (bass) | Arch F (external) |
|---|---|---|---|---|---|
| **R1 Executable placement** | Verified capacity incl. linked overhead + reserves | **FAIL** (5686>2212; link blocked) | **PARTIAL** (924 object <2212; link unmeasured) | **PARTIAL** (1718 object <2212; link unmeasured) | N/A / minimal |
| **R2 Runtime memory** | Verified ownership/lifetime all buffers | **FAIL** (41280 homeless) | **FAIL/OPEN** (80 B plausible, unverified) | **FAIL/OPEN** (2144 B unverified) | Host RAM OK; device transfer U |
| **R3 Target compatibility** | Thumb HF ABI, deps, linked footprint | ABI OK; linked **BLOCKED** | ABI OK; linked **BLOCKED** | ABI OK; linked **BLOCKED** | Host |
| **R4 Musical usefulness** | Host acceptance for supported modes | **PASS** (A1 frozen) | **PASS** clean rhythm F1=1.00 | **PASS** bass fixture; melody weak | **PASS** via A1 |
| **R5 Acquisition** | Native source identity/format/bounds/ownership | SUPPORTED prior; not offline-validated | same | same | Host WAV |
| **R6 Execution** | Coop design + bounded work | Design only; native ctx U | API demonstrated host | API demonstrated host | Host batch OK |
| **R7 Regression** | Genesis + frozen Audio Lab baselines | A2B freeze **PASS**; A1 untouched | same | same | same |

## Aggregate

| Architecture | R1∧R2 | Overall |
|---|---|---|
| A Full A1 | Fail | Blocked |
| B A1 module | Fail (no module) | Unsupported |
| C Compact rhythm | Not both pass | Partial candidate |
| D Compact bass | Not both pass | Partial candidate |
| E Profiles | Not both pass | Partial |
| F External | R2 device transfer open | Fallback only |

**Resource recovery success:** not declared.
