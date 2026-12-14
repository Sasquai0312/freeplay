# Source-selection alternatives

Three product designs were compared. None is approved by this phase. F-C is the only one with a source identity that the existing evidence can state.

## F-A: file associated with a loaded sample

A pool entry stores a name at `+0x14`. It does not store a path. Import creates a workspace copy under the project sample folder, and the browser lists `/Samples` alphabetically rather than by identity.

S0C already showed the identity failures:

- One Load Wav gesture created two pool entries with the same payload.
- Delete Unused rewound the cursor, and the next import reused the freed address.
- Opening Gamma replaced the bytes at slot 0's pointer. The pointer and the slot stayed. The name changed because the project changed, not because a path field was updated.
- `samplesMetadata` on the disposable card was not a file list.

A filename plus a slot index does not identify source content. Rename, replace, a project-local copy, a missing card file, and a later import can all leave the loaded bytes different from the file a reconstructed path would open. F-A is not a reliable source.

## F-B: explicit selection through the native browser

The stock Load Files browser and the Open Project browser exist and were driven in S0C. No callback that returns the selected path to an extension was found. The browser owns the selection internally.

While a Genesis view is alive, `cfw_genesis_input` returns 1 and the stock handlers return before their normal action. That interaction during acquisition was NOT_TESTED (S0C PL12). Returning from the browser therefore has no demonstrated effect on Audio Lab state, and it is not safe to assume the state survives.

A new browser is not authorized. F-B needs a verified selection result that this image does not expose.

## F-C: a documented source directory

A fixed directory outside the project sample folders, with a documented filename, does not need a browser and does not need a pool entry. The traced project loader builds paths under the opened project. The traced importer writes the current workspace samples. Neither path is an unrelated directory such as `/AudioLab`.

The minimum selection is one constant path. A directory listing through `fw_f_opendir` / `fw_f_readdir` is available if a later phase needs to show more than one file, and it is the same service `delproj.c` already uses. That listing is not required for a first reader.

F-C is easier, and that is not why it is preferred. It is preferred because F-A has no path to trust and F-B has no result to receive. The workflow restriction is part of the proposal: the user places a WAV in the documented directory. A missing file is an open failure, not a fallback to the pool.

## Comparison

| | F-A | F-B | F-C |
|---|---|---|---|
| Path available | No | Not returned to Genesis | Constant, documented |
| Survives project load | No. Load replaces pool bytes | Untested | The traced loader does not open an unrelated directory |
| Touches native sample storage | It starts from a pool entry | No, if the browser only returns a path | No |
| New UI | No | Would require browser ownership that is not verified | No |
| Identity | Filename and slot are not identity | Would be the selected file, if a result existed | The opened file, checked by the envelope |

Recommendation for a later implementation phase, not an approval: F-C.
