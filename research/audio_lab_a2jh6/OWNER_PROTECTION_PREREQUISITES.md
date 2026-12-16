# Owner protection and recovery boundaries

**No physical owner action is requested or authorized.** This is a readiness inventory. It contains no device procedure. G01–G04 remain open. The near-term decision is whether to permit design, not whether the device is safe to use.

## Confirmed within scope

The P1B-R record and later owner clarification support a previous return to `1.3.0-FreePlay0.2g`, normal boot, display and controls, seven labs, sample playback, synthesis and external MIDI [O32]. The original card-file digest was never supplied. Neither the historical device nor its current installation was inspected in H6.

Read-only SHA-256 checks of existing owner-local files [S39] matched the expected artifacts.

| File identity | SHA-256 |
|---|---|
| Stock PlayPlus_v1.3.0.ppf | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| PlayPlus_FreePlay_Genesis_v0_2_Alpha2_Hardened.ppf and its local alias | `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3` |
| Frozen H4 research image, local only [S01] | `6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524` |

The rollback alias and the research build both use PlayPlus_FreePlay_01.ppf in different directories. The digests differ. Filename-only identification is unsafe [I39]. Two matching copies do not establish independent backup or boot recovery.

## Prerequisites before a future execution authorization request

| Dependency | Required evidence | H6 status |
|---|---|---|
| Baseline and identity | Correct model, applicable version, installation provenance, clean baseline and independently verified candidate identity tied to source, tooling and image digest. | File identities established. Device state, candidate selection and approval absent. |
| Restorable data | Current, complete SD and project backups, including related assets and settings, protected independently of test media. Proven restoration and identifiable last clean state. | A prior backup is historical context only. Current coverage and restore capability unverified. |
| Isolation | Disposable copy with no unique data, defined shared-settings boundary, no competing writers, no unintended downstream MIDI recipients and clear ownership of outputs. | Required. A disposable project alone cannot isolate other card contents or heap faults. |
| Recovery | Independently available verified rollback and stock artifacts, applicable supported recovery path for normal and unresponsive states, responsible support contact and explicit limits on what can be recovered. | Files confirmed. A successful ordinary rollback cannot establish emergency recovery or data preservation. |
| Observation quality | Bounded questions, reliable timestamps, baseline comparison, candidate and configuration identifiers, record of deviations and missing signals, evidence retention without relying on a potentially stalled device. | No physical capture or instrumentation qualified. |
| Escalation and authority | Named stop authority, escalation owner and support route, review of residuals and distinct written permissions for candidate, package and execution. | Outstanding. No execution authorization follows from planning. |

**Stop authority [I37, I38].** Any identity mismatch, unexpected restart, missing response, uncertain data ownership, unplanned write, recovery lock, unexplained musical output, observer interference or loss of trustworthy evidence invalidates continued progression. An unresponsive device is an incident. Further action would be suspended, external records and last known identities preserved, and the incident referred to the owner and qualified support for a separately authorized recovery decision. No automatic retry, forced reset, unapproved recovery mechanism or inference of safety from restored UI is permitted by this assessment.

There is no guarantee of physical recovery. If the protected data boundary or credible recovery route cannot be established, execution must remain blocked.
