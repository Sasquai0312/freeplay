# Owner instructions

Installation stays blocked. These steps only check that the private parts join to the frozen diagnostic file. They do not copy anything to a Play+ or an SD card.

## Diagnostic file

1. Open the private folder: https://drive.google.com/drive/folders/1BQZm8WqXoShU97nM-fGu9cLq4et2OKe3
2. Download all seven files named `PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf.part001` through `part007` into one empty folder. Keep the names.
3. Put `reconstruct_p1_diagnostic.ps1` in that same folder.
4. In that folder, run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\reconstruct_p1_diagnostic.ps1
```

5. The script checks each part's size and SHA-256, refuses to overwrite an existing file, and refuses to write the card name `PlayPlus_FreePlay_01.ppf`. It prints `SUCCESS` only when the join is 4,270,809 bytes and SHA-256 `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100`.
6. Stop there. Do not rename the result onto a card.

## Recovery files, still required before any later install

Hash the stock file you would use. It must be `PlayPlus_v1.3.0.ppf`, 4,098,017 bytes, `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`.

Join the existing 0.2g parts in https://drive.google.com/drive/folders/1HA81B3kL9I8OQWcZL7Kn8lTLoJgBYnBh using the order in `RECOVERY_ARTIFACT_MANIFEST.md`. The join must be `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf`, 4,267,913 bytes, `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3`.

Reply with those two digests from the files on your machine. Until that confirmation, recovery verification stays open.

Do not build a substitute recovery image. Do not install the diagnostic.
