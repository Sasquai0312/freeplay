# CORRECTIVE_PROPOSAL — A2J-H1G2

**Status: proposal only. Not implemented. Not linked.**

## Decision context

H1G established the early warm-reset miss. H1G1 blocked independently resettable writable markers. H1G2 finds a credible **explicit startup initialization** of the existing CFW-owned region via an established production `kind: bl` site.

## Exact proposed scope (future authorization required)

1. Add one PlayPlus hook in `cfw/targets/playplus-1.3.0/target.json`:

   - `kind: bl`
   - `addr: 0x600303a0`
   - `expect: 0x6015091c`
   - `symbol: cfw_reset_init` (name illustrative)

2. Implement a Thumb-callable stub that:

   - Writes `0` to every byte of `cfw_ram` (`0x20002700`..`0x200027ff`) only;
   - Does not read or free heap objects;
   - Transfers to stock `__libc_init_array` at `0x6015091c` such that Reset_Handler resumes at `0x600303a4` (`cpsie i`) exactly as today.

3. Do **not** remove the existing `now < alive_ms` branch in `cfw_ram_check`.
4. Do **not** claim millis-rollover or long-uptime leakage is solved.
5. Do **not** invent a cross-reset recovery-lock policy; abandoning prior-lifetime CFW state remains the same orphan-on-zero model as today’s detected reset path.

## Native instruction boundary

`0x600303a0` / `bl #0x6015091c` / bytes `20f1bcfa`.

## Ownership contract

- After the stub runs, `cfw_ram.layout != CFW_RAM_LAYOUT` until a later `cfw_ram_check` of **this** lifetime publishes ownership.
- `mod_live` remains false across early IRQ opportunity windows.
- No additional stock writable marker; no extension `.bss`.
- Adjacent stock memory at `0x20002800+` untouched.

## Resource implications

Estimated ≈32–64 B executable + 4 B hook; within 632 B feature margin; 2,048 B reserve preserved. Measured link required after authorization.

## Required regression tests (when authorized)

- Synthetic short-alive early-miss seed: after Reset_Handler boundary, `layout` and `pages` are zero **before** first `cfw_ram_check`; check then stamps fresh ownership; no stale page deref.
- Synthetic long-alive seed: still safe (double-zero OK).
- Cold / fresh boot: pages/session allocate once; Generate path intact.
- `mod_live` false until post-check stamp of this boot.
- Leave-tick preview retirement unchanged.
- Span ≤ 63,488; reserve 2,048 untouched; verify.py clean; unexpected stock bytes = 0.
- Disassembly confirms `0x600303a0` targets stub and stub reaches `0x6015091c`.

## Explicitly out of scope for that correction

A2J-S1 / A2J-B / A2J-C, P2, allocator patch, interrupt masking changes, peripheral writes, verifier weakening, physical flash campaign, millis-rollover investigation.

## Recovery-state note

Invalidating retained CFW ownership on genuine startup abandons unsafe prior-lifetime heap roots (desired) and also drops any prior-lifetime recovery UI lock that lived only in `cfw_ram`. That is **not** a silent new recovery policy: it matches “state was never owned by this lifetime.” Ordinary Genesis leave behavior inside a lifetime is unchanged. Cross-reset recovery policy remains undefined and owner-owned.
