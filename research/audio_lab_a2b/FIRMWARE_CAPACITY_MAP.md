# Firmware capacity map (Play+ 1.3.0 / G6D tip accounting)

## Baseline-versus-candidate

| Region | Capacity | Occupied (0.2h tip) | Free | Candidate Audio Lab core |
|---|---:|---:|---:|---|
| Extension | 65 536 | 61 276 | 4 260 | Needs ≥5686 — **no fit** under reserve policy |
| Protected reserve | 2 048 | 0 of reserve | must keep | Do not spend |
| Feature budget | — | — | **2 212** | **Insufficient** |
| Cave | 16 384 | 15 910 | 474 | Far too small |
| CFW RAM | 256 | 256 | 0 | Scratch unfit |

Evidence: `research/g6d/00_executive_summary.md`; `target.json` ext/cave/ram; A2B Thumb objects.

## Boundaries

- Ext: `CFW_EXT_BASE` `0x60190B00`, max `0x10000` (`target.h`)
- Ext limit address `0x601a0b00` (`target.json`)
- Image end before ext: `0x60190a64`
- Bootloader below `0x60030000` — untouched by patches

## Overlap / integrity

- Ext header magic `CFWX` / `0x58574643` must remain intact (`cfw_ext_ok`)
- Hooks only at documented `target.json` addresses
- Verifier expects no changed bytes outside cave+hooks for production builds

## Policy

Do not assume blank flash is allocatable without rebuild evidence. Do not overwrite native code to force fit.
