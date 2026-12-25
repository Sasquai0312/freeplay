# GNI-0 risk register

| ID | Risk | Evidence | Effect if ignored | Mitigation before any GNI-1 build |
|---|---|---|---|---|
| R1 | Owner firmware file was not hashed | Named `PlayPlus_FreePlay.ppf` not found | Installed bytes may differ from the published 1.0.2 hash | Owner supplies the file; compare SHA-256 to `50003bdb…` |
| R2 | Fork main is 0.1 beta, Genesis images are 0.2h | `origin/main` `5835b33`; G6D `5fbdddf` | A port branched from the wrong tree will miss 1.0.2 hooks and hit old addresses | GNI-1 starts from upstream `217be18`, not from 0.2h |
| R3 | Fill has one extra parameter | `fill.c`, `pages.c` | Melody, Euclidean, chords, and Turing lose controls or revive the lab page | Decide the Shift-layer editor before coding generators |
| R4 | Fill applies immediately and seeds from the clock | `cfw_fill_apply`, `cfw_fillx_run` | Deterministic Genesis regeneration is lost | Define seed and repeat-apply behaviour explicitly |
| R5 | Randomize preview runs in the audio interrupt | `rnd.c`, `hooks.c` | A heavy Mutation preview can disturb playback | Keep preview to bounded per-step work; measure on hardware later |
| R6 | Markov Learn and Turing need persistent state | Portable headers; `mod_save` size assert | State lost on reload, or save layout broken | Keep both out of the first scope |
| R7 | Harmonize Major fallback can leave the track scale | `fill.c` `chord()` | Chord display marks `[-]` or playback disagrees with the filter | New chord generators use `cfw_scale_of` and the stock chord check |
| R8 | Genesis 14 scales versus stock 39 | `layout.h`, 0.2h `scale_name` | Track scales the generator cannot name | Generators consume native scale ids |
| R9 | Extension free space is estimated, not linked | Append 143,516 bytes; no `link.map` | A port may still collide with cave or verifier rules | First GNI-1 step is a no-feature link and map on 1.0.2 |
| R10 | `cfw_ram` is full | `DEVELOPING.md`, `slice.h` | Adding fields breaks the 256-byte contract | New state on the existing page heap or pool arena |
| R11 | Pool capacity is lower, long samples are partial | `hooks.c`, `stream.c` | Audio Lab reads the wrong PCM window | Separate Audio Lab rebase; do not fold it into Fill work |
| R12 | Settings → Controls = Stock | `settings.c` | Extra Fill types might appear while other FreePlay controls are stock | Specify the Stock-controls behaviour and test it |
| R13 | Three board images | 1.0.2 builds Play+ and both Plays | A Play+-only Genesis change can break the combined Play file | Declare Play+ 1.3.0 as the GNI-1 target, or budget all three |
| R14 | Licence notices omitted in a derivative build | `LICENSE`, `NOTICE.md` | Distribution fails MIT, OFL, and CC BY-SA duties | Carry the notices with any later firmware |
| R15 | Offline reading treated as hardware proof | This audit ran no device test | Musical and timing faults remain unseen | Owner hardware review stays a separate authorization |
| R16 | CAP2B materials absent | Search recorded in report 08 | Overlap with that track cannot be closed | Owner identifies the CAP2B location if the comparison is still required |
| R17 | Named upstream features hide behavioural gaps | Harmonize versus Chord Progression; MIDI FX arp versus offline arp | Features removed without equivalence | Keep the matrix classifications until tests show the same musical result |
| R18 | Qualified baselines edited by a later rebase | Tags and H5A branch | Loss of the accepted evidence trail | GNI-1 uses new branches; tags and H5A stay untouched |

## Residual uncertainty

The primary decision is partial because the extension seams are real and the product fit is incomplete. The risks above are the reasons it is not `GNI0_NATIVE_INTEGRATION_SUPPORTED`. None of them shows that native integration is impossible, which is why the decision is not `GNI0_NATIVE_INTEGRATION_BLOCKED`.
