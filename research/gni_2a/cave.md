# Cave utilization

The cave is `0x6018ca40..0x60190a40`, 16384 bytes, stock fill `0x00`. The GNI-1 candidate uses 13397 bytes and ends at `0x6018fe95`. 2987 bytes remain, from `0x6018fe95` to `0x60190a40`.

## Occupied cave

The cave holds the hook targets and the code those hooks need in the stock range. The build refuses a hook whose target is missing. The version string sits in the cave. Internal alignment padding is 35 bytes. The last cave symbol is `shape_at` at `0x6018fe90`.

Existing hooks were not moved. Target compatibility depends on those hook words staying on cave entries.

## Can generator code live in the cave

The free tail is executable flash in the stock image. It is present even if an updater drops the appended extension. A `BL` from the cave to the extension, or from the extension back to the cave, is inside the ±16 MiB Thumb range.

2987 bytes is smaller than the conservative Genesis forecast in `forecast.md`. The free tail can hold a small adapter or a shared helper. It cannot hold the remaining generators.

Cave code and extension code have different presence rules. Extension calls are gated by `cfw_ext_ok`. A generator placed only in the cave would still run if the extension were missing, unless the caller kept the existing extension check. Any cave placement has to preserve that fallback.

## Redistribution

Moving existing extension code into the 2987-byte cave tail would free extension space only up to that tail. The candidate extension margin is 64 bytes, so the combined cave-and-extension remainder under the current ceilings is 3051 bytes. That is still below the forecast.

The font pools are a separate already-freed region. They are mapped in `memory_map.md`. They are not cave space. Placing new generator objects there is a later layout change and is not qualified here.

No hook, cave start, or cave limit was changed.
