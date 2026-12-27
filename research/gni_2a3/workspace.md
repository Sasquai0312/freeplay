# Genesis workspace ownership proposal

No persistent Genesis state was added. `cfw_ram` was not assigned. The candidate boot left the same arena occupancy as GNI-2A2.

## Measured arena

On the candidate boot snapshot, `cfw_app_pool` returned pool `0x2001b12c`.

| Field | Value |
|---|---|
| Sample data start | `0x804d900c` |
| Lowered capacity | 13578042 samples, 27156084 bytes |
| Pool used pointer | `0x804d900c`, empty project |
| Pool end after the capacity cut | `0x81ebee80` |
| Arena magic | `0x41524e41` |
| Arena used | 10680 bytes |
| Arena size | 65536 bytes |
| Arena free | 54856 bytes |
| Streaming reservation | `0x130000` bytes |

The used count is 8-byte aligned. The header start matches the sample-data start. `logs/arena.txt`.

The first probe walked project pointers and read unmapped memory. That walk is not the measurement. The recorded figures come from `cfw_app_pool` on the restored snapshot.

## Ownership

Temporary generation scratch belongs to the call that generates. It dies when that call returns.

| Scratch | Bytes | Owner for a later integration |
|---|---|---|
| `gen_rhythm` | 132 | Fill or preview call stack |
| 64 `gen_event` records | 768 | preview call stack, if the stack margin still holds |
| melody, arp, chord, Turing, Markov configs | 24 to 40 | call stack |
| `gen_mutate_req` | 56 | call stack |
| Markov learn scratch model | 292 | call stack, separate from the published model |

Persistent state is different. It must survive the next generate or the next boot.

| State | Bytes | Why it is persistent |
|---|---|---|
| `gen_turing` committed register | 100 | the next Turing preview reads it |
| `gen_markov_model` published or pending | 292 | learned style reads it |
| `gen_evo` lab session | 1096 | holds both Turing registers and three Markov models |

`cfw_ram` still has 88 unused bytes. That is too small for `gen_rhythm`, a Turing register, or a Markov model.

## Alternatives

Stack is the workspace for this experiment. Euclidean Fill keeps one `gen_rhythm` in `euclid_track`. The heap suite left at least 16384 bytes, the same floor as GNI-2A2.

The pool arena has 54856 bytes free. It is bump storage for one boot. `cfw_state_new` does not free a block. A request that does not fit falls back to stock `operator new`. Genesis admission must not use that fallback. This phase did not reserve arena bytes.

The sample pool itself is project sample storage. It is not a generator workspace.

## Admission and failure

- A Fill Euclidean request is admitted only after the existing track, selection, length, and pulse clamps.
- `gen_rhythm_euclidean` rejects a null output, zero steps, more than 128 steps, zero ticks, or more pulses than steps. The host check covered those five rejects.
- On a rejected generator status, `euclid_track` returns before writing a step.
- A later generator whose scratch does not fit the measured stack margin must be refused. It must not allocate from the arena fallback, and it must not write a partial destination.
- Turing, Markov learn, and Mutate stay refused until a persistent owner is authorized. Temporary stack cannot hold their lab contract.

The Euclidean experiment was admitted because its scratch is 132 bytes on the stack and the historical rotate-0 contract matches native Fill.
