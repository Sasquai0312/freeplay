# A2J-H2: CFW / extension timer dependency audit

Source basis: `cfw/src` on this branch (Genesis-capable playplus-1.3.0 tree), plus historical notes under `research/audio_lab_a2{g,h,i,ja,jh*}`.

Machine-readable rows: `TIMER_DEPENDENCY_INVENTORY.tsv`.

## 1. `cfw_ram_check` and `mod_live` (full logic)

### `CFW_RAM_LAYOUT` / pages / Genesis UI ownership

```c
#define CFW_RAM_VERSION 8u
#define CFW_RAM_LAYOUT (0xCF000000u | (CFW_RAM_VERSION << 16) | (u32)sizeof(struct cfw_state))
struct cfw_state {
    u32 layout;   /* CFW_RAM_LAYOUT once checked in this boot */
    u32 alive_ms; /* fw_millis at last check: time going backwards = reboot */
    /* ... selection, view, rand, screen, tap, delproj ... */
    void *pages;  /* knob-page / Genesis owner root (heap, once per boot) */
};
```

- `cfw_ram` sits in the uninitialised gap `0x20002700`–`0x200027ff` (playplus-1.3.0): survives warm reset; noise after cold power-up.
- Ownership chain for Genesis Audio Lab:
  1. `cfw_ram.pages` → `struct pg` (`PG_MAGIC`) via `pages.c` `pg()` / `pg_valid()`
  2. `pg.genesis` (+0xb8) → `struct genesis_ui` (`GN_MAGIC` / `"GEN1"`) via `cfw_pages_genesis`
  3. `genesis_ui` + trailing session pointer → `genesis_audio` (`GA_MAGIC`)
- Widget lifetime is separate: `cfw_view` in `cfw_ram.view` tracks the display-slot panel; `cfw_view_alive` checks slot/widget/vtable. Destroying the widget does **not** free `genesis_ui` or the session.
- `cfw_ext_ok()` verifies the ext flash region magic/checksum and caches `view.ext` (1=ok). Ext ticks (pages, mod, genesis) run only when ok. Zeroing `cfw_ram` clears that cache.

### Full `cfw_ram_check`

```c
void cfw_ram_check(void)
{
    u32 now = fw_millis;
    if (cfw_ram.layout != CFW_RAM_LAYOUT || now < cfw_ram.alive_ms) {
        for (u32 i = 0; i < sizeof cfw_ram; i++)
            ((volatile u8 *)&cfw_ram)[i] = 0;
        cfw_ram.layout = CFW_RAM_LAYOUT;
    }
    cfw_ram.alive_ms = now;
}
```

Called from `cfw_app_update` (main loop) and `activity()` (every input hook) before CFW state use.

### Full `mod_live` (+ IRQ hooks)

```c
static inline int mod_live(void)
{
    return cfw_ram.layout == CFW_RAM_LAYOUT
        && cfw_ram.view.ext == 1
        && fw_millis >= cfw_ram.alive_ms;
}

void cfw_reader_gain(void *reader)
{
    fw_reader_gain(reader);
    if (mod_live())
        cfw_mod_block(reader);
}

s32 cfw_tgt_note(void *target)
{
    s32 v = fw_tgt_get(target);
    return mod_live() ? cfw_mod_note(target, v) : v;
}
```

Audio interrupt may run before the first main-loop check; `mod_live` keeps Mod work off until a check of this boot has stamped `alive_ms` with `fw_millis >= alive_ms`.

## 2. playplus-1.3.0 link map (timer consumers)

| Unit | In playplus-1.3.0? | Role |
|---|---|---|
| `screen.c` | **yes** (core) | `cfw_ram_check`, `mod_live`, dim/fade |
| `tap.c` | **yes** (core, `CFW_TAP`) | tap tempo |
| `delproj.c` | **yes** (core, `CFW_DELPROJ`) | delete-project arm window |
| `synthrand.c` | **yes** (core) | RNG via CYCCNT, **not** `fw_millis` |
| `sliceview.c` | **yes** (core) | `cfw_ext_ok`, view ownership (no millis compares) |
| `pages.c` | **yes** (ext) | redraw / Shift / VU timing; Genesis slot owner |
| `mod.c` / `lfoui.c` / `slicer.c` | **yes** (ext) | LFO/save/blink/heads/slicer redraw |
| `genesis_ui.c` (+ genesis engine) | **yes on Genesis builds** (ext) | redraw, arm, seed accel, seed mix |
| `usbdisk.c` | **no** | `CFW_USB` undefined; Play+ has stock USB |

`fw_millis` is always linked as a stock symbol at `0x200064c8`.

