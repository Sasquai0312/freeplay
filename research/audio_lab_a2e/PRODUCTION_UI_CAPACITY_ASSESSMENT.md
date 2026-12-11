# Production UI capacity assessment (design only, A2E-R)

No UI code was written or linked. This assessment sizes the smallest plausible Audio Lab surface
against measured G6D features. Conclusion: **no production UI fits.** The feature budget after the
production-shaped core is already −20 B (`LINKED_CAPACITY_RECHECK.md`).

## Minimal surface that would still be honest

| Step | What it needs | Nearest G6D precedent |
|---|---|---|
| 1. Start | A menu row ("Analyze rhythm") on the current sample: one root or sample menu entry plus an action | `cfw_menu_build_*` entries |
| 2. Progress | Cooperative stepping from `cfw_app_update`, plus a toast or progress text | Tap Tempo toast, Export toast |
| 3. Result | Toast with the onset count, plus a stored event list for a later, separately approved Apply phase | — |
| 4. Cancel | Back key cancels, which needs a hook into an input path already owned by G6D | Delete Project's confirm / cancel |
| 5. Invalidate | Sample replace or delete must bump the generation, or analysis binds only at start (`ROUTE_A_PCM_VALIDATION.md`) | None identified in stock |

Out of scope by brief: native MIDI Apply, pattern writes, and any Genesis page changes.

## Size evidence (L0 per-object linked sizes, `research/audio_lab_a2d/results/L0/L0_report.json`)

| G6D feature | What it does | Linked size |
|---|---|---:|
| `cfw_pages_genesis` accessor | Heap-slot accessor | 24 B |
| `tap.o` (Tap Tempo) | Key combination, timing, toast | **416 B** |
| `delproj.o` (Delete Project) | Menu list, confirm toast, action | **688 B** |
| `transform.o` | Genesis transform helpers, no UI of its own | 356 B |
| `export.o` (Slice > To Folder) | Menu action, file writes, toast | 2115 B |

A minimal Audio Lab surface (steps 1–4) is comparable to Tap Tempo or Delete Project. The estimate
is 400–700 B including strings. Even the lower bound needs about **440 B** beyond today's
capacity: core 2232 + accessor 24 + UI ≥ 400, against 2212.

## Ways capacity could be found (each needs an owner decision, none taken)

1. **Size-reduction pass, behaviour preserving.** For example, fold the reader into the wrapper
   and simplify bind validation. Estimated recovery is 100–250 B. That is unlikely to cover a UI
   on its own.
2. **Remove the 64-bit division from the engine.** This would save about 164 B of helpers, but it
   changes frozen engine code and is not allowed without re-freezing and re-validating.
3. **Retire or shrink an existing feature.** The brief prohibits removing Genesis functionality,
   so this needs an explicit owner decision.
4. **Reserve policy.** The 2048 B reserve stays intact by brief. Reducing it is not proposed.
5. **New executable capacity.** Only on new evidence; previously exhausted regions are not
   reopened.
