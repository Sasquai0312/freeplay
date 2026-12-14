# STARTUP_STUB_DISASSEMBLY — A2J-H1G3

Linked evidence (not source intent):

```
0x6018f950  0020        movs r0, #0
0x6018f952  0549        ldr r1, [pc, #0x14]   ; cfw_ram
0x6018f954  0022        movs r2, #0
0x6018f956  b2f5807f    cmp.w r2, #0x100
0x6018f95a  02d0        beq #0x6018f962
0x6018f95c  8854        strb r0, [r1, r2]
0x6018f95e  0132        adds r2, #1
0x6018f960  f9e7        b #0x6018f956
0x6018f962  c0f7dbbf    b.w #0x6015091c       ; tail to __libc_init_array
```

- Thumb encoding confirmed.
- Exact 256-byte clear (`cmp` against `0x100`).
- **Tail** `b.w` preserves Reset_Handler LR (`0x600303a4`).
- Section size `0x1c` (28 bytes) per `link.map`.

## Gate HG3-A04

**PASS**
