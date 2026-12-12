# Owner preflash procedure

This is the procedure to use **after** a separate message explicitly authorizes installation of this candidate. This file is not that authorization. Do not copy the diagnostic onto the card until that message exists.

Candidate: `PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf`  
Version after a successful install: `1.3.0-FreePlay0.2h`  
Size: 4,270,809 bytes  
SHA-256: `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100`

The first session measures the heap only while the transport is stopped, on a new empty project. Do not switch projects, play samples, run synthesis, or use external MIDI during that session. Do not press Generate or Apply. Do not edit an original project or sample.

Use the card copy already used for Genesis research images. Do not use the public FreePlay installer. The long download name stays on the computer. The card file the device lists is `PlayPlus_FreePlay_01.ppf`, in the card's `Firmware` folder. The drive letter is whichever letter Windows assigns. Below, `E:` is only an example.

PowerShell hash text may be any case. Compare the hex digits.

## 1. Final preinstallation checks

Stop if any line fails.

| Check | Required result |
|---|---|
| Separate install authorization | A written yes that names this candidate. This document is not that yes |
| Diagnostic file on the computer | 4,270,809 bytes, SHA-256 `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100`. Owner already reported MATCH |
| Stock file on the computer | `PlayPlus_v1.3.0.ppf`, 4,098,017 bytes, `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`. Owner already reported MATCH |
| 0.2g file on the computer | `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf`, 4,267,913 bytes, `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3`. Owner already reported MATCH. Keep it off the card, under that long name |
| Device before the swap | Settings → Firmware reads `1.3.0-FreePlay0.2g` |
| Card file before the swap | `E:\Firmware\PlayPlus_FreePlay_01.ppf` hashes to the 0.2g digest above. If it does not, stop and identify the file. Do not overwrite it |
| Stock file on the card | `E:\Firmware\PlayPlus_v1.3.0.ppf` is present and hashes to the stock digest. Leave it there |
| Backup | A copy of the card, including `Projects`, exists on a disk that is not the card. Copy the current `PlayPlus_FreePlay_01.ppf` off the card into that backup before replacing it |

## 2. Installation filename and location

| | |
|---|---|
| Computer name | `PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` |
| Card path | `E:\Firmware\PlayPlus_FreePlay_01.ppf` |
| File left beside it | `E:\Firmware\PlayPlus_v1.3.0.ppf` |

## 3. Copy and verify the card file

Power the Play off and put the card in the computer.

```powershell
Copy-Item .\PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf 'E:\Firmware\PlayPlus_FreePlay_01.ppf'
Get-FileHash -Algorithm SHA256 'E:\Firmware\PlayPlus_FreePlay_01.ppf'
(Get-Item 'E:\Firmware\PlayPlus_FreePlay_01.ppf').Length
```

Required: 4,270,809 bytes and `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100`.

Confirm `E:\Firmware\PlayPlus_v1.3.0.ppf` is still there. If the card hash differs, copy the backed-up 0.2g file back to `PlayPlus_FreePlay_01.ppf`, eject, and stop.

Eject the card from Windows (Safely Remove Hardware) and wait until Windows says it can be removed.

## 4. Installation

1. Insert the card and power on.
2. Settings → Firmware → Update Firmware. On some menus this is Main Menu → System Settings → Firmware → Update Firmware.
3. Pick `PlayPlus_FreePlay_01.ppf` and confirm.
4. The screen says the firmware is updating and not to power off. That is about 30 seconds. Leave the power and the card alone until the unit restarts itself.

## 5. Version after install

Settings → Firmware must read `1.3.0-FreePlay0.2h`.

Any other string is an abort. Roll back with section 11.

## 6. Boot and basic UI

On this first session:

- The unit boots to the normal screen.
- Menu lists Genesis.
- Open a **new empty project**. Do not open a project you intend to keep.
- Open Genesis. The config screen is up. The hint rows are visible (Turn, Shift+Turn, Click, Shift+Click).
- Leave the transport stopped.

Do not Generate, Apply, play a sample, start synthesis, send MIDI, or change projects.

