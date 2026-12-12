# A2J implementation recommendation (planning only — do not implement)

Capacity context from C2-R:

| Path | Feature margin |
|---|---|
| Retain C1 (A2I) | **+20 B** — too tight for meaningful safety code |
| Hypothetical C2 after separate verifier acceptance | **+840 B** — could fund a narrow A2J slice; **not authorized here** |

## Deployment-critical residuals (priority order)

1. **Allocator concurrency / GPT1+USB reachability** — device allocation gate BLOCKED. Need new evidence method (not exhausted static reopen) or safe containment that does not broad-mask IRQs or patch `_malloc_r` locks without proof.
2. **Early warm-reset / stale pointer safety** — deployment blocker; must detect invalid session/owner pointers after reset without relying on routine power-cycle as the fix.
3. **Sample lifetime / ABA containment** — Apply binding exists; ABA unexcluded; consider conservative reject paths when pool identity cannot be proven.
4. **Cold-boot recovery disclosure for deferred rollover leak** — verify ordinary cold boot restores allocation state; document alpha limitation; no unverified free.

## Planning constraints

- Do not begin A2J until owner authorizes after C2-R / packaging decisions.
- Prefer unchanged verifier + C1 unless a separately validated verifier extension is explicitly accepted.
- Do not trade reserve or remove labs for safety patches.
- P2 remains BLOCKED until concurrency and warm-reset are addressed under an authorized plan.
