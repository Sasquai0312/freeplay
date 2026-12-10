# Architecture comparison

Legend: **M** = measured, **P** = projected, **U** = unknown. Feasible only if required memory has a verified home.

## A — Complete A1 + verified expanded resources

| Dimension | Assessment |
|---|---|
| Executable | M 5686 B core Oz text; **exceeds** 2212 tip budget; linked U/BLOCKED |
| Runtime RAM | M 41280 scratch; **no verified location** |
| Stack | U on device |
| Resource evidence | Weak for placement |
| Acquisition | SUPPORTED (A2A), not offline-validated |
| Transcription | Full A1 (rhythm+pitch) host-validated |
| Accuracy | A1 holdouts preserved |
| Integration | High |
| Firmware risk | High if forced |
| Genesis impact | Would consume tip + more |
| Dependencies | Size recovery OR new region; scratch home; link tool; coop pump |
| **Feasible now?** | **No** |

## B — Complete A1 + optional module architecture

| Dimension | Assessment |
|---|---|
| Executable / module | Modular load **UNSUPPORTED** in scope |
| Runtime RAM | Same 41280 problem |
| **Feasible now?** | **No** |

## C — Compact native rhythm extraction

| Dimension | Assessment |
|---|---|
| Executable | M **924 B** Oz text; **under** 2212 object-wise; linked P/U |
| Runtime RAM | M **80 B** state + caller events; heap session **candidate** via `fw_operator_new`; **not verified** |
| Stack | Small process locals; device U |
| Acquisition | Same A2A Route A |
| Transcription | Onsets → fixed MIDI note / velocity |
| Accuracy | Clean F1=1.00; hard 0.57 |
| Integration | Medium (lab UI + pump) |
| Firmware risk | Lower code size; RAM still open |
| Genesis impact | Fits tip **if** linked ≤2212 |
| Dependencies | R2 proof; linked size; coop context; acq offline |
| **Feasible now?** | **Not yet** (RAM/link gates open) — best native candidate |

## D — Compact native bassline / mono pitch

| Dimension | Assessment |
|---|---|
| Executable | M **1718 B** Oz text; under tip object-wise alone |
| Runtime RAM | M **2144 B** state; still unverified home |
| Capabilities | Bass 24–48 advertised; silence-gated notes |
| Accuracy | Dev bass F1=1.00; melody probe 0.55 — loss vs A1 |
| With rhythm | Object sum 2642 > 2212 |
| **Feasible now?** | **Not yet** |

## E — Selectable analysis profiles

| Dimension | Assessment |
|---|---|
| Idea | Rhythm-only vs bass vs (future) melody as separate images or mutually exclusive tip features |
| Executable | One profile at a time may fit tip; both need GC proof or extra recovery |
| Runtime | Per-profile state; still needs allocation evidence |
| **Feasible now?** | Conceptually attractive; same R2 blocker |

## F — External processing + verified native transfer

| Dimension | Assessment |
|---|---|
| Executable on device | Minimal (import/transfer only) |
| Host engine | A1 validated |
| Transfer | **U** — SMF import not established |
| Risk | Low firmware DSP risk; product goal incomplete |
| **Feasible now?** | Host side yes; end-to-end native ingest **No** |

## Summary ranking for next research

1. **C** compact rhythm (closest to tip fit)  
2. **E** profile split (rhythm first)  
3. **D** bass after R2  
4. **F** parallel fallback track  
5. **A/B** blocked without new capacity evidence  
