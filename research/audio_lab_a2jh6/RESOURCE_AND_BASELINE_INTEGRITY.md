# Image and resource integrity

H6 rehashed the existing local H4 container, stock input, map and recorded effective files. All matched H5B [S01, S04, S34, S35, S39]. No build was performed. The H4 hash remains `6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524`. The map digest is `be38f47876698d50fe6a4bf06d80b8c0323268d10fa58a7c5ccc5921cee2fb9e`. The accepted environment used Clang/LLVM 18.1.3 and Unicorn 2.1.4. The 45 checked rows cover 39 distinct files, with additional dependencies fixed by the historical build recipe.

| Budget or check | Preserved value | Basis |
|---|---:|---|
| Extension | 62,856 B of 63,488 B | 0x60190b00 through exclusive end 0x601a0088 [S04] |
| Extension feature margin | 632 B | Maximum minus span |
| Protected reserve | 2,048 B | Excluded from feature capacity [S31] |
| Executable cave | 15,930 B used, 454 B left | Separate 16,384 B allowance [S04] |
| CFW RAM | 256 B | 0x20002700–0x200027ff [S26] |
| Session | 84 B payload, 92 B chunk | Checked direct allocation [S11, C14] |
| File wrapper | 112 B | Stack, distinct from the FIL [S17] |
| Native FIL | 592 B payload, 600 B chunk | Stock new and first-fit sizing [V10, S11] |
| GAR1 | 80 B | Separate one-byte EOF probe [S16, S17] |
| Unexpected stock differences | 0 | Completed verifier [S04] |
| TBB / TBH | 0 / 0 | H5B object check [S04] |

H5B recorded 96,932 valid record checksums and 417 decoded functions. The unmodified build's production verifier passed, including 43/43 emulation checks. The separate duplicate lost its session and had an empty log. Its status remains **incomplete**. The authoritative Mod result is 64/64 in seven groups [C03]. Neither suite was repeated in H6.

No budget can be pooled with another. Unused bytes do not demonstrate timing, heap, stack or diagnostic instrumentation headroom [I04].
