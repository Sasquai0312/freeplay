# GNI-0 resource-budget comparison

Numbers below are either read from 1.0.2 sources and the published Play+ patch, or taken from preserved Genesis and Audio Lab reports. No 1.0.2 image containing Genesis was linked. Stack use of a port is unmeasured.

## FreePlay 1.0.2 Play+ baseline

| Resource | 1.0.2 observation | Source |
|---|---|---|
| Image end before append | `0x60190a64` | Play+ `target.json` |
| Cave | `0x6018ca40` .. `0x60190a40` (16,384 bytes) | Play+ `target.json` |
| Extension base / ceiling | `0x60190b00`, `CFW_EXT_MAX` 256 KiB | `target.h` |
| Appended blob | 143,516 bytes at `0x60190a64` | `patches/PlayPlus.patch.json` |
| In-image patch sites | 123 sites, 261,862 patched bytes | same patch file |
| Declared proven extension use | space test fills to 140 KB; test image may fill to 160 KB | `target.h`, `target.json` |
| Scratch RAM window | `0x20002700` .. `0x20002800` (256 bytes), `cfw_state` asserted `<= 256` | `target.json`, `slice.h` |
| UI RAM | `CFW_UI_RAM_SIZE` 0x400 at `0x20002300` | `target.h` |
| Pool arena | 64 KiB at the top of the sample pool | `CFW_POOL_ARENA` |
| Stream reserve | 0x130000 bytes (rings, trig starts, table) | `CFW_STREAM_RESERVE` |
| Persistent project state | `mod_save` 2,376 bytes, layout locked by static asserts | `slice.h` |
| Hooks | 107 entries in the Play+ image hook list | `target.json` |
| Fill / Randomize hooks already taken | Fill apply `0x600cf6aa`; Randomize step, text, apply | `target.json` |
| Real-time rule | Audio callback code must be short, and must not touch the filesystem or allocate | `docs/DEVELOPING.md` |

Headroom against the 256 KiB extension ceiling is on the order of 256 KiB minus the 143,516-byte append, about 118 KiB, if the whole append counts against that ceiling. The append starts 0x9c bytes before `CFW_EXT_BASE`, so a link map is required before that subtraction is treated as a free-byte budget. This audit did not produce that map.

## Genesis 0.2h baseline, preserved

From `research/g6d/00_executive_summary.md` on `5fbdddf`:

| Resource | 0.2h production |
|---|---|
| Extension | 61,276 of 65,536; free 4,260; reserve 2,048 |
| Cave | 15,910 of 16,384; free 474 |
| Static CFW RAM | 256 of 256 |
| UI object | 3,208 bytes on the heap |
| Version | `1.3.0-FreePlay0.2h` |

Audio Lab A2I, preserved, linked a 63,468-byte extension against a 63,488-byte working limit on the older Genesis image, with one 1,256-byte Audio Lab heap request. That measurement does not transfer to 1.0.2.

H5A resource note, preserved: frozen H4 extension 62,856, margin 632, cave 454, reserve 2,048. Same older ceiling.

## Comparison

| Topic | Genesis line | FreePlay 1.0.2 | Consequence |
|---|---|---|---|
| Flash ceiling | About 64 KiB extension, nearly full | 256 KiB extension, append about 140 KiB | A port has more flash room than 0.2h, after a real link. The old "hundreds of bytes free" constraint is not the 1.0.2 constraint. |
| Cave | Nearly full on 0.2h | 16 KiB cave still the hook landing area | New hooks must still land in the cave. Fill and Randomize hooks already occupy slots. |
| RAM | 256-byte scratch full; lab state on the heap | Same 256-byte rule; larger state in the pool arena | A Genesis adapter should allocate a small heap or arena object, not grow `cfw_ram`. |
| Pool | Audio Lab read resident PCM | Pool capacity reduced by arena and stream reserve; long samples are partial | Audio Lab's resident-PCM assumption needs a fresh check. |
| Persistence | Genesis state lived in its own UI and apply path | Project extras live in `mod_save` | New saved generator state changes a layout that tests pin at 2,376 bytes. |
| CPU | Generation ran from the Genesis page | Randomize preview runs in the audio interrupt | A Randomize Mutation preview must stay within the interrupt budget. Fill generation runs on the Fill press, outside that comment's audio rule, but still on the UI thread. |

## Reuse that reduces cost

- Use `cfw_sel_each`, stock Fill defaults, stock undo, and stock pad refresh instead of a Genesis apply transaction.
- Read scale and root from `cfw_scale_of` instead of storing a second scale in a lab object.
- Write native chord ids instead of expanding chords into several tracks.
- Keep generator parameters in the page object that already exists (`pages` heap state), not in a 3,208-byte lab.
- Leave USB recording, streaming, and the Slicer to upstream code. Do not carry parallel copies.

## Unmeasured

- Linked size of any Genesis module on the 1.0.2 toolchain.
- Cave bytes remaining after the 107 Play+ hooks.
- Stack high-water mark of Fill, Randomize preview, or a ported generator.
- Hardware CPU margin. Upstream states the virtual device counts instructions, not cycles.
- Exact free extension bytes. The append size is not a substitute for `link.map`.

## Compatibility constraints for a later port

- Play+ stock addresses in 1.0.2 `target.json` replace the 0.2h address set. Genesis hooks from 0.2h must not be copied by address.
- ABI remains Thumb, hard-float Cortex-M7 for the Play+ image.
- `mod_save` growth must keep older project files readable, as upstream already does for retired fields.
- Settings → Controls = Stock must leave stock Fill and Randomize behaviour intact. Extra types should disappear or stay inert when that setting bypasses FreePlay page behaviour. This audit did not execute that setting against Fill.
