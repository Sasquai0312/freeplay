# C3-R2 alternative product configurations

Every linked replacement exceeds the 63,488-byte ceiling. The smallest shortfall is 256 bytes, on the canonical PCM16 layout, which is not adopted. The configurations below are research comparisons for the owner. No lab was removed. No installable edition was created. No companion application was implemented.

## Full Genesis plus Audio Lab

This is the current adopted image. R0 reproduced it at 63,284 bytes, with 204 bytes of feature margin and the 2,048-byte reserve intact. Adding the linked reader after the largest justified acquisition subtraction still needs 460 more bytes than that image on the canonical layout, and 628 more on the general walk.

## Existing full Genesis edition without Audio Lab

Not linked. On the R0 map the named Audio Lab sections are:

| Section | Bytes |
|---|---:|
| `genesis_audio_get` | 156 |
| `genesis_audio_source_matches` | 24 |
| `same_source` | 66 |
| `genesis_audio_begin` | 440 |
| `genesis_audio_step` | 808 |
| `genesis_audio_cancel` | 16 |
| `generate_audio` | 396 |
| `audio_retire_done` | 32 |
| Sum | 1,938 |

That sum is the size of those sections. It is not a measured edition. `do_generate` is 5,392 bytes and contains every lab, so removing Audio Lab would not recover 5,392 bytes. UI branches, strings, and the shared generator would remain. Removing a lab is not authorized and was not done.

## Separate Audio Lab experimental edition

Not created. A second image would still have to carry the rhythm engine, the session, the destination checks, and a reader. This phase did not link such an image and does not estimate its span.

## External companion that produces MIDI

Not implemented. A companion that analyzes the file off the device and hands the firmware MIDI would remove the on-device reader and the native `FIL` request from this executable. It would also move snapshot publication, file-consistency handling, and cancellation across a boundary this phase did not design. No size is claimed for that arrangement.

## Trade-off the measurements support

The on-device replacement, after retiring native PCM loads and pointer-identity checks, is 256 to 424 bytes past the ceiling depending on the WAV layout. The 204-byte margin on the adopted image does not cover that. The 44-byte `step_keep` saving from C3-R shrank to 4 bytes when it was remeasured on the reader body. No further justified cut in this phase closes the gap.

An off-device companion is the configuration that avoids growing this executable. It is an owner decision. This phase stops without building it.
