# Allocator exposure

**Decision [I10–I14].** The 592-byte preflight materially reduces exposure by avoiding a known-bad admission. It does not serialize the allocator. The stock null branch is demonstrated under controlled failure. An interrupt collision on hardware has not been demonstrated. A01–A06 remain deployment blockers. A07–A08 close only narrowly tested refusal behavior.

## Two different allocation contracts

| Acquisition stage | Established behavior | Boundary |
|---|---|---|
| Session creation | The 84-byte payload needs a 92-byte chunk. A direct checked _malloc_r can return null. The controlled D11 case did not publish a session or open the file. Subsequent acquisition completed [C14]. | This protects the returning case. It does not validate concurrent mutation. |
| Fresh GAR acquisition | genesis_heap_fits(592) checks for one contiguous 600-byte chunk using aligned payload plus eight. It rejects invalid bounds and alignment, limits the walk to 1,024 nodes and excludes possible sbrk growth. In D12/D13 the forced refusal prevented open and FIL allocation, kept the destination intact and allowed retry [S11, C14]. | Conservative refusal can trade availability for safety. A large total free count is insufficient. |
| Stock open | fw_file_open at 0x600aa8d0 calls close on the zeroed wrapper, then new(592) via 0x600aab64. The native open follows allocation. On a returning close the FIL can be freed [V10, V15]. | If new never returns, application failure cleanup cannot run. |

With the boot flag set, an injected null under advancing emulated time reached the self-branch at 0x600ad6a0, bypassing continuation 0x600aa8e6. The frozen-clock poll alone would not establish that result. The observed branch explains a possible unresponsive UI. There is no evidence here of organic exhaustion, hardware reset, or actual physical deadlock [V10, C10].

## Concurrency findings

HE1–HE12 logged IPSR 0 at hooked entries. HE3 traced fits → new → malloc → free on the established UI/main-loop path. The emulator's audio callback is host-scheduled and does not model physical exception entry. No other context has a demonstrated allocating path in this evidence. The stock inventory found no exact allocator edge from audio exception 16. The main-loop USB task stub says nothing conclusive about USB interrupts [C13, S12].

Stock malloc and free share head 0x20039b54. Lock and unlock ultimately execute bx lr. There are three distinct windows [V12, H12].

1. A concurrent mutation could change a link while the inspection walks it. Structural rejection helps only where the changed state looks invalid.
2. The H1E trace returns from fits at 0x6019a90c. It must still enter open, check the null wrapper, reach new and commit a split or unlink. A consumer could take the last eligible chunk before then.
3. Reentry during native list modification could damage metadata even with ample free capacity. An admission check cannot protect this window.

Audio Lab introduces more calls in the existing thread and a live session. Reuse reduces repeated opens. There is no evidence of a new Audio Lab execution context or callback registration [N08, S12]. The active hardware callback population is unknown [U13].

| Vector | Established | Outstanding |
|---|---|---|
| 116, IRQ 100 | GPT1 BLX at 0x600b1182 uses an indirect holder. Holder words remained zero in the cited traces. | Actual armed target and its callees. A conservative call-graph witness is not a resolved path. |
| 128 and 129, IRQ 112/113 | Shared USB dispatch first-level targets identified. IRQ113 enable was observed in a MIDI path. | Later class, endpoint and virtual targets. Enabling an interrupt does not establish execution or allocation. |

The minimum useful physical evidence is trustworthy provenance for active callbacks and allocator entries, including exception number, caller, nesting and timing relative to inspection, allocation and free [I13]. A single non-thread allocator hit would materially change the assessment. A quiet capture only bounds that configuration. Earlier P1B-R heap capacity on another image cannot settle concurrency [O13]. No exhaustion, lock patch or interrupt masking is justified by this record.
