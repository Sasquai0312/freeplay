# EVIDENCE_INDEX — A2J-H1G2

## Decision

`A2JH1G2_STARTUP_INITIALIZATION_FEASIBILITY_SUPPORTED`

## Artifacts in this directory

| Path | Role | SHA-256 |
|---|---|---|
| `evidence/reset_handler.disasm.txt` | Static Reset_Handler disassembly through hang | `d2a3f5c842c3436725762169a16a71d86fb368c79539bb630bf825a2b57057ac` |
| `evidence/startup_boundary_trace.json` | Synthetic early-miss boot PC hits + CFW retention | `2e9c2214ebe25dad9aa914f09533031d4a14177e34bc44d3fe083cdce5959210` |
| `evidence/startup_addresses.json` | Address table (bss/cfw/libc_init) | `1b326db6f6f51064173ec719bbb5aa1b88c1af4b95a18923ea23aebc97811a2a` |

Re-hash after checkout:

```bash
sha256sum research/audio_lab_a2jh1g2/evidence/*
```

## Key addresses

| Symbol / site | Address |
|---|---|
| Reset_Handler | `0x6003032c` |
| `.bss` clear store | `0x60030392` |
| `.bss` table `{dst,size}` | `0x600302dc` → `0x20002800`, `0x000389e0` |
| `__libc_init_array` BL (candidate) | `0x600303a0` (`20f1bcfa`) |
| `__libc_init_array` | `0x6015091c` |
| `cpsie i` | `0x600303a4` |
| `main` BL | `0x600303a6` → `0x600ad708` |
| CFW RAM | `0x20002700`..`0x200027ff` |
| `fw_millis` | `0x200064c8` |
| `cfw_ram_check` (hybrid image) | `0x6018f910` |
| `fw_audio_irq_on` | `0x600b1114` |

## Reproducible commands

```bash
# Unchanged hybrid (then shred PPF)
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh /tmp/a2jh1g2-wt /tmp/a2jh1g2-out

# Boundary trace sketch (VPlay): seed LAYOUT+stale pages+short alive; hook PCs listed above; run to ms>=2500
# Expect hit_order: reset → bss_store → libc_init_bl → libc_init_entry → cpsie → main_bl → cfw_ram_check → check_stamp
```

## Limitations

- Emulator synthetic warm-reset ≠ physical rear-reset validation.
- Unicorn PRIMASK reads were inconsistent with `cpsid` semantics; interrupt-mask claims rely on instruction order.
- No corrective stub was executed; feasibility is static + ordering evidence, not a measured post-fix span.
- Peripheral reset-status not adopted; limited literal scan only.

## Prior research (preserved, not merged)

- `research/audio_lab_a2jh1g/` — early miss / persistent pointer defect
- `research/audio_lab_a2jh1g1/` — marker ownership blocked
