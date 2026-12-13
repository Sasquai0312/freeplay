# Source identity audit

Native sample access is `cfw_sample_get` → the project pool entry (`project + 0x418`, entry size `0x38`). A readable entry exposes planar `s16` channel pointers, a frame count, a rate, a channel count, and a name. It does not expose a generation counter, a content hash, or a project id.

## What `genesis_audio_source_matches` actually compares

`same_source` re-reads the pool entry at `a->src` and requires all of:

- `s.ch[0] == a->ch0`
- `s.ch[1] == a->ch1`
- `s.channels == a->channels`
- `s.frames == a->frames`

It does not compare the UI slot `g->asrc`, the sample rate, the name, the PCM bytes, the project pointer, or the analysis length and sensitivity. Those last two live in the session (`a->steps`, and after this phase `a->pad` holding the sensitivity percent captured at `begin`).

Pointer equality, sample-index equality, and filename equality are each insufficient on their own. The tuple above is the strongest identity the verified pool API provides. It is still not a content identity.

## Which changes this tuple can see

| Change | Observable through the verified pool read |
|---|---|
| Different sample selected in the UI | Yes, once `a->src` is compared with `g->asrc` (this phase). The pool tuple alone does not know which slot the UI is showing. |
| Replacement that changes frames, channel count, or channel pointers | Yes. `source_matches` fails. |
| Replacement that keeps the same pointers, channel count, and frame count | No. A2I already recorded this ABA shape after Delete Unused and reimport. |
| In-place PCM edit | No. SL4 on frozen C2-A applied the preview after one PCM word was xored. |
| Same sample index in a different project | No project id is stored. A project switch that does not pass the leave tick was not executed (SL5 `BLOCKED`). |
| Deleted and recreated sample | Visible only when the new entry’s pointers, channel count, or frame count differ. |
| Sample rate or name change with the tuple held constant | Rate is not in `source_matches`. This phase also compares `step_frames` with `rate * 15 / bpm` at consume time, so a rate or tempo change fails that check. The name is still ignored. |
| Reused native address with new PCM | Same hole as ABA and in-place PCM. |
| Phrase length or sensitivity change | Not part of `source_matches`. This phase stores sensitivity in the existing `pad` byte and compares `a->steps` and `a->pad` before a completed analysis may be consumed. |

## What was not added

No generation counter, no PCM hash, and no new native hook. A content hash would be an unverified read of the whole sample and would spend feature margin on a check the pool API does not support. The conservative policy is to drop a completed analysis when the visit ends, and to refuse consume when the verified binding fails, rather than treat the tuple as proof of the PCM.

## Session memory versus content validity

`genesis_audio_get` allocates one 1,256-byte object and reuses it while `magic == GA_MAGIC`. That object surviving `view_close` is a memory fact. It does not mean the velocities in `vel[]` still describe the sample the UI will generate from. Validity is the binding check plus the leave-tick retirement, not the lifetime of the allocation.
