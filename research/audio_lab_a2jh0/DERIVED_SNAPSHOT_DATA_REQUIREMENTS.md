# A2J-H0 derived snapshot data requirements

After analysis, `generate_audio` walks `vel[0 .. len)` and pushes one `gen_event` per occupied step. The note is `g->root`. The velocity is `vel[i]` clamped to `g->vmin` and `g->vmax`. The tick is `i * 480`. The duration is `gate_ticks(g)`. The channel is 0. The engine's own MIDI note is not copied into the event.

Seed and scale are hidden while the Audio lab is selected. Length, sensitivity, and the sample slot retire a finished analysis. Tempo is part of the binding: `audio_binding_ok` recomputes `rate * 15 / bpm` and requires it to match `step_frames`.

## Field classification

| Field | Class | Required after analysis for the current preview | Transferable |
|---|---|---|---|
| `vel[64]` | Derived rhythm | Yes. Zero is a rest. The first onset on a step wins. | Yes, 64 bytes |
| `steps` | Phrase length | Yes. The loop stops at `g->len`, and a length edit retires the result. | Yes, the length the grid was quantized to |
| `pad` / sensitivity | Analysis parameter | The value is stored so a sensitivity edit can retire the result. The grid itself is the musical result. | Yes, as the sensitivity that produced the grid |
| `step_frames` | Tempo metadata | The binding rejects a tempo that no longer matches. | Yes, as the tempo used at analysis. The device can compare it with the project tempo. |
| Project tempo | Tempo metadata | Read locally from the project. | Stays on the device |
| `g->root` | Generation parameter | Yes, and it is applied at preview time. | Stays on the device |
| `g->vmin`, `g->vmax`, gate | Generation parameters | Yes, applied at preview time. | Stay on the device |
| `g->seed`, scale | Generation parameters | Hidden for Audio. Other labs still use them. | Stay on the device for those labs |
| `dest_fp_hash`, pattern id, recovery flag | Destination and recovery | Required for Apply. Established by the device. | Must not be taken from the record |
| `prev.valid` | Preview state | Set by the shared preview path after events are built. | Local |
| `ch0`, `ch1` | Native acquisition | Used to keep the PCM view alive during the step loop. | Must not appear in a record |
| `channels`, `frames`, `pos`, `limit` | Acquisition progress | Drive the step loop and the "Analyzing" counter. | Not required once the grid exists |
| `alr_state`, `ev[4]`, `buf[1024]` | Analysis workspace | Used only while the engine runs. | Not required once the grid exists |
| `src` | Sample slot | The binding compares it with the selected slot. | A hybrid that no longer analyzes a pool sample does not need a native pointer. The current UI still reads the slot. |

## What the grid is sufficient for

A record that carries the 64 velocities, the phrase length, the sensitivity, and the tempo used for quantization is sufficient to rebuild the events `generate_audio` builds today, as long as root, velocity clamp, and gate stay local. The host run in `HOST_SNAPSHOT_FEASIBILITY.md` rebuilt those velocities from the record with the PCM discarded, then changed the root and the clamp without looking at the audio again.

## What the grid does not preserve

Changing the tempo requantizes onset frames. On both fixtures, 90 BPM produced a different grid from 120 BPM. A stored grid cannot answer that edit. The device would retire the snapshot and ask for a new external analysis, which is the same retirement the current lab performs.

Changing the phrase length changes which steps exist. The current lab retires on that edit. A stored 64-step grid could be truncated on the device, and this phase did not treat truncation as the current behavior.

Sensitivity is stored so the binding can detect an edit. On these two fixtures, sensitivities 0.15 and 0.95 produced the same grid. That is a property of those files and this engine setting, not a reason to drop the parameter from the record.

Pitch other than the single root is not in the current preview. A future pitch or chord transcription needs a different record. `vel[64]` does not carry it.

## Musical-event alternative

A list of ticks, notes, velocities, and durations can represent a baked performance. It does not leave root, clamp, and gate for the device to apply, unless the device ignores the baked values and reduces the list back to a step grid. That reduction is the rhythm snapshot. The event list is the larger record and the smaller set of on-device controls.
