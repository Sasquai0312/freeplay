# Cross-project staleness

Project A's preview was valid, with hash `882377695` and seven events, before Back. After the leave and the Gamma load, Genesis was opened again and Apply was pressed before any new preview.

| Check | Result |
|---|---|
| Project name | `Gamma01` |
| Preview valid | 0 |
| Event count | 0 |
| Destination hash | 0 |
| Snapshot phase | `CANCELLED` |
| Confirmation | 0 |
| Apply toast | `Generate first` |
| Notes | unchanged |
| Sample | `gamma`, the A2J-S0C PCM hash |

The old preview was not eligible and was not written into Gamma.

A new preview was then taken with `s16.gar`, because Gamma's pattern length is 16 and `s64.gar` returns `GA_ERR_CHANGED` when the record's step count disagrees with the request. That refusal is the existing record check. It is not a stale Project A preview. The new preview hashed to `1813530031`. Apply wrote notes in Gamma (`applied` 1). Those notes belong to the new preview.

One load is not universal coverage. The same retirement was also measured for Delta01, which shares pattern 0 and track 8 and has a different sample hash. Both loads were reached only after the leave tick.

No session applied Project A's events to Gamma or Delta.
