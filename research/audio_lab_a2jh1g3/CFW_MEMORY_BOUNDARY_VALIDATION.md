# CFW_MEMORY_BOUNDARY_VALIDATION — A2J-H1G3

Write-trace with PC constrained to stub (`0x6018f950`..`0x6018f96c`):

| Check | Result |
|---|---|
| Stub write count | **256** |
| Address range | `0x20002700`..`0x200027ff` |
| Below `0x20002700` | intact (`0x5A` guard) |
| At/above `0x20002800` | **no stub writes** (stock `.bss` clears `.bss` separately) |
| CFW all zero after stub | **yes** |
| Heap deref/free in stub | **none** |

## Gates HG3-A05 / HG3-A06

**PASS**
