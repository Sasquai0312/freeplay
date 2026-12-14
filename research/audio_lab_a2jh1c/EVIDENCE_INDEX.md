# Evidence index

| File | What it records |
|---|---|
| `evidence/address_audit.json` | Stock and reproduced bytes at the audited addresses, and the two OOM-flag literals |
| `evidence/disassembly.json` | Capstone listing of the open, close, read, `operator new`, and flag-init ranges |
| `evidence/operator_new_trace.json` | Controlled open, frozen cycle counter, injected 592-byte null. Budget ended in the poll |
| `evidence/operator_new_clocked.json` | Same call with `DWT_CYCCNT` and SysTick advancing. Poll returned to the branch-to-self |
| `evidence/ui_generate_injection.json` | Actual UI: matching Generate does not reopen; tempo-mismatch Generate reaches `0x600ad6a0` |

Tools:

| Tool | Role |
|---|---|
| `tools/trace_alloc.py` | Frozen-clock controlled call |
| `tools/trace_clocked.py` | Clocked controlled call |
| `tools/trace_ui.py` | Button-level Generate |

The container used for the traces was shredded after these files were written. Its SHA-256 is in `BASELINE_PROVENANCE.md`.
