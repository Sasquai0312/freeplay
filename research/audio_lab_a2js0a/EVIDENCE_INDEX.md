# Evidence index

| Item | Value |
|---|---|
| Decision | `A2JS0A_NATIVE_OWNERSHIP_PARTIAL` |
| Next action | Targeted acquisition mechanism validation |
| Parent | `8ad501293ae9dd7c3c2c9774f7f8d543377accd0` |
| Implementation image | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` |
| Stock PPF | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Disassembler | Capstone 5.0.7 through `cfw/tools/imgtool.py`, base `0x60030000` |
| Arena object | `0x20004d10` |
| Cursor / remaining | `0x20004d14` / `0x20004d18` |
| Snapshot pair | `0x81ffee80` / `0x1180` on both A2J-A snaps and on the other `/tmp` snaps that contain DTCM |
| Allocate / reset | `0x600ab610` / `0x600ab63c` |
| Boot reset call | `0x600ad756` |
| Voice read | `0x60112eae`, 128-frame loop |
| Edit lock depth | `0x2001daf4` |
| IRQ off / on | `0x600b1120` / `0x600b1114` |

## Commands

Stock hash:

```
sha256sum /tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf
```

Disassembly, from `cfw/tools`:

```
python3 imgtool.py /tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf 0x60030000 dis 0x600ab604 +0x50
python3 imgtool.py /tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf 0x60030000 dis 0x600ad708 +0x60
python3 imgtool.py /tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf 0x60030000 dis 0x60112e80 +0xe0
```

The direct-edge scan walked every even address in the stock image, decoded one instruction, and counted `bl` / `blx` / `b.w` immediates equal to `0x600ab63c`. The count was one, at `0x600ad756`. A full linear `instructions()` sweep is misaligned inside IT blocks and was not used for that count.

## Limitations

- No production change, no link, no PPF, no packaging, no hardware, no flash.
- No allocator patch, no interrupt mask change, no edit-lock acquisition, no PCM dereference.
- PO1 through PO12 were not executed as a suite.
- Historical results stand: Apply 257/258 with the missing fixture, `identity_aba` 9/9 on the fixture-bearing card. 263/263 and 49/49 were not newly validated.
- Pull request creation may be refused because this agent is not a collaborator. The compare URL is recorded in the follow-up commit when that happens.
