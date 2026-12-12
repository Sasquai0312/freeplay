# Diagnostic artifact manifest

One controlled candidate. Not a general release. Not installed.

| Field | Value |
|---|---|
| Filename | `PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` |
| Size | 4,270,809 bytes |
| Container SHA-256 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |
| Payload SHA-256 | `851dded86868448064679a26f60b0536f96786cc226e1af5bcd6242d89177c67` |
| Firmware version string | `1.3.0-FreePlay0.2h` |
| Hardware target | Polyend Play+ (`rt1062`), stock base Play+ 1.3.0 |
| Extension | 61,436 bytes at `0x60190b00` .. `0x6019fafc` |
| Feature margin | 2,052 bytes |
| Executable reserve | 2,048 bytes |
| Codegen | C1 `irmerge`. No Audio Lab |
| Expected Genesis configuration | Seven pre-Audio-Lab labs (Melody, Euclid, Arp, Turing, Markov, Mutate, Chords). Shift+Top on the config screen arms the heap line. Dismissal is the existing Back / leave path |

## Where the file is

| Copy | Path |
|---|---|
| Agent artifact (single file, not split) | `/opt/cursor/artifacts/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` |
| Working copy used by the offline suites | `/tmp/p1p-package/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` |

Both copies were compared and are the same bytes.

## Download limitation

A public or Drive download link was **not** created.

- The file is not in the git repository. Stock firmware and this candidate stay out of the public tree.
- The Drive upload tool caps one request at about 750 KB of binary. This file is 4.2 MB, so it cannot be uploaded as one object. Split parts would force the owner to reconstruct the file locally, which this phase does not require and does not publish.
- The single retrievable copy for this session is the agent artifact path above. If that path is not visible in the session UI, delivery is unavailable and the owner should not reconstruct the image from source in order to proceed.

Do not rename it onto an SD card during P1P.

Card name after a **future** authorization, and only then: copy the verified file to the card as `PlayPlus_FreePlay_01.ppf`. The bytes do not change when the name changes. The version string on boot must read `1.3.0-FreePlay0.2h`.
