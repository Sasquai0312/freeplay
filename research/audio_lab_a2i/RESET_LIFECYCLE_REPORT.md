# A2I §10–§11: early warm reset and rollover

## Early warm reset (§10)

**Status: residual memory-safety risk; hardware deployment blocker until resolved or accepted in writing.**

| Item | Finding |
|---|---|
| Detection | `cfw_ram_check` zeroes when `layout != CFW_RAM_LAYOUT` or `now < alive_ms` |
| Gap | If a warm reset occurs with previous `alive_ms` below the new first-check time (~1.96 s virtual), the layout word can still look valid and the block is **not** cleared |
| Stale pointers | CFW owner pointers in an uncleared `cfw_ram` can still name heap objects from the previous run |
| Orphan risk | Those objects are not on a free list known to CFW; dereferencing through stale owners is undefined |
| Experiment | `warm_reset_model.py` with short `alive_ms` (see `results/warm_reset_early.txt` / A2H rollover evidence) |

No unverified physical reset tests. No deallocator introduced.

## Long-uptime rollover (§11)

**Disposition: provisionally deferred** (owner-authorised if no safe correction fits).

| Item | Value |
|---|---|
| Trigger | `fw_millis` wrap at 2³² ms ≈ 49.7 days continuous uptime |
| Effect | Treated as reset; `cfw_ram` zeroed; **6** objects / **7 728 B** orphaned (Audio Lab UI+session 4 484 B) |
| Dangling refs | None found (A2H) |
| Cold boot | Ordinary power-on clears RAM and restores a clean allocator state (stock boot); the wrap leak is an uptime phenomenon, not a cold-boot leak |
| Correction | None accepted: A/B1/B2/C unsafe or over budget without unverified assumptions |
| Classification | **Not fixed.** Alpha disclosure: after ~49.7 days uptime without power cycle, expect ~7.7 KB leaked once per wrap; reboot recovers |

This deferral is **not** acceptance of the early warm-reset gap.
