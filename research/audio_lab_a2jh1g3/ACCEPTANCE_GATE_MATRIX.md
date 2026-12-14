# ACCEPTANCE_GATE_MATRIX — A2J-H1G3

| Gate | Result | Evidence class |
|---|---|---|
| HG3-A01 baseline | **PASS** | build provenance |
| HG3-A02 defect repro | **PASS** | synthetic |
| HG3-A03 stock BL verified | **PASS** | static |
| HG3-A04 stub implemented | **PASS** | linked disasm |
| HG3-A05 256-byte clear | **PASS** | write trace |
| HG3-A06 no adjacent stub writes | **PASS** | write trace |
| HG3-A07 ABI | **PASS** | instruction trace |
| HG3-A08 CRT once | **PASS** | instruction trace |
| HG3-A09 continuation | **PASS** | instruction trace |
| HG3-A10 clear precedes consumers | **PASS** | synthetic ordering |
| HG3-A11 short-alive invalidated | **PASS** | synthetic |
| HG3-A12 long-alive invalidated | **PASS** | synthetic |
| HG3-A13 cold-start | **PASS** | synthetic boot |
| HG3-A14 ordinary ownership | **PASS** | repeated-check trace |
| HG3-A15 musical | **PARTIAL** | emu_slice PASS; Genesis UI NOT_TESTED |
| HG3-A16 verifier | **PASS** | verify.py |
| HG3-A17 unexpected stock=0 | **PASS** | report |
| HG3-A18 reserve | **PASS** | measurements |
| HG3-A19 blockers preserved | **PASS** | docs |

Stopping condition **A** satisfied for offline acceptance with documented NOT_TESTED UI fixtures.
