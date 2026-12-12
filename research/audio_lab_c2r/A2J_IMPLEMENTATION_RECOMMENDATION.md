# A2J implementation recommendation (planning only)

**No implementation in this phase.** Sized against C2-R measured capacity. C2 remains **not adopted**; planning assumes production stays on **C1 `irmerge`** unless a later owner decision explicitly revisits codegen after verifier policy is settled.

## Capacity envelope

| Item | Bytes |
|---|---|
| Frozen C1 A2I extension | 63 468 |
| Limit (full 2 048 reserve) | 63 488 |
| C1 margin | **+20** |
| Research-only C2 irint (not adopted) | 62 648 (−820 vs C1, margin +840) |
| Research-only C2+nojumps | 62 984 (margin +504) |
| Preferred extra-margin goal | ≥512 |

With **C1 only**, A2J work must fit in **≤20 B** linked growth unless something else is recovered first. That is too tight for substantive GPT1/USB/warm-reset hardening. Any A2J that needs hundreds of bytes of code either (a) waits on an owner-approved capacity recovery that does **not** weaken safety, or (b) is staged as diagnostics/docs-only until margin exists.

## Workstreams (priority)

### 1. GPT1 / USB allocator reachability (A2I I2/I3)

- **Goal:** Drive the four PARTIAL first-level sites (vector **116**; USB **128/129** class layer) to exact no-allocator or to a concrete allocating edge.
- **Approach:** Pin writer of `0x20005df0` / GPT1 holder; pin USB class callbacks from config list `0x200005f8`; narrow `0x600c65a8` virtual call.
- **Code size:** Prefer **zero firmware bytes** (static analysis + pins JSON). If a firmware fence is required, budget TBD after exact targets; do not mask IRQs as the first move (A2G rejected Strategy B).
- **Capacity:** Analysis-only fits C1 +20. Runtime fences likely need C2-class margin or other recovery — **do not** treat C2 research sizes as authorization.

### 2. Serialization / Apply path

- A2I already landed destination fingerprint + source-to-preview binding.
- A2J should avoid full `gen_native_step[64]` snapshot (**+372 B** → margin **−140**, previously rejected).
- Prefer binding/equality checks over deep copies. Budget: keep growth **≤16 B** on C1 unless margin expands.

### 3. Early warm-reset gap (A2I I7)

- Hazard: warm reset with `alive_ms` still “new” can skip `cfw_ram` clear while layout word looks valid → stale heap owners.
- Options (planning): stronger reset cookie; force clear when `alive_ms` below a boot epoch; ephemeral generation id.
- Rough size: small constant compare + clear path — likely **tens of bytes**, above C1’s +20 unless paired with recovery.
- Hardware: still **BLOCKED** for Audio Lab allocation until this is resolved or accepted in writing.

### 4. ABA residual (A2I I6)

- Pointer/generation ABA on session or UI objects under reuse.
- Prefer generation tags already adjacent to existing headers over new allocations.
- Budget: tag widen/check likely **+4..+16 B** data + small compare code — borderline on C1 margin.

### 5. Cold-boot / rollover recovery (A2I I8)

- `fw_millis` wrap ≈ 49.7 days: deferred leak ~7.7 KB once per wrap; cold boot recovers allocator.
- A2J should **not** spend scarce margin on wrap correction unless owner reopens I8 with a safe design.
- Document disclosure remains the accepted alpha posture.

## Recommended A2J shape

1. **Docs + static closure** for GPT1/USB (no firmware change) — executable under C1 +20.
2. **Owner decision** on early warm-reset acceptance vs a tiny clear-path patch once capacity exists.
3. **Do not** land C2, change `verify.py`, cut reserve, or remove labs to buy margin.
4. If capacity recovery is required for warm-reset/ABA code: reopen as a dedicated capacity phase; C2-R evidence shows ~820 B **research** headroom under irint on F6i, but adoption is a separate safety/process decision (verifier policy + full emu + owner).

## Explicit non-goals for A2J kickoff

- Flashing / packaging / P2 Audio Lab allocation
- Production verifier edits
- C2 merge
- Interrupt masking as the primary allocator-safety strategy
- Rollover “fix” without a budgeted safe design
