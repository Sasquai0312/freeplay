# Secondary caller disassembly

Subject: the direct call at `0x60102b32` in stock Play+ 1.3.0 (`535a903d…`). Bytes `ca f7 b3 fa` are the Thumb `bl #0x600cd09c`. The other direct call to that same project init is `0x600d3186`, the Open path already executed in A2J-H1F. A scan of `0x60030000..0x60190000` finds no third direct `bl` to `0x600cd09c`.

## Containing function

| Item | Value |
|---|---|
| Entry | `0x60102b10` (`push {r4, lr}`) |
| Call under test | `0x60102b32` `bl #0x600cd09c` |
| Last instruction | `0x60102b46` `b.w #0x600d9854` |
| Literal | `0x60102b4c` = `0x60078fe0`, the string `Saving project` |
| Next function | `0x60102b50` |

```
0x60102b10  push {r4, lr}
0x60102b12  mov r4, r0
0x60102b14  ldr r1, [pc, #0x34]          ; "Saving project"
0x60102b16  bl #0x60102a14
0x60102b1a  movs r1, #1
0x60102b1c  ldr.w r0, [r4, #0xa4]
0x60102b20  bl #0x600db1ac
0x60102b24  movs r1, #0
0x60102b26  ldr.w r0, [r4, #0xa8]
0x60102b2a  bl #0x600ecb90               ; byte [r0 + 0x1b8] = 0
0x60102b2e  ldr.w r0, [r4, #0x9c]        ; project pointer
0x60102b32  bl #0x600cd09c
0x60102b36  ldr.w r0, [r4, #0xa8]
0x60102b3a  movs r1, #1
0x60102b3c  bl #0x600ecb90               ; byte [r0 + 0x1b8] = 1
0x60102b40  ldr r0, [r4, #0x20]
0x60102b42  pop.w {r4, lr}
0x60102b46  b.w #0x600d9854
```

Calling convention is AAPCS. `r0` is the object pointer. The function overwrites `r1` before any use. It tail-calls `0x600d9854` and does not return the project-init result to its caller.

`0x600ecb90` is `strb.w r1, [r0, #0x1b8]; bx lr`. `0x60102a14` does not read the `r1` string it is passed. The string still identifies this function: by the time execution reached `0x600cd09c` from this call, the screen text included `Saving project`.

## What project init does here

`0x600cd09c` begins `movs r1, #1` and keeps the incoming `r0`. The caller's `r1` is not the init flag. The callee clears the byte at `project + 0x1ec` and calls `0x600cce38`. That is the same init the Open path uses. In the executed save, `r0` at `0x600cd09c` was `0x2001cc08`, the live project object, and the link register was `0x60102b36`, the instruction after this `bl`.

## Direct callers

A `bl` scan of the same window finds exactly two callers of `0x60102b10`. No aligned word in that window holds `0x60102b10` or `0x60102b11`. This function is not installed as a function pointer, an interrupt handler, or a USB/timer callback.

### File > Save Project

`0x600e6b80` is inside `0x600e6b24`. The only reference to that entry is the thumb pointer `0x600e6b25` at `0x600ea0bc`, beside the string `Save Project` (`0x6007faf8`). Neighboring slots are New Project (`0x600ea0a4`), Open Project (`0x600ea0b0`), and Save Project As (`0x600ea0c8`).

`0x600e6b24` calls `0x600ccb54` on the project pointer. That helper formats `%s/%s/%s` from `project + 0xe4`, `project + 0x2c`, and the literal `settings` (`0x6007828c`), then returns the inverted result of virtual call `vtable + 4`. The observed format result was `//Project/settings` (`project + 0xe4` is `/`, `project + 0x2c` is `Project`).

| `0x600ccb54` result | Dirty byte `project + 0x1ec` | Branch |
|---|---|---|
| Nonzero | ignored | `0x600e6b4e`. Does not call `0x60102b10`. Opens the save list |
| Zero | zero | tail `0x600e6a1c`. Does not call `0x60102b10` |
| Zero | nonzero | `0x600e6b7c` loads `[[callback] + 0x14]` and calls `0x60102b10`, then tails to `0x600e6a1c` |

The executed save took the third row. Link register at `0x60102b10` was `0x600e6b84`.

### Save-question callback

`0x60105a68` is inside `0x601059c4`. The thumb pointer `0x601059c5` is stored at `0x600861b8`, immediately after `Do you want to save` (`0x6008611c`) and `the current project?` (`0x60086130`). There is no direct `bl` to `0x601059c4`.

On entry, `r1 == 0` leads to the same pair of tests: `0x600ccb54` on the project pointer at `[context + 0x9c]`, then the dirty byte. Both pass only at `0x60105a68`, which calls `0x60102b10`. `r1 == 3` does not. This callback was not entered in the trace.

## Sibling that is not this call

`0x60102aac` loads `Creating new project` (`0x60085d78`) and calls `0x600cd460`. The only direct `bl` to `0x600cd460` is `0x60102ad2`. New Project's menu slot points at `0x600e6da0`, which reaches that sibling. It does not reach `0x60102b32`.

## Workflow

The containing function is the body of File > Save Project, and of the Yes path on the save question, and only when the formatted settings file is present and the project dirty byte is set. That is native UI dispatch for saving the current project. It is not cold boot, warm reset, project creation, or the Open Project loader.
