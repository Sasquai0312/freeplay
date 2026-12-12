# PPF packaging report

## What was packaged

One diagnostic candidate, produced by the established FreePlay packer (`cfw/tools/build.py` via `research/audio_lab_p1asr/tools/p1asr_build.sh present`) and then copied without re-encoding.

`PPF.save()` writes `self.text` unchanged. A second encode of the same text would be the same bytes. The candidate is a byte copy of the rebuild that already matched the frozen container hash. No executable byte was rewritten during the copy.

| Field | Value |
|---|---|
| Filename | `PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` |
| Size | 4,270,809 bytes |
| Container SHA-256 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |
| Working copy | `/tmp/p1p-package/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` |
| Agent artifact copy | `/opt/cursor/artifacts/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` |
| Git | not committed |

Build output name inside the packer is `PlayPlus_FreePlay_01.ppf` (`target.json` `output`). Renaming the file does not change its bytes. The card name used by the device, if a later authorization installs it, is still `PlayPlus_FreePlay_01.ppf`. This phase does not install it.

## Checks

| Check | Evidence |
|---|---|
| Play+ target | Build report: Device `Polyend Play+`. Image `rt1062` |
| Stock 1.3.0 base | Input `PlayPlus_v1.3.0.ppf` SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Structure | 14,797 data bytes changed in 1,016 existing HEX records. 3,840 new data records inserted. All other lines identical |
| Extension placement | New records at `0x60190b00` .. `0x6019fafc` (61,436 bytes). Header symbol `cfw_ext_header` at `0x60190b00` |
| Entry points | Version literal `0x600c83f0` → `cfw_version` `0x60190370`. Type-9 paint: `cfw_wave_render` `0x6018d19d` jumps to `cfw_genesis_render` `0x6019cffd`. Menu root `0x600c9820` → `cfw_menu_build_root` `0x6018cafd` |
| Integrity metadata | HEX record checksums are inside the container hash. Production `verify.py` is unmodified (`30019d8d…adc3d`) |
| Packaging boundaries | Build report: bytes outside cave and hooks = 0 |
| Unintended modifications | Container hash equals the frozen validated image. Replay of `patch.json` equals the packaged `PPF.text` |
| Production verifier | See `FINAL_OFFLINE_REGRESSION.md` |
| Audio Lab absent | Decoded extension contains no `genesis_audio`, `LAB_AUDIO`, or `Audio Lab` |

Version string inside this candidate: `1.3.0-FreePlay0.2h`.

That string identifies this diagnostic image. It is not the recovery image `1.3.0-FreePlay0.2g`.

## Executable bytes

Packaging did not require a change to executable firmware bytes. The packaged file, the rebuild, and the frozen hash are the same container. No owner stop for a byte change.
