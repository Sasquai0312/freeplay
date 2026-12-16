# Linked Mod output

**Inlined. No independently callable cfw_lfo_out survives.** The G6D effective mod.c SHA-256 is 1d867c2983bdc76c6906651cd75d0f9e292ede2f32d478d186510953c23b34c3. Its public s32 getter at line 168 returns m->out[l] only for valid peek() and l < 2, otherwise zero. The sole firmware call at lfoui.c:635 uses the selected LFO while drawing Matrix cells.

The separate mod and lfoui bitcodes define and reference the function. llvm-link retains the definition. irint internalization and globaldce leave it local in internal.bc. After optimized code generation the merged ELF relocatable has zero named symbols, sections or relocations for it. No clone appears in the final map. The Python linker consumes ELF objects and emits a map and patched image. There is no separate final executable ELF. See linked.txt for LLVM checks and Thumb disassembly from the hash-checked PPF.

| Frozen instruction address | Evidence |
|---|---|
| 0x60196d44 | Inside cfw_lfo_render, BL peek at 0x60194758. The next checks reject unsigned r4 > 1 or a null owner. |
| 0x60196d56 | Add 4 × index to m. At 0x60196d5a, d0f89001 loads the raw word at offset 0x190. At 0x60196d5e, 0112 shifts it arithmetically by eight before depth scaling. |
| 0x6019474c | cfw_mod_save_data calls the same peek and conditionally adds four. peek calls cfw_pages_mod(0), dereferences the slot and checks MOD1. |
| 0x60195276 / 0x60194b12 | Main tick and audio block paths call lfo_advance. The former advances after elapsed time >20 ms and clamps intervals of 1000 ms or more to zero. |
| 0x60194dec / 0x60194df0 | BL cfw_lfo_eval followed by c4f89001 storing r0 at [r4 + 0x190]. The two loop bases are m and m+4. |
| 0x6018f97a / 0x6018f9ca | Reader and note wrappers tail-branch to cfw_mod_block and cfw_mod_note. |

The bounds check, owner lookup and indexed read are inside a live caller with its own register context. Its internal addresses are observation points only. No callable alias or alternate build was used.
