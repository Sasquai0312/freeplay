# A2H §22: hardware readiness and next phase

**Readiness: `READY_FOR_P1_DIAGNOSTIC_BUILD_REVIEW`.**

This is the only status that A2H supports.

| Status | Why or why not |
|---|---|
| `READY_FOR_P1_DIAGNOSTIC_BUILD_REVIEW` | **Chosen.** The P1 specification (`P1_DIAGNOSTIC_SPECIFICATION.md`) needs none of the open items. It allocates nothing, so H6's concurrency question does not apply. It creates no Audio Lab session, so H8 and H9 do not apply. It reports through the Genesis toast path, which is already evidenced on 0.2g hardware. Its recovery uses the existing rollback procedure. This status authorises the **owner's review of a proposed build**, nothing more: no build, flashing or execution |
| `READY_FOR_RESTRICTED_FOLLOWUP` | Would be the fallback if the owner rejects P1, or wants the open items addressed before any hardware step. It is a valid owner choice, but nothing in A2H's evidence requires it ahead of a read-only diagnostic review |
| `HARDWARE_PREFLIGHT_BLOCKED` | No gate failed, and the frozen baseline reproduces. The unresolved items block **P2** (allocation on the device), not a read-only diagnostic |

**What stays blocked:**
- P2;
- any device-side Audio Lab allocation;
- any owner-flashable image;
- the device allocation gate (H6).

## Recommended next phase

### 1. P1 build review (owner)

- Work through the specification's §6 checklist, in particular:
  - the trigger input, checked against the G6D input map;
  - the 12 unresolved virtual calls in the toast redraw;
  - adding `0x2003b198` to `symbols.ld`.
- Checklist items 3 to 5 are emulator and static work for a P1 preparation phase, which is not
  authorised yet.
- Then decide whether to authorise P1 preparation: building one diagnostic image for emulator review,
  still without flashing.

### 2. Restricted offline follow-up, in parallel and permitted without hardware

- **H6:**
  - resolve the USB class-layer virtual call at `0x600c65a8`, which has 74 candidates;
  - resolve the remaining USB field call sites;
  - find the writer of the vector-116 callable `0x200064c0`.

  An exact closure that excludes the allocator would move H6 to PASS. A confirmed interrupt-context
  allocator would make the device allocation gate permanently BLOCKED for any design that allocates.
- **H8:** the owner chooses between three options:
  - accept the bounded rollover leak: 7 728 B per wrap, at most one wrap per about 49.7 days of
    uptime;
  - approve a no-allocation-at-runtime design, a static Audio Lab session, if the margin allows: the
    session is 1 264 B and the margin is 232 B, so this would need relinking work;
  - approve a verified deallocator study.

  The early-warm-reset detection gap is pre-existing. It affects every `cfw_ram` owner and should be
  decided at the same time.
- **H9 and the Apply findings:** the owner decides whether Apply should be bound to the preview's source
  tuple, and whether destination staleness should compare content, not only occupancy. Both are new
  behaviour that must be measured against the 232 B margin.
- **MIDI:** transmission evidence needs either a modelled LPUART4 and USB path or device capture (P1/P2
  scope). The vdev currently shows the sequencer reaching the MIDI layer (16 × CC123, 16 USB stub calls),
  but no note messages.
- **Scale:** the owner decides whether single-note Audio output should honour the native scale. It does
  not today, consistent with G6D.

### 3. Device phases

P2 stays out of scope until H6 is PASS, or until the owner explicitly accepts the residual interrupt
risk in writing.
