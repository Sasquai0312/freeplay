# P1A-S WP1: baseline reconciliation

## Adopted C2-A baseline (reproduced)

| Item | Value |
|---|---|
| Tip | `cf73079b8c874903039c9542d7430ddce1dce9f3` |
| Config | **c2noj_keep** — `irint` + global `-fno-jump-tables` + Audio Lab `gc_keep` |
| Linked size | **63 056 B** |
| Ceiling / margin | 63 488 / **+432 B** |
| tbb | 0 |
| ppf sha256 | `4485aa14846ca020181290f01e0e5e18a3cb4b4ade790a75e64f78da09fb70e0` |
| verify.py | `30019d8d…` unchanged |
| C1 reference | Preserved (63 468 B); not discarded |

Reconstruction from C2-A `patch.json` matched the recorded digest.

## P1A-R inventory (not cherry-picked)

| Artifact | Role | Integration note |
|---|---|---|
| `genesis_heap_probe.c/.h` | Fail-closed double-walk + Floyd cycle + format | **Reusable** as capture core |
| `p1ar_probe_ui.patch` | Shift+Top → **toast** via `say()` | **Reject** — toast FLUSH residual |
| `p1a_symbols.patch` | Heap arena symbols + probe in target.json | **Adapt** onto C2-A target (merge with audio `gc_keep`) |
| Host tests | Probe logic | Port under `research/audio_lab_p1as/tests/` |
| Toast redraw tool | Pins FLUSH → type-7 | Carry forward; do **not** bypass |

P1A-R tip `facf6e62…` / closeout `404c399` lived on C1-era F1a images (**no** Audio Lab). Blind cherry-pick onto C2-A would collide with Audio Lab UI, `gc_keep`, and the rejected toast path.

## Dependencies / conflicts

1. **Toast UI** — incompatible with allocation-free presentation claim.
2. **Extension `.bss` forbidden** — CFW linker rejects writable sections in the patch image; capture retention cannot use static BSS.
3. **`struct genesis_ui` early offsets** — harness asserts for `len`/`diag_fail_at`/…/`csource` must stay; appending trailing diag fields (sizeof 3216→3288) is allowed if early offsets hold.
4. **Dirty → `DISP_REFRESH`** — Genesis tick calls display-manager refresh when `g->dirty`; that path still drains FLUSH (type-7 residual). Presentation via dirty redraw is **not** automatically safe.
5. **Symbol retention** — must keep all five `genesis_audio_*` `gc_keep` names and the `genesis_audio_step` pacer.
6. **Capacity** — hard budget **≤432 B** net growth; prefer capture-first.

## Explicit integration budget (before executable changes)

| Budget item | Limit |
|---|---|
| Net executable growth | **≤400 B** preferred; hard fail if image > 63 488 |
| Writable capture storage | Append **≤72 B** on heap UI object (no extension BSS) |
| Stack for capture | Locals only (walk pointers + format scratch) |
| New dynamic allocation | **0** |
| Verifier / TBB | Unchanged production verify; TBB must stay **0** |
| Presentation claim | Independent gate; dirty/FLUSH remains unresolved |

## Integration strategy

1. Port probe capture into C2-A build as a new TU + symbols (no toast).
2. Store last result in **extension static storage** (not `genesis_ui`).
3. Trigger: Shift+Top in `ST_CFG` → capture only.
4. Optional on-panel `text_f` of last line during existing `cfw_genesis_render` — **presentation safety stays PARTIAL** until FLUSH residual is closed.
5. Measure size; run verifier + Apply on c2noj_keep.
