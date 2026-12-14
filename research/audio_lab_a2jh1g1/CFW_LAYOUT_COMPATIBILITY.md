# Persistent CFW layout compatibility

## Current layout

`struct cfw_state` fills the 256-byte window. `cfw_ram_check` zeros with `cmp.w r4, #0x100` and compares against `CFW_RAM_LAYOUT = 0xcf080100` (version 8, size 256). Literal at `0x6018f94c`.

`target.json` grants only that window. `docs/DEVELOPING.md`: the scratch window is full.

## Handshake storage implication

Even if a stock cleared partner existed, pairing it would need a word inside `cfw_ram` (or reuse of an existing field) to store the published handshake value. Adding a field requires either free space (none established) or reclaiming an existing field with a full consumer audit and a `CFW_RAM_VERSION` bump.

That layout question is **moot for implementation** in this phase: the independently cleared partner was not established.

## Boundaries

Do not enlarge the persistent block past `0x20002800`. Do not shift established fields without assessing every consumer. USB (`struct cfw_usb`, 64 bytes) remains disabled; enabling it would require reclaiming space already counted in the 256-byte budget.
