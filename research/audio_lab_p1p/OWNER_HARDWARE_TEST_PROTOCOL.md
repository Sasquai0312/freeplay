# Owner hardware test protocol

This procedure is for a **later** review. It does not authorize installation during P1P. Do not copy the diagnostic onto the card, and do not boot it, until a separate written authorization says to install.

P2 and the Audio Lab allocation gate stay blocked. Measurements from this diagnostic do not authorize P2.

## Before any of the steps below

1. Read `RECOVERY_ARTIFACT_MANIFEST.md` and `OWNER_RECOVERY_PROCEDURE.md`.
2. The 0.2g recovery file must hash to `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3` (4,267,913 bytes). If it does not, stop. The preflash recovery gate is still open.
3. The diagnostic file must hash to `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` (4,270,809 bytes) and the version you expect on boot is `1.3.0-FreePlay0.2h`.

## Procedure (only after a separate install authorization)

1. **Verify hashes.** Hash the diagnostic candidate and both recovery files (stock `PlayPlus_v1.3.0.ppf` and the 0.2g image). They must match the manifest. Hash the copies you will actually put on the card, not a different download.
2. **Confirm the current firmware and back up the card.** The Play should still be on the known-working `1.3.0-FreePlay0.2g` image. Copy the current card `PlayPlus_FreePlay_01.ppf` off the card and hash it. If that hash is not the 0.2g digest, stop and identify the file before replacing it.
3. **Confirm install and rollback.** Rollback is `OWNER_RECOVERY_PROCEDURE.md`. The diagnostic, if authorized later, is copied to the card as `PlayPlus_FreePlay_01.ppf`. Keep the verified 0.2g file off the card, under its long name, so it cannot be confused with the diagnostic.
4. **Establish normal operation first.** Boot the current firmware. Confirm Genesis opens, a project loads, sample playback, internal synthesis, and external MIDI behave as they do today. Record that baseline. Do not install the diagnostic if this step fails.
5. **Install only after explicit authorization.** Power off. Replace only the firmware file. Do not edit projects or samples.
6. **Verify boot and existing behavior.** Version string must read `1.3.0-FreePlay0.2h`. Open Genesis. Lab+ still cycles Melody, Euclid, Arp, Turing, Markov, Mutate, Chords. Generate, cancel, and leave still behave as on 0.2g. If the version string is anything else, restore 0.2g and stop.
7. **Activate the heap diagnostic.** On the Genesis config screen, hold Shift and press Top. One line appears near the bottom, for example `n17 f57048 L54108Y`. There is no toast. Record the line exactly.
8. **Record readings** under the conditions in the matrix below. Use disposable copies of projects. Do not modify original projects or samples.
9. **Dismiss normally.** Press Back / leave Genesis the way you usually leave it. The line goes away with the screen. Genesis and the rest of the UI should look as they did before the diagnostic was armed.
10. **Verify normal operation** again: boot stays up, a project loads, playback and MIDI still work.
11. **Restore `1.3.0-FreePlay0.2g`** with `OWNER_RECOVERY_PROCEDURE.md` unless a separate decision says to leave the diagnostic installed. This protocol assumes restore.

## Abort and restore

Stop and restore the 0.2g image if any of these happen:

- A hash in step 1 or step 2 does not match.
- The version string after boot is not `1.3.0-FreePlay0.2h`.
- The device does not boot, or Genesis does not open.
- The diagnostic line reads `heap bad`.
- The UI does not return after dismissal.
- Audio, MIDI, or project load misbehaves in a way it did not in step 4.
- Any step asks you to change an original project or sample. Do not.

If restore of 0.2g fails, use stock `PlayPlus_v1.3.0.ppf` as `PlayPlus_FreePlay_01.ppf` and stop. Do not try a third firmware.

## What the line means

See the interpretation section in `P1P_CLOSEOUT.md`. Short form:

- `n` free-chunk count, `f` sum of free-chunk sizes in bytes, `L` largest free chunk in bytes, `Y` or `N` whether that largest chunk is at least 1264 bytes.
- `heap bad` means the probe refused the metadata. It is not a number.
- The line describes the heap of **this diagnostic firmware**, which does not contain Audio Lab.
- `Y` does not mean a later allocation will succeed.
- A quiet moment does not prove the allocator is safe against interrupts.
- A page of readings does not authorize P2.

## Measurement matrix

Do not fill the heap on purpose. Do not delete or overwrite original projects or samples. Repeated loads use disposable copies.

| Condition | What to do | Offline support | This protocol |
|---|---|---|---|
| Fresh boot, empty project | Boot, open Genesis, Shift+Top once, record the line, dismiss | Activation harness booted an empty emulated session and read `n17 f57048 L54108Y` | Supported. Safe to record if install is later authorized |
| Typical project with loaded samples | Load a **copy** of a normal project, then Shift+Top | Not run on hardware. Emulator did not load an owner project | Defer. Record only the line. Do not treat it as comparable to the empty-boot emulator numbers |
| Larger representative project | Same, on a larger **copy** | Not run | Defer |
| Repeated project loading | Load disposable copies several times, Shift+Top after each | Not run on hardware | Defer. Stop if a load fails or the UI stalls |
| Transport stopped | Stopped transport, Shift+Top | Emulated activation was idle / transport stopped | Supported as the same class of observation as the emulator capture |
| Internal sample playback | Play a sample from a disposable project, then Shift+Top | Not run while audio was playing (P1AS-F transport-active presentation was not tested) | Defer |
| Internal synthesis | A sounding internal engine, then Shift+Top | Not run while sounding | Defer |
| External MIDI | MIDI in or out active, then Shift+Top | Not run | Defer |
| Repeated diagnostic activation | Shift+Top again on the config screen | Emulator: repeated activation passed, line stayed consistent on that heap | Supported |
| Normal dismissal | Back / leave, then re-enter | Emulator: leave restored the UI; allocations on leave matched a leave with the diagnostic never armed | Supported |

"Supported" means the offline suites already exercised that class of UI action on this image. It does not mean the Play has been flashed. "Defer" means do not use that row to decide anything about Audio Lab. A reading may still be written down after a future install authorization, and it stays an observation of this diagnostic image only.
