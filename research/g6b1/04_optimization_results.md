# Optimization results

Preferred recovery was 2,048 extension bytes. Stretch was 3,072. The accepted change recovers 380 bytes from the G6B production image (60,784 down to 60,404). The reserve stays 2,048. Free extension is 5,132, so the feature budget is 3,084. The target was not met. The renderers that dominate the extension were not cut, and the chord algorithms were not rewritten to chase the target.

## `param_visible`

Clang 18.1.3 `-Oz`, the same flags as the firmware link, folds the G6B comparisons when `optnone` is absent. The Euclid arm of that function is a literal-pool load:

```
00aa: cmp r1, #0x11
00ac: bhs.n  #0xca
00ae: ldr  r0, [pc, #0x2c]    @ pool + 0xdc
00b0: lsrs r0, r1
00b2: b.n   #0xc4
00c4: and  r0, r0, #1
00c8: bx   lr
```

The word at pool offset `0xdc` is `0x00018380`. Its set bits are 7, 8, 9, 15, and 16: density, pitch min, pitch max, pulses, and rotation. That is the Euclid visibility set. The load is PC-relative. The verifier (`cfw/tools/verify.py`) accepts a pool word that is a known symbol, a data-range address, scratch RAM, a named constant, or a value below `0x10000`. `0x00018380` is none of those. It is below `0x00100000`, so the verifier reports it as an unknown low address. The same rule rejects a `movw`/`movt` pair that builds a value in that window.

Removing density from the Euclid comparison and recompiling puts `0x00018300` in that same pool slot (`0x18380` with bit 7 cleared). That is the second literal G6B recorded. It falls in the same window. The other pool words in the folded function (`0xfffc0003`, `0x03000380`, `0x01000007`) sit at or above `0x00100000` and are not in a mapped window, so this verifier does not flag them. A `movw r0, #0x43f` in the same function is below `0x10000` and is allowed. No blanket exception was added, and no single constant was whitelisted.

`optnone` keeps the comparisons (874 bytes for the function) and links. It is what G6B shipped. Replacing the comparisons with a 6-byte row and a `noinline` bit test avoids the immediate entirely:

```
lsrs r2, r1, #3
and  r1, r1, #7
ldrb r0, [r0, r2]
lsrs r0, r1
and  r0, r0, #1
bx   lr
```

`vis_bit` is 16 bytes, `vis_always` is 6, `vis_lab` is 42. Special cases stay as comparisons: Chords hides `P_VMAX`, interval and repeat show only for Melody Walk, and the fixed chord id shows only for Chords in Fixed mode. A Python cross-check of the old comparisons against the table, for every lab, both melody algorithms, every chord mode, and every parameter index including two past the end, produced 0 mismatches.

The production and diagnostic images both passed the firmware verifier with this form. Emulated end-to-end tests were 43/43 on each image.

## What was not changed

Cave still ends at `0x60190866` (15,910 of 16,384, free 474). No new cave hook. Static `cfw_ram` is still `0x20002700` for 256 bytes. The UI object is still 3,200 bytes (`cid` at offset 3134). `chordprog.c` was not edited. Host `make -C genesis test` and `make -C genesis host-asan` passed on the same sources, which is the golden-output check for the generators.
