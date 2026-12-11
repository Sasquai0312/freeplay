# Stock firmware provenance (A2E-R)

Result: **recovered and verified**. The authentic Polyend Play+ 1.3.0 stock image is available to
the research harness. It is proprietary and is **not committed**: `.gitignore` line 2 (`*.ppf`)
ignores it, and `research/audio_lab_a2e/.gitignore` repeats the rule.

| Item | Value |
|---|---|
| File | `PlayPlus_v1.3.0.ppf` at the repository root (the path `cfw/targets/playplus-1.3.0/target.json` `"input"` expects) |
| Size | **4098017** bytes (expected 4098017) |
| SHA-256 | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Expected SHA-256 | the same value, recorded independently in `research/g5c_3/01_candidate_integrity.md`, `research/g6b1/06_runtime_and_integrity.md` and `research/g5e/01_frozen_baseline.md` |
| Source | Owner's Google Drive, file id `1wR6f37kFQFMy3T5wpjqwKtUq0bwFdyGD`, name `PlayPlus_v1.3.0.ppf`, modified 2026-11-25 13:06:15 MST (UTC-7) |
| Recovery | Downloaded through the authorised Google Drive integration as base64, decoded locally, then verified by size and full SHA-256 before any use |
| Reset vector | SP `0x20060000`, PC `0x6003032d` (from `tools/stock_allocator_static.py`) |
| Version substitution | None. Only this exact image was used. |

## Verification

```bash
make -C research/audio_lab_a2e stock-verify
# or
sha256sum PlayPlus_v1.3.0.ppf && stat -c %s PlayPlus_v1.3.0.ppf
git check-ignore -v PlayPlus_v1.3.0.ppf     # .gitignore:2:*.ppf
```

## Derived artifact (emulator only, not committed)

The existing G6D release image was rebuilt from this stock image in the isolated G6D worktree
(`/tmp/freeplay-g6d` @ `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c`):

```bash
cd /tmp/freeplay-g6d && cp <repo>/PlayPlus_v1.3.0.ppf . && \
  CFW_SKIP_LLD=1 python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out /tmp/a2e-g6d-build
```

| Item | Value |
|---|---|
| Output | `/tmp/a2e-g6d-build/PlayPlus_FreePlay_01.ppf`, 4270359 bytes |
| SHA-256 | `b2150cebc8d5744bbcaaa280301ed550c9d66a5db8abb18e874fe0a1334c9121` |
| Match | Byte-identical to the G6D release hash recorded in `research/g6d/00_executive_summary.md` |
| Build's emulated suite | "Emulated end-to-end tests, image rt1062 (Unicorn, real stock + CFW code): 43/43 passed" |

This is a reproduction of an already-released image, used only as the emulator's boot image. It
contains **no Audio Lab code**. No new firmware package was produced, and nothing was flashed or
committed. The A2E harness exists only in emulator memory (see `VDEV_FIDELITY_BOUNDARIES.md`).

## Owner action if the file is ever missing

Place the exact stock `PlayPlus_v1.3.0.ppf` (4098017 bytes, the SHA-256 above) at the repository
root and run `make -C research/audio_lab_a2e stock-verify`. Do not substitute another version.