## 7. Activate the diagnostic

On that config screen, hold Shift and press Top, then release Top.

One line appears under the hint rows. There is no toast. Example shape: `n17 f57048 L54108Y`. A refusal is the words `heap bad`.

| Mark | Meaning |
|---|---|
| `n` | Free-chunk count |
| `f` | Sum of those chunk sizes, in bytes |
| `L` | Largest free chunk, in bytes |
| `Y` | That chunk is at least 1264 bytes |
| `N` | That chunk is smaller than 1264 bytes |
| `heap bad` | The probe refused the metadata. No numbers |

The line describes this diagnostic firmware. It does not measure the Audio Lab firmware. `Y` does not mean a later allocation will succeed. A quiet reading does not prove the allocator is safe against interrupts. The reading does not authorize P2.

## 8. First reading, transport stopped

Record the line exactly, once, with the transport stopped on the empty project.

## 9. Repeat, then dismiss

1. Hold Shift and press Top again. Record the second line exactly.
2. Press Back until Genesis closes. The line is only drawn on the Genesis screen.
3. Open Genesis again. The line must be absent until Shift+Top.
4. Hold Shift and press Top once more if you want a third reading. Then press Back until Genesis closes.

## 10. Abort

Stop the session and roll back with section 11 if any of these happen:

- A hash in section 1 or 3 does not match.
- The update does not finish, or the unit does not boot.
- The version string is not `1.3.0-FreePlay0.2h`.
- Genesis does not open, or the config screen is not the screen you reached.
- The line reads `heap bad`.
- The line does not clear after Back, or the UI does not return.
- The unit misbehaves in a way it did not on `1.3.0-FreePlay0.2g`.

If the 0.2g rollback itself will not boot, use section 11's stock reset and stop. Do not install a third image.

## 11. Roll back to Genesis 0.2g

Do this after the readings, including when the session looked normal. This first session does not leave the diagnostic installed.

1. Power off. Put the card in the computer.
2. Hash `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf`. It must still be 4,267,913 bytes and `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3`.
3. Copy it to `E:\Firmware\PlayPlus_FreePlay_01.ppf`.
4. Hash that card file. Same size and digest. Leave `PlayPlus_v1.3.0.ppf` in `Firmware`.
5. Eject, insert the card, power on.
6. Settings → Firmware → Update Firmware. Pick `PlayPlus_FreePlay_01.ppf` and confirm. Wait for the restart. Do not power off during the update.

Settings → Firmware must then read `1.3.0-FreePlay0.2g`.

If that update will not boot:

1. Power off. On the computer, leave **only** `PlayPlus_v1.3.0.ppf` in `E:\Firmware`. Move every other `.ppf` off the card.
2. Hash the remaining file: 4,098,017 bytes, `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`.
3. Eject, insert the card, and press the small reset button on the back of the Play+.
4. Expect stock Play+ 1.3.0, without FreePlay. Stop.

A firmware update does not undo sequencer edits. The rear reset is not a guarantee if the bootloader itself is damaged.

## 12. After rollback

On `1.3.0-FreePlay0.2g`:

- Settings → Firmware reads `1.3.0-FreePlay0.2g`.
- Genesis opens.
- The seven labs are still there: Melody, Euclid, Arp, Turing, Markov, Mutate, Chords.
- Sample playback, internal synthesis, and external MIDI still behave as they did in the P0 baseline.

Use a disposable copy if you load a project for those checks. Do not edit an original project or sample.

## 13. Results to send back

```
Install authorization cited:
Card file before swap matched 0.2g (yes/no):
Card file after diagnostic copy matched d2a869cb (yes/no):
Version after install:
Boot and Genesis config screen (pass/fail):
Transport during the readings: stopped
Empty project (yes/no):
Line 1:
Line 2:
Line 3 (if taken):
Dismissal cleared the line (yes/no):
Abort triggered (yes/no, which):
Rollback version:
Post-rollback Genesis (pass/fail):
Post-rollback playback / synth / MIDI (pass/fail):
```
