# Corrective proposal (not implemented)

## Exact defect

`cfw_ram_check` fails to clear `cfw_ram` when `layout == CFW_RAM_LAYOUT` and `fw_millis >= alive_ms`, even though a warm reset has rebuilt the stock `.bss` allocator. That happens whenever the previous `alive_ms` is below the new first-check time (observed near 1951–1962 ms virtual). Owner pointers such as `cfw_ram.pages` then name objects from a prior allocator lifetime.

Reproduced on the hybrid image: long-alive seed → layout/pages zeroed at `0x6018f932`; short-alive seed → alive stamped at `0x6018f93e` with no layout zero.

## Smallest justified correction

Reuse the existing zeroing path in `cfw_ram_check`. Add a handshake with memory that stock reset already clears, instead of a speculative global reset hook.

Proposed shape (implementation unauthorized here):

1. Pick a stock `.bss` location that startup clears at `0x60030392` (or an equivalent cleared stock word CFW may legally reference).
2. On each check, if `layout == CFW_RAM_LAYOUT` but the stock word does not match a value previously paired into `cfw_ram`, treat as reset: run the existing zero loop, stamp `layout`, pair the stock word, then stamp `alive_ms`.
3. Keep the existing `now < alive_ms` path for wrap and long-alive warm reset.

This reuses the present retirement of CFW owners (zero `cfw_ram`, abandon heap objects) without adding a deallocator and without a new acquisition architecture.

## Required boundary

Owners in `cfw_ram` (at least `pages` and any other heap roots in the block) must be invalid before any CFW path dereferences them after a reset that rebuilt the allocator.

## State requiring invalidation

Entire `cfw_ram` block on reset detect, as today. No change to leave-tick preview retirement. Recovery policy remains separate and is not silently cleared by this proposal unless the owner later defines that policy.

## Ownership and allocator

No allocator patch. No free of orphaned objects in this proposal (same orphan-on-zero model as today). Margin must absorb only the handshake compares/stores.

## Estimated executable cost

On the order of a few compares and one or two word stores beyond the current check — expected well under the 632-byte feature margin if a usable stock cleared word is available. Exact byte cost requires a measured link after an authorized implementation pass.

## Required regression tests

- Long-alive synthetic warm reset still detects and zeros pages.
- Short-alive synthetic warm reset detects via the handshake and zeros pages.
- Cold boot still allocates pages/session once and Generates.
- Leave tick still retires preview without freeing the session.
- `mod_live` still stays inactive until a check of this boot.
- Span ≤ 63,488; reserve 2,048 untouched.

## Not proposed

- Global reset hook beyond `cfw_ram_check`.
- Allocator lock fill.
- Interrupt masking changes.
- Project hook.
- Implementing or linking this correction in this phase.
