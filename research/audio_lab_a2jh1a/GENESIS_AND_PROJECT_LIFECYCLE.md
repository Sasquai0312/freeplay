# Genesis exit, reentry, and project transition

The 16-step session applied a preview, then exercised leave and reentry through Back and the menu. No retire helper was called from the harness.

## Exit

| Step | Window mode | Snapshot | Preview valid | Destination hash | File opens |
|---|---|---|---|---|---|
| Preview up | Genesis | `GA_DONE` | 1 | captured | 0 on that click |
| Back from the preview | Genesis | still `GA_DONE` | 0 | cleared | 0 |
| Generate again | Genesis | still `GA_DONE` | 1 | new capture | 0 |
| Back, then Back | stock (mode 0) | `GA_CANCELLED` | 0 | cleared | 0 |

The first Back leaves Genesis only from the configuration state. From a preview it drops the preview and stays. The snapshot survives that Back. The second Back leaves the view. The following tick sees that the Genesis view is gone, retires the snapshot, clears the preview valid flag, and clears the destination hash.

## Reentry

Opening Audio Lab again found the snapshot still `GA_CANCELLED` and the preview invalid. Generate opened `/AudioLab/source.gar` once, read it, and published a new 16-step preview with the same seven events (gate 100, duration 480). The earlier visit's snapshot was not reused.

The native pattern written by the earlier Apply was still present. Exit retires the hybrid snapshot and the preview binding. It does not wipe the pattern that Apply already committed.

## Project transition

While Genesis is open, its input handler swallows the menu button. File, then Open Project, cannot be started from inside the view. That limitation is the same one A2J-S0C recorded and did not execute.

After Back had returned mode 0, the next Menu press (button 6) came back into Audio Lab instead of a stock File menu. The captured texts were the Audio Lab captions, and the window mode was Genesis again. A second attempt, after another leave, did the same.

`/Projects/Gamma` from the A2J-S0C card was copied onto this disposable card (the historical Gamma tree is 2,759 bytes). The copy completed. The Open Project path never reached it, so Gamma was not loaded and this run does not show whether a project load would invalidate the hybrid snapshot.

Project destination invalidation stays an open deployment blocker. It is not closed by the exit tick, and it is not closed by a retire call that this harness did not make.
