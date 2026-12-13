# Next phase

Primary decision: `A2JS0B_ACQUISITION_CONSISTENCY_PARTIAL`

Immediate next action: targeted project lifecycle research.

## Why this decision

Boot resets the arena once, then fifty-eight bump allocations fill it to `0x81ffee80` with `0x1180` bytes left. The last allocation is `0x1b25e74` bytes at `0x804d900c`. Import does not call the bump. It writes the WAV payload into that allocation: 512 CPU byte stores at `0x60150a52` and 3,584 bytes through the host SD read path. The pool records the pointer at `0x804d900c` with 2048 frames. Playback with the audio callback running left the SHA-256 of those 4096 bytes unchanged, and the cursor did not move.

That is a real consistency result for one stock playback. It is not an Audio Lab acquisition result. `GA_RUN` was not run, because image `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` is not on disk and this phase cannot link it. File > Open Project reaches `/Beta` and stops on "Do you want to save the current project?". The load itself did not run. Delete Unused did not remove slot 0. A second import's channel pointer was not captured.

`A2JS0B_NATIVE_ACQUISITION_OFFLINE_SUPPORTED` and `A2JS0B_RESTRICTED_ACQUISITION_OFFLINE_SUPPORTED` would treat those gaps as closed. `A2JS0B_PROJECT_LIFECYCLE_BLOCKED` would ignore that the acquisition interval itself is untested. `A2JS0B_ALTERNATIVE_ACQUISITION_RECOMMENDED` would skip a project-load experiment that the stock emulator can still run.

## The experiment

On the stock image already used here, without a firmware rebuild:

1. Dismiss "Do you want to save the current project?" with the control the firmware treats as No.
2. Enter `/Beta`.
3. Read `0x20004d14` and `0x20004d18` before and after.
4. If slot 0 still names `0x804d900c`, keep the write watch and the checksum on that span. If the pointer changes, watch the new span only after the pool stores it. Do not follow a pointer the pool has dropped.
5. Record whether the cursor rewinds.

Separately, and only when the frozen session image is restored without a new link: repeat the span watch from before `begin` through the last PCM read, and through a cancel while `GA_RUN` is active.

## What stays blocked

A2J-S1, A2J-B, A2J-C, and P2. No deployment safety claim. Historical results stay as they were: `check_code` 0, emulator 43/43, scale and seed 44/44, G5C-2 81/84, eighth-lab 85/85, Apply 257/258 with the missing fixture, `identity_aba` 9/9 on the fixture-bearing card. The 49-case staleness suite was not run. 263/263 and 49/49 were not newly validated. No physical allocation was attempted.
