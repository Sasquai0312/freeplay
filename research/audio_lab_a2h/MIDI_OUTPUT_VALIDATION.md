# A2H §11: MIDI output after Apply

**Result: the pattern data Apply writes is validated by native readback. MIDI note transmission from
those steps is NOT_TESTED.** The virtual Play+ never sent a MIDI note while a MIDI track with written
steps played. That held for stock-written steps and for Apply-written steps. No physical MIDI was
observed, and no claim of successful MIDI transmission is made.

## 1. What is modelled and what is not

| Path | Hardware | Virtual Play+ | Status in A2H |
|---|---|---|---|
| DIN MIDI out | LPUART4 (`0x40190000`; CTRL `+0x18`, DATA `+0x1c`), interrupt-driven transmit (vector 39) | The register file is restored from the boot snapshot. A2H adds a capture of every CPU write to DATA and, as an option (`--uart-irq`), a transmit-complete model that raises vector 39 while the transmit interrupt is enabled | **Modelled for capture only.** Bytes leaving the CPU are recorded. Nothing beyond the register is modelled (no line, no receiver, no timing) |
| USB MIDI out | Stock USB MIDI transmit `0x600c6688` | **Stubbed** by the vdev: no USB device exists (`usb_midi_dev` = 0). Calls are counted, never transmitted | **Not modelled.** Identified stub |
| Other LPUARTs (1–3, 5–8) | — | BAUD and CTRL are 0 in the boot snapshot | Unused |
| MIDI clock, MIDI in | — | Not examined | NOT_TESTED |

LPUART4 is the only configured UART (BAUD `0x1f000008`). It is the only candidate DIN MIDI port the
image enables; this is an inference from the register state, not from a schematic.

## 2. Observations

Probe `tools/a2h_midi_probe.py`: stock-written steps 0, 4, 8 and 12 on the MIDI track, Play, then Stop.
The Apply cases capture through `Case.capture_playback`: Back twice to leave Genesis, then Play and Stop.

| Run | Bytes on LPUART4 | Messages | Note messages | USB MIDI stub calls |
|---|---|---|---|---|
| Probe, no transmit model (`results/midi/midi_probe.json`) | 0. CTRL is written with TE and TIE once, so transmission is queued for the interrupt, which never fires | — | — | 16 |
| Probe with the transmit model (`results/midi/midi_probe_irq.json`) | 48, sent by 15 vector-39 calls | 16 × CC 123 (All Notes Off), channels 1–16 | **0** | 16 |
| Every Apply case with playback (`results/apply/final/case_*.json`, `midi`) | 48 | the same 16 × CC 123 | **0** | 16 |

The 16 CC 123 messages are sent when the transport starts and stops. The first one carries value
`0x20` (`b0 7b 20`); the other 15 carry `0x00`. That is recorded as observed and not explained. The 16
USB stub calls are the USB copies of the same messages; their argument holds the channel index
(`r1` = 4, 8, …, 64).

No note-on or note-off appeared, whether the steps were written by the stock setters or by native
Apply. The transport-playing word read by the probe stayed 0 throughout, while 1 032 audio blocks ran.
The vdev therefore does not advance the sequencer far enough to emit step notes. The exact cause was
not pursued further, because changing the vdev's sequencer model is outside A2H's scope.

## 3. What is established

| Claim | Status | Evidence |
|---|---|---|
| Apply writes the expected note, velocity, duration and on-state into the native MIDI-track steps | **Established (E)** | Native readback through stock accessors (`PATTERN_READBACK_RESULTS.md`) |
| The written steps are the data the stock sequencer would play | Inferred: the same stock step objects and accessors the sequencer uses (S) | — |
| The sequencer transmits those notes on DIN MIDI | **NOT_TESTED** offline: no notes are emitted in the vdev | §2 |
| Physical MIDI output timing, jitter or loss | **NOT_TESTED**: no hardware | — |
| USB MIDI | **Not modelled** (stub) | §1 |

## 4. The §11 checklist

| Item | Status |
|---|---|
| Note-on, note-off, pitch, velocity, channel | **NOT_TESTED** as transmitted messages (none emitted). The pattern data (pitch, velocity, duration, on-state) is established by readback. The channel is a track property that Apply does not write (S) |
| Event order, looping, repeated playback | **NOT_TESTED** as output. Step order and positions are established in the pattern data |
| Transport start and stop | **Observed in part:** the stock sequencer sends 16 × CC 123 on the start/stop transition through LPUART4 (captured with the transmit model) and through the USB stub |
| Release after stop | **Observed in part:** the CC 123 All Notes Off set is emitted. Hanging-note behaviour cannot be assessed while no notes are sent |
| Physical transmission, USB MIDI, timing | **NOT_TESTED**: USB is a stub, and there is no hardware |

Gate impact: H3 covers lengths, mapping and policies at the pattern-data level. MIDI transmission is
reported separately and is not counted toward any PASS.