## 3. Historical research (millis / backward-time / leakage)

### A2G (`research/audio_lab_a2g/`)

- Session lifetime validation: firmware reset clears heap/RAM; `cfw_ram_check` then sees `alive_ms` ahead of `fw_millis` (or layout mismatch) and rebuilds the chain.
- Allocation leakage path documented: when `cfw_ram_check` zeroes without a matching free, `pg` / `genesis_ui` / session are **orphaned** (not use-after-free). Audio Lab adds +session bytes to the pre-existing G6D orphan set.
- No deallocator introduced (allocator concurrency / free unverified).

### A2H (`research/audio_lab_a2h/SESSION_ROLLOVER_REPORT.md`)

- **H8 PARTIAL.** At `fw_millis` wrap (2³² ms ≈ 49.7 days), `now < alive_ms` → zero `cfw_ram` → measured leak **7728 B / 6 objects** (including Genesis UI + Audio Lab session in that build). No dangling refs found.
- Corrections A / B1 / B2 / C rejected (UAF risk or unverified boot-window assumptions).
- Early warm-reset residual: previous `alive_ms` below first-check time (~1.96 s virtual) → detect **misses**; stale owners can survive.
- Emulator cases: `case_rollover_wrap`, `case_rollover_forward_jump`; tools `warm_reset_model.py`.

### A2I (`research/audio_lab_a2i/RESET_LIFECYCLE_REPORT.md`)

- Restates early warm-reset gap and long-uptime rollover.
- Rollover disposition: **provisionally deferred** (bounded leak; reboot recovers). Not acceptance of the early-reset gap.

### A2JA (`research/audio_lab_a2ja/`)

- Session lifecycle map: leave-Genesis invalidation of finished analysis; ownership still rooted in `cfw_ram.pages` → Genesis UI → session.
- Rollover still the same orphaning mechanism (session size later reduced in hybrid work; mechanism unchanged).

### A2JH\* millis notes

| Phase | Doc | Millis-related status |
|---|---|---|
| A2J-H1G | `TIMER_DEPENDENCY_INVENTORY.md` | High-level table only; **no full rollover re-run** |
| A2J-H1G | `PERSISTENT_STATE_OWNERSHIP.tsv` | Owners + `alive_ms` / `mod_live` / wrap |
| A2J-H1G1 | `ROLLOVER_DEPENDENCY_STATUS.md` | Mechanisms unchanged; marker still absent at that phase |
| A2J-H1G2/G3 | startup init / `cfw_reset_init` | Zeros CFW RAM at `Reset_Handler` **before** libc_init — addresses early miss, **not** wrap leakage |
| A2J-H1G3A | functional regression | Preserves startup correction; rollover still deferred |

**A2J-H2 scope:** this inventory is the dependency map for a dedicated millis-rollover / lifecycle investigation. Startup ownership correction (H1G3) does not close wrap leakage: after ~49.7 days uptime, `now < alive_ms` still zeros `cfw_ram` and orphans heap roots.

## 4. Classification summary

| Classification | IDs | Ownership impact |
|---|---|---|
| Ownership detection | T01–T06, T28–T30 | Direct: zero / gate / USB reset / startup zero |
| Deadline comparison | T07, T11–T12, T23 | Feature timeouts; wrap-safe unsigned deltas |
| Elapsed-time calculation | T10, T13–T14, T24, T27 | Deltas for tempo / LFO / seed accel |
| Absolute timestamp comparison | *(none beyond T01/T03/T06)* | Only ownership paths use absolute order (`now < alive`, `fw_millis >= alive`, signed USB) |
| UI timing | T08–T09, T15–T22 | Redraw / dim / blink / arm swallow |
| Randomization input | T25 (millis), T26 (CYCCNT only) | Seed entropy; not ownership |
| Disabled feature | T06–T07 USB on playplus | Source present; not linked |

## 5. Unsigned arithmetic and backward-time interpretation

- Almost all feature timers use `u32 now - stamp` (wrap-safe for intervals ≪ 2³¹ ms).
- **Explicit backward-time interpretation:**
  - `cfw_ram_check`: `now < cfw_ram.alive_ms` → treat as reboot → zero block.
  - `mod_live`: `fw_millis >= cfw_ram.alive_ms` → require non-backward relative to last check.
  - `cfw_usb_tick`: `(s32)(now - seen_ms) < 0` → USB state reset (not linked on playplus).
- Wrap of `fw_millis` makes `now < alive_ms` true once per ~49.7 days → same path as intentional reset detect → **allocation leakage** of CFW heap roots (historical A2H measurement).
