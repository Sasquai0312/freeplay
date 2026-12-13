# Acquisition safety contract

The interval starts before the source pointer is copied and ends after the last PCM read and a successful analysis. A published snapshot does not need the PCM. This contract is not implemented.

Acquisition stays blocked. Guarantee 3 is not established, and guarantee 2 is only as strong as an unexecuted rewind check.

| # | Guarantee | How a future strategy would provide it | Evidence required | Now |
|---|---|---|---|---|
| 1 | Valid storage before the first read | `begin` copies pointers only after the pool entry is readable, and those pointers lie below the bump cursor | Cursor read at `begin`, not a load of the samples | Pointers are copied. The cursor is not checked |
| 2 | Valid storage throughout analysis | The bump does not free, and nothing calls `0x600ab63c` during `GA_RUN` | Cursor and remaining sampled across import, delete, playback, and project load, with no backward move | Mechanism identified. The sampling was not run |
| 3 | Consistent PCM content | No function stores through the selected channel pointer during the interval | A write watch on the span for one full analysis, including playback | The 128-frame loop does not store through the sample pointer. That is one function |
| 4 | Bounded frame access | `limit` and the 256-frame chunk cap already bound the index | Review of `genesis_audio_step`, already in source | Present, and dependent on the captured frame count still describing the buffer |
| 5 | Cancel does not read again | The load is gated on `GA_RUN` | SI10 | Historical pass. Not re-run |
| 6 | No partial publication | Publication is the tick that observes `GA_DONE` | A2J-S0 source review | Present in the specified contract, not in a new image |
| 7 | Acquisition references are retired | After cancel or publication, `ch0` and `ch1` are not loaded. Clearing the stored words is optional and was not done | Source: later ticks do not load | The words remain stored and unused |
| 8 | No PCM dependency after publication | Generate and Apply use `vel[64]` and the captured scalars | A2J-S0 | Specified. The live image still re-reads the pool tuple for the old binding check |

If guarantee 3 stays unknown, no deployment safety claim is available, including for strategy A. A recommendation to validate the mechanism is not an authorization to implement it.
