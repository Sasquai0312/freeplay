# Deployment dependency graph

An arrow means the tail must be settled before the head can be claimed. Confidence is about the edge, not about a wish to close it. Mandatory edges apply to every architecture. Architecture-dependent edges apply only where the label says so.

```mermaid
flowchart TD
  frames["SDRAM frames stay mapped during GA_RUN"] --> acquire["Acquisition reads those frames"]
  writer["No native writer during a chunk"] --> acquire
  acquire --> done["GA_DONE vel is the analysis"]
  cancel["Cancel stops the next step"] --> done
  done --> preview["Preview events"]
  dest["Destination hash"] --> apply["Native Apply"]
  preview --> apply
  tuple["Tuple recheck at Apply"] --> apply
  project["Project object still readable"] --> tuple
  leave["Leave tick"] --> drop["Preview dropped on view exit"]
  load["Project load that skips leave"] --> project
  voice["Voice holds the same frames"] --> writer
  malloc["DTCM malloc once, thread mode"] --> session["Session object"]
  irq["Vectors 116, 128, 129"] --> malloc
  session --> done
  reset["Detected reset clears cfw_ram"] --> session
  early["Undetected early warm reset"] --> session
  wrap["Millis wrap leaks objects"] --> session
  margin["204 byte margin"] --> patch["Any new check"]
  apply --> hw["Hardware readiness"]
  voice --> hw
  early --> hw
  irq --> hw
```

`tuple --> apply` is mandatory for Architecture A and is removed by Architecture B. `writer --> acquire` stays for A and B. `irq --> malloc` is mandatory for a device allocation claim and is not an edge into the PCM bytes. `load --> project` is untested; the arrow is a blocker, not a measurement.

## Cycles, and how a simpler architecture cuts them

There is no code cycle. There is a research cycle: live-bound identity wants a revision counter, the counter was not found, a fingerprint wants a proved lifetime, and the lifetime question expands until it includes every future editor. Architecture B cuts the post-completion half of that cycle. It does not cut `frames --> acquire` or `writer --> acquire`.

Allocator research and PCM research do not depend on each other. Reset research is shared by every design that keeps state in the session. Capacity recovery depends on a patch existing to measure. No patch is authorized.

## Edges

The same edges are in `DEPLOYMENT_DEPENDENCIES.tsv`.
