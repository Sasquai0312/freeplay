# Corrective alternatives (not implemented)

## Context vs A2H

A2H rejected preserve-on-wrap because wrap and warm reset were indistinguishable (`now < alive_ms` + matching layout). H1G3 adds an explicit Reset_Handler zero that clears layout before `main`. That changes the feasibility balance for a **narrow** runtime correction, provided bypass resets remain accepted residuals or are covered later.

## Alternative A — Startup clearing + layout validity (preferred direction)

| Item | Content |
|---|---|
| Exact functions | `cfw_ram_check` (`screen.c`); optionally comments on `cfw_reset_init`; **not** allocator |
| Existing | Zero on layout mismatch **or** `now < alive_ms` |
| Proposed | Zero on layout mismatch (and any future explicit reset signal). **Do not** treat unsigned wrap as ownership reset. Keep stamping `alive_ms = now` for Mod/UI consumers |
| Reset coverage limits | Paths that bypass `cfw_reset_init` without clearing layout still need a detector |
| Recovery | Preserving ownership across wrap also preserves an existing recovery lock (addresses H2-09 defect) |
| Timer arithmetic | UI elapsed timers unchanged (already unsigned deltas) |
| Executable cost | Estimate **0–16 B** net if a compare/branch is removed or replaced; likely within cave remainder if a small guard remains |
| Persistent memory | **0** new bytes (256 B region unchanged) |
| Required regressions | H2 matrix; recovery Fail-7 across wrap; Generate/Apply; warm-reset model; mod_live; H1G3A matched-snap suite |

## Alternative B — Separate elapsed-time from ownership-reset

Same endpoint as A with clearer structure: `alive_ms` only for elapsed/Mod gating; ownership lifetime flag distinct from time. Slightly larger code. Same regressions.

## Alternative C — Preserve ownership across normal unsigned rollover

Operationally equivalent to A for the wrap case. Must still define reset detection (layout / startup / future SRC status). **Do not** free stale objects by address scan (A2H option C rejected — UAF after real reset).

## Alternative D — Adjust interrupt-side predicates

If A/C stop clearing on wrap, `mod_live`'s `fw_millis >= alive_ms` remains correct for unsigned wrap **if** `alive_ms` is updated with unsigned wrap-safe intent (stamp every check). After a wrap without zeroing, `now` is small and `alive_ms` large → Mod would go false until the next stamp updates `alive_ms`. **Required companion change:** stamp `alive_ms` with wrap-safe rule, e.g. always `alive_ms = now` even when not zeroing (already true today on the non-zero path). Verify brief Mod mute across wrap edge.

## Rejected / out of scope

- Freeing abandoned objects without proven ownership (UAF risk after real reset).
- Stock allocator patches.
- New persistent storage.
- Unverified wrap-window heuristics alone (A2H B2) as the sole detector without device boot-time evidence.

## Feasibility verdict

**Supported** for a future authorized phase: Alternative A/C with `mod_live` stamp audit (D as companion), no allocator change, no new RAM, small executable delta vs 446 B cave / 632 B feature margin.
