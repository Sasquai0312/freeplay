# Owner recovery procedure

Use this only if a **later** authorization installed the diagnostic, or if a boot after that install is not the expected version. P1P itself does not install anything.

## Files

| Role | Name on disk | Card name | Size | SHA-256 |
|---|---|---|---|---:|
| Preferred rollback | `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf` | `PlayPlus_FreePlay_01.ppf` | 4,267,913 | `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3` |
| Stock rollback | `PlayPlus_v1.3.0.ppf` | `PlayPlus_FreePlay_01.ppf` | 4,098,017 | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Diagnostic (not a recovery image) | `PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf` | `PlayPlus_FreePlay_01.ppf` | 4,270,809 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |

The 0.2g digest is the published G6B.1 value. This phase did not re-hash that file. Confirm it before relying on it. See `RECOVERY_ARTIFACT_MANIFEST.md`.

## Restore the known-working FreePlay image

1. Power the Play off.
2. Hash `PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf`. It must be 4,267,913 bytes and `6b4ce1ae…3af3`. If not, stop. Do not write an unverified file.
3. Copy that file onto the card as `PlayPlus_FreePlay_01.ppf`, replacing the diagnostic file. Do not rename the diagnostic to 0.2g or the other way around.
4. Power on. The version string must read `1.3.0-FreePlay0.2g`.
5. Open Genesis and confirm the seven labs, a project load, playback, and MIDI behave as they did before the diagnostic install.

## If 0.2g will not boot

1. Power off.
2. Hash `PlayPlus_v1.3.0.ppf`. It must be 4,098,017 bytes and `535a903d…4876`.
3. Copy it to the card as `PlayPlus_FreePlay_01.ppf`.
4. Power on. Expect stock Play+ 1.3.0, without FreePlay Genesis.
5. Stop. Do not install another research image.

## Do not

- Do not generate or download a substitute recovery image.
- Do not keep the diagnostic installed because a measurement looked large.
- Do not edit projects or samples as part of recovery.
