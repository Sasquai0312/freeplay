# Explicit 592-byte heap preflight (H5-D12/D13)

| Item | Value |
|---|---|
| Symbol | `genesis_heap_fits` `@ 0x6019a74d` |
| Call/return site | load path / `0x6019a90c` |
| Payload | 592 (`0x250`); chunk req 600 |
| Injection | force return 0 when r0==592 |

Results: injected hit; phase CANCELLED; native open count 0; no FIL `0x250` alloc; dest unchanged; subsequent Generate+Apply after disarm. Evidence: `evidence/D12.json`, `D12_recover.json`.
