# A2I §8–§9: source identity and lifetime

## Binding (implemented)

Apply for `LAB_AUDIO` requires `genesis_audio_source_matches` on the existing session object. That re-reads the pool entry for the session's source slot and compares channel pointers, channel count and frames to the values captured at analysis begin.

## ABA / lifetime

| Topic | Status |
|---|---|
| Memory-safe PCM access during analysis | Unchanged: `same_source` before every chunk |
| Apply after source metadata change | **Blocked** (A2I) |
| ABA (same identity, different PCM) | **Not excluded**; still a tuple, no generation counter |
| Project load/switch during analysis | Leaves Genesis → analysis cancelled (existing). Preview across project load **NOT_TESTED** |
| Native background pool mutation | **NOT_TESTED** |

Absence of a reproduced ABA is not proof ABA is impossible.
