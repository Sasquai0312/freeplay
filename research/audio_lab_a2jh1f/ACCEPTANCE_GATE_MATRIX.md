# Acceptance gates

| Gate | Result | Class | Evidence |
|---|---|---|---|
| HF01 Baseline provenance | PASS | reproduction | Container `3840fb65…` matches A2J-H1D. Span 62,856. No source change |
| HF02 Previous project-load evidence | PASS | review | A2J-S0C gestures reused: File item 0, Open item 1, No on button 3, Open on button 9. Gamma PCM hash matches that phase |
| HF03 Native project menu | PASS | actual UI | Reached after closing the menu Genesis returns to. The earlier miss re-entered Genesis |
| HF04 Cancellation | PASS | actual UI | No leaves the browser up and the name as `Project`. Back then returns to the pattern screen |
| HF05 Project replacement | PASS | actual UI | `Project` became `Gamma01`, and in another session `Delta01`. Log: `Opening project` |
| HF06 Snapshot retirement | PASS | actual UI | Phase `DONE` becomes `CANCELLED` on leave, before the load |
| HF07 Preview retirement | PASS | actual UI | Valid and event count are 0 after leave and after reenter |
| HF08 Destination binding | PASS | actual UI | Hash `882377695` becomes 0 on leave and is still 0 in Gamma before a new preview |
| HF09 Stale Apply | PASS | actual UI | Apply in Gamma before a new preview toasts `Generate first` and does not change notes |
| HF10 Matching pattern and track | PASS | actual UI | Pattern 0 and track 8 in `Project`, `Gamma01`, and `Delta01`. Names and sample hashes differ. Stale Apply still refused |
| HF11 Confirmation | PASS | actual UI | Apply on an occupied matching preview sets confirm. Back clears it before the view exits. Leave then retires the preview |
| HF12 Recovery | PASS | controlled poke, then actual UI | Lock stays 1 across leave, Gamma load, and reenter. Apply stays blocked. The lock was not cleared |
| HF13 Fresh acquisition after replacement | PASS | actual UI | `s16.gar` preview in Gamma, hash `1813530031`, then Apply with `applied` 1 |
| HF14 Alternate transitions | PARTIAL | actual UI and static scan | Menu-while-open does not load a project. One direct init call at `0x60102b32` was not executed |
| HF15 Implementation and allocator | PASS | hash compare | Image unchanged. No allocator patch. No project hook |
| HF16 Deployment blockers | PASS | preserved | Allocator residual stays deferred and not waived. P2 stays blocked |

`/Nope` opened through the same Open key and cleared the project name. No separate failure dialog appeared, and no preview was live. That does not weaken HF06–HF09. It is not a second failure path.

The encoder turn in the error state left Genesis in that state and did not change tempo. File > Open Project was reached after Back. Back is not a repair of that residual.
