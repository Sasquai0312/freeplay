# Startup and initialization order

Observed on the unchanged hybrid image in the emulator. Ordering is from instruction traces and the A2H/A2I model, reconciled with this phase's first-write logs.

## Established order

1. **Reset / process start.** A new emulator process maps the image. This is a cold start of the process, not a hardware warm reset.
2. **Stock memory init.** `.data` load and `.bss` clear. `fw_millis` at `0x200064c8` is first written to 0 at PC `0x60030392` (`vp.ms≈1`). Heap heads in `.bss` (`0x20039b54`, `0x20039b58`, `0x2003b198`) are cleared with the rest of `.bss`.
3. **`cfw_ram` is not cleared by stock init.** It lives at `0x20002700` in the gap outside stock `.data`/`.bss`.
4. **Native allocator ready.** After `.bss` clear, `_malloc_r` / `operator new` see an empty free list.
5. **Extension check.** First `cfw_ram_check` from the main-loop / input path at about `vp.ms` 1951–1962.
   - Detect path: PC `0x6018f932` zeros the block, then stamps `layout`.
   - Miss path: PC `0x6018f93e` stamps `alive_ms` only.
6. **Pages / Genesis.** After a successful check, `pages_get` may allocate (`PG_MAGIC`) into `cfw_ram.pages`. Genesis UI allocates on first open (`GN_MAGIC`). Audio session allocates on first Audio Lab use (`GA_MAGIC`, 84 bytes).
7. **Main loop continues.** `cfw_app_update` calls `cfw_ram_check` every pass.
8. **Earliest Genesis interaction.** Menu → Genesis after the first check. Interrupt-side `mod_live` stays false until a check of this boot has stamped `alive_ms` and `fw_millis >= alive_ms`.

## Interval of concern

After warm reset (synthetic model):

- Allocator `.bss` is empty.
- `cfw_ram` may still hold `layout`, `alive_ms`, and `pages` from the previous run.
- Until `cfw_ram_check` runs, those pointers are stale relative to the new allocator lifetime.
- If the check **detects**, owners are zeroed before Genesis use.
- If the check **misses** (previous `alive_ms` below the new first-check time), owners are not zeroed by the check. A later `pages_get` may overwrite `cfw_ram.pages` with a new allocation without freeing whatever the old pointer named.

## What is not the same evidence

| Kind | Meaning here |
|---|---|
| Cold boot with newly initialized emulator memory | HG1 / HG12. Process RAM starts clean aside from the loaded image |
| Synthetic warm reset retaining `cfw_ram` | HG2–HG6, HG8, HG11. Established A2H model |
| Native firmware restart via AIRCR | Not available. AUTH BLOCKED |
| Emulator process restart | Cold start. Does not retain gap RAM unless the harness seeds it |
| Leave tick without reset | HG9. Retires snapshot/preview; does not free session; does not clear `cfw_ram` |
