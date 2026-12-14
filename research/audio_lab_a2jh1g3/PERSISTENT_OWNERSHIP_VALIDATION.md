# PERSISTENT_OWNERSHIP_VALIDATION — A2J-H1G3

## Startup-only wrapper

`cfw_reset_init` is reached only via the Reset_Handler BL. Ordinary `cfw_ram_check` paths do not call it.

## Ordinary repeated checks

`evidence/ordinary_checks.json`: after first check publishes ownership, subsequent checks keep the same `pages` pointer and only advance `alive_ms` — no unnecessary clear of current-lifetime owners.

## Runtime retirement

Unchanged: leave-tick / preview retirement remain separate. This correction is startup initialization only.

## Gate HG3-A14

**PASS** (emulator ordinary-check trace)
