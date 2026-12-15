# Active-state lifecycle across rollover

## Demonstrated effects

| Concern | Result |
|---|---|
| Mere object abandonment | **Yes** — six objects leaked per full session wrap |
| Preview correctly retired from CFW eligibility | **Yes** — after wrap, no Genesis UI root; old preview not reachable via pages→UI |
| Active native widget with obsolete extension ownership | **Not demonstrated** as a live Apply path; Bottom after wrap cannot use abandoned UI through CFW roots (A2H + H2-06/07) |
| Old state remains eligible via CFW roots | **No** |
| Clears recovery restrictions | **Yes — see recovery doc** (new UI starts unlocked) |
| Causes native destination write from abandoned preview | **Not observed** in H2-06/07/08/13 harness traces |
| Execution fault | **Not observed** |

## Scenario notes

- **H2-06 / H2-07**: Valid DONE snapshot/preview abandoned; CFW roots cleared; leak 6 560 B. Harness magic-scan may still *see* old `GEN1` bytes in RAM; production ownership uses `pages.genesis`, which is empty until reopen.
- **H2-08**: Confirm path partially exercised (`confirm_before=0` in this run — occupied confirm not always raised); wrap still zeros ownership.
- **H2-11**: Playback not uniquely proven; wrap still zeros. Result PARTIAL.
- **H2-12 / H2-13**: After wrap, new Generate works; Apply attempt changed step state (`changed=True`) without claiming toast-oracle parity here.

## Distinction

Demonstrated: ownership clear + heap leak + functional reopen.  
Hypothetical only: long-term heap exhaustion date, fragment nonlinearity, physical interrupt preemption during wrap.
