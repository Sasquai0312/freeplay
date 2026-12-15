# A2J-H3 direct and bounce paths

## Static selection (`0x600c04c4`, from A2J-F0A)

| Condition | Path |
|---|---|
| Destination 4-byte aligned **and** card flag `+0x25` clear | **Direct**: controller writes into caller buffer |
| Otherwise | **Bounce**: transfer into 32-byte-aligned buffer inside card object, then `memcpy` (`0x60150a40`) 512 bytes to caller |
| Sector size fields `card+0x2b0` and ops `+0x64` &lt; `0x200` | Fail `0x709` after unlock |
| Count 0 | Lock/unlock, return 0 (no transfer) |

Bounce location (static): `(card + 0x38)` rounded to 32 B, plus `0x20`. Card object base historically `0x20006d28`.

## Reachability during current GAR1 acquisition

| Observation | Evidence |
|---|---|
| Logical destinations include unaligned 1-byte `extra` (`0x2005f43b`) | H3-02 trace |
| Observed `disk_read` destinations were **4-aligned** FS window and `FIL+0x50` | H3-01 |
| Application stack buffers were **not** `disk_read` destinations | H3-01 |
| Therefore direct/bounce applies to **FatFs/FIL/FS buffers**, not to the 80 B stack record | Combine H3 + F0A |
| Which of direct vs bounce would run for `FIL+0x50` depends on card `+0x25` at runtime | **Not measured** (emulator never enters `0x600c04c4`) |

## Copy-back timing (static)

On the bounce path, `memcpy` of 512 bytes into the FatFs destination occurs **after** the host transfer wait returns success for that sector, before the next sector iteration.

## Limitation

H3-11 is **PARTIAL**: logical/arg characterization only. Physical direct/bounce execution remains blocked by the emulator disk hook.
