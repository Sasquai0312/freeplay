# P1A §19: offline diagnostic results

## Host model (`tests/test_heap_probe_host.py`)

| Case | Result |
|---|---|
| One large free chunk | PASS — fits Y |
| Chunk too small | PASS — fits N |
| Signed size ≥ 2³¹ | PASS — META |
| Pointer below arena | PASS — META |
| Empty free list | PASS — count 0, fits N |

## Firmware-backed build

| Item | Result |
|---|---|
| `p1a_build_elf.sh` | exit 0 |
| Probe linked | yes (`genesis_heap_probe.c` in artifacts) |
| `.bss` static | removed (link error fixed) |
| PPF | moved to `FORBIDDEN_PPF/` — not for flash |
| Extension | 61 416 B |

## Emulator UI activation

NOT_TESTED in this closeout slice (Shift+Top path compiled in; full unicorn UI drive deferred). Probe logic covered by host model + successful link.

## Destructive exhaustion

Not performed (§25).
