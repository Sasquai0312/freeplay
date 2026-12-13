# Baseline provenance

Research branch: `cursor/audio-lab-a2js0-snapshot-acquisition-3a35`

Parent: A2J-D0 tip `3547cef3937087740a93a7d1748edc7057ae768d` on `cursor/audio-lab-a2jd0-dependency-audit-3a35`.

This phase adds documents under `research/audio_lab_a2js0/` only. Frozen implementation and research baselines are unchanged.

| Baseline | Commit | Role |
|---|---|---|
| Frozen C2-A | `cf73079b8c874903039c9542d7430ddce1dce9f3` | Production candidate before the session correction |
| A2J-A | `b964341e8635642cece9f521f7dd39a164791278` | Session lifecycle correction |
| A2J-A2 | `f901a3434f498f3a5b77fdc9124d9b34c014de89` | Source-integrity evidence |
| A2J-D0 | `3547cef3937087740a93a7d1748edc7057ae768d` | Dependency audit this branch starts from |

Current implementation image SHA-256, reconstructed in A2J-A and shredded after A2J-A2:

`74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c`

That image was not rebuilt here.

| Resource | Measured value | Source |
|---|---|---|
| Extension | 63,284 bytes | A2J-A linked image |
| Remaining feature capacity | 204 bytes | Ceiling 63,488 minus 63,284 |
| Required reserve | 2,048 bytes | Unchanged. Not reduced |
| Persistent session | 1,256 bytes | `sizeof(struct genesis_audio)` on Thumb |
| Required allocator chunk | 1,264 bytes | Aligned 1,256 plus the 8-byte nano-malloc header |

Verifier SHA-256, unchanged:

`30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`

Stock PPF SHA-256, not modified:

`535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`

Session patch SHA-256, not modified:

`2bbd4574215a29080724556e3fabfcab029f5915a094d5f8ccc4037a5851220d`

`research/audio_lab_a2ja/src/a2ja_session.patch`

Production build flags that produced the image, recorded and not re-run: `c2noj_keep`, `CFW_EXT_CFLAGS=-fno-jump-tables`, `CFW_SKIP_LLD=1`. The image reports `1.3.0-FreePlay0.2h`.

Layout check used in this phase, host only, no firmware link:

```
clang --target=thumbv7em-none-eabi -mfloat-abi=soft -mcpu=cortex-m7 \
  -std=c11 -ffreestanding -c
```

Clang 18.1.3. The compiled `sizeof(struct genesis_audio)` is 1,256 and `_Alignof` is 8, matching the linked object. Soft-float versus hard-float does not change these field sizes. The check was not a firmware image.
