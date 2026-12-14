# Acceptance gates

Decision: `A2JH1E_EXECUTION_CONTEXT_PARTIAL`

A quiet trace is not proof that an interrupt cannot allocate.

| Gate | Result | Class | Evidence |
|---|---|---|---|
| HE01 H1D baseline reproduced | PASS | Relink | Container `3840fb65…e25e08cb`, span 62,856 |
| HE02 Margin established | PASS | Link and `check_code` | Margin 632. 0 errors. Reserve 2,048 |
| HE03 Allocator ownership | PASS | Disassembly of the stock image | Locks are `bx lr`. Free and malloc share `0x20039b54` |
| HE04 Contexts classified | PASS | Inventory | Thread mode, audio DMA, SysTick, GPT1, USB, storage. No RTOS |
| HE05 Vector 116 | PARTIAL | Table read plus preserved walk | Handler `0x600b1169`. Indirect `0x600b1182` unpinned. Holder stayed 0 |
| HE06 Vector 128 | PARTIAL | Table read plus preserved walk | Handler `0x600c61c5`. Downstream class layer unresolved |
| HE07 Vector 129 | PARTIAL | Table read plus preserved walk | Handler `0x600c61b1`. Same residual. IRQ enable is not an allocating callback |
| HE08 Inspection concurrency | PARTIAL | Leaf disassembly and the trace | No lock, no observed interleaving, exclusion not shown |
| HE09 Check-to-allocation interval | PASS | Disassembly and HE3 order | `fits` returns, then `0x600aa894`, then `operator new`, then `f_open` |
| HE10 Mutation concurrency | PARTIAL | Lock disassembly | Empty lock. The emulator cannot preempt inside `_malloc_r` |
| HE11 Existing serialization | PASS | The contract note | Main loop only. Locks empty. Audio IRQ mask is IRQ 0 only |
| HE12 Controlled trace | PASS | `evidence/trace.json` | HE1–HE12. IPSR 0 on every hooked entry. USB and storage IRQs were not raised |
| HE13 Alternatives | PASS | Documented, not linked | No local change closes cases B, C, and D together |
| HE14 Allocator unchanged | PASS | Image hash | Same container as A2J-H1D. No lock or `operator new` edit |
| HE15 Blockers preserved | PASS | The blocker list | Including the nonreturning null path |
