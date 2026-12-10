# Runtime memory map

## Verified regions

| Region | Address / size | Owner | Notes |
|---|---|---|---|
| `cfw_ram` | `0x20002700`, 256 B | FreePlay | Full; magic/boot-scoped |
| `fw_audio_out` | `0x2000281c`, stereo DMA | Stock audio | **Forbidden** as PCM source |
| Sample pool PCM | Stock heap | Stock importer | Read-only for Audio Lab |
| Genesis UI object | ~3208 B heap | Genesis | G6D measured |
| Apply snapshot | ~528 B stack | Adapter | G5/G6 notes |

## Candidate scratch strategies

| ID | Strategy | Verdict |
|---|---|---|
| A | Caller-provided scratch (A1 API) | **SUPPORTED** as API; needs a real caller buffer on device |
| B | Dedicated static in CFW RAM | **UNSUPPORTED** — 256 B full, ≪ 41 KiB |
| C | Temporary native allocation | **UNKNOWN** — no verified FreePlay malloc API for this size |
| D | Reuse Genesis working memory | **UNSUPPORTED** without exclusive ownership proof |

**Reject** undocumented “empty” emulator gaps as allocation targets (A2B safety).

## Peak concurrent (host reference engine)

Scratch 41 280 + notes ≤256×~32 + map events 12×N + stack (UNKNOWN on device). Sample PCM remains in pool (not copied wholesale).

## Sample pool interaction

Pool buffers may be large; analysis must stream via sequential reads. Lifetime: re-resolve after import; generation check in A2A adapter.
