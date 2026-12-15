# A2J-H3 completion-event reachability

## Consumer (verified present on H2A image)

| Site | Address | Role |
|---|---|---|
| Host transfer | `0x600c0f14` | Starts transfer, waits, optional invalidate |
| Completion wait | `0x600c0b94` | Waits with mask `0xf` (then possibly `0xc`), timeout arg `0x7d0` |
| Event sample | `0x600b6764` | Samples bits under short `cpsid i`; may `0x600ad658` yield |
| Event object | `host+0x6c` | Cleared before wait |

Prologue bytes on the H2A PPF image match Thumb push frames at these addresses (reverified this phase).

## Producer

**Not established.** The ISR or other code that sets the host event bits consumed by `0x600c0b94` was not located in A2J-F0A and was not expanded here (bounded research; no unrestricted storage-controller RE).

## Emulator reachability

| Path | Reachable? |
|---|---|
| Emulator `disk_read` HLE at `0x600bbcd0` | Yes — fills buffer, returns 0 |
| Stock body `0x600bbc08` → `0x600c04c4` → `0x600c0f14` wait | **No** — hook bypasses |
| Completion-event timeout (`0x37de` → failure 1) | **No** offline (H3-12 BLOCKED) |
| Forcing undocumented events | Forbidden by authorization |

## Semantics note

An event named “completion” is not, by itself, proof that every DMA write has finished. Static success paths wait for the event and then optionally invalidate / bounce-copy; physical DMA quiescence after the ISR remains an open deployment blocker.
