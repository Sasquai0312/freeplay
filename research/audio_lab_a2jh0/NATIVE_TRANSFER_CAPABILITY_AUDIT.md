# A2J-H0 native transfer capability audit

The question is whether the stock Play+ 1.3.0 image already has a way to bring an external transcription onto the device. The search used the mapped symbol file, the FreePlay sample-export source, and a decode of the stock Intel HEX container for a short list of literals. It did not disassemble new subsystems.

## H-A. MIDI file or pattern import

The stock container, decoded to 1,444,452 bytes, contains eight `MIDI` strings. They are the menu label, external MIDI clock, MIDI In Jack, MIDI In USB, MIDI Out Jack, MIDI Out USB, and MIDI DIN Test. The decoded image contains no `.mid`, `.midi`, or `MThd` bytes.

Mapped calls that move musical data:

| Symbol | Address | What the existing research and the symbol comment establish |
|---|---|---|
| `fw_import_files` | `0x600ccea1` | Loads named files into the sample pool. `cfw/src/export.c` writes 16-bit `.wav` slices and then calls this importer. |
| `fw_pattern_switch` | `0x600db229` | Switches a pattern already in the project, mode 1 at the next step or mode 2 at the track end. |
| `fw_file_open`, `fw_file_read`, `fw_file_close` | `0x600aa8d1`, `0x600aa921`, `0x600aa895` | General FAT wrapper. Callers in the mapped image are sample and project file users, not a transcription importer. |

The Genesis SMF writer lives in host `genesis/tools/smf_export.c`. The extension source list does not compile it. Host SMF export does not create a device importer.

Stock firmware therefore provides MIDI ports, a MIDI clock setting, sample-pool WAV import, and in-project pattern switching. It does not provide a MIDI-file import that could receive an externally transcribed pattern without additional firmware.

## H-D. An existing path for a compact transcription record

| Mechanism | Can it deliver `vel[64]` or a note list? |
|---|---|
| Sample import | It delivers PCM into the pool. A rhythm record is not a sample, and the importer is the path whose lifetime and project behavior A2J-S0C already bounded. |
| Pattern switch | It selects a pattern the project already holds. It does not read an external transcription. |
| USB MIDI in | The stock strings name a MIDI input. Prior phases observed USB MIDI transmit as a stub in the emulator and did not establish a file or snapshot ingest. Live notes are not the Audio Lab preview buffer. |
| Project open | Opens a project. No field in the mapped Audio Lab session is a documented slot for an external analysis record. |
| General `fw_file_read` | The call exists. A new caller that understands a transcription record would be additional firmware. This phase linked that caller only as a shredded measurement model. |

H4 was not linked. There is no supported mechanism to measure.

## What a small read would still depend on

A one-shot read of an 80-byte record uses the same `fw_file_open` that allocates a 592-byte `FIL` from the heap, the same close rule, and the same storage stack. A short file does not prove that the read completed, that the card stayed inserted, or that the allocator was free to take the `FIL`. Those dependencies are listed in `REMAINING_DEPENDENCY_MATRIX.md`.
