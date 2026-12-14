# Disposable project fixtures

The card is a copy of the hybrid emulator image. Gamma was already on that copy. Delta and Nope were added only on `/tmp/a2jh1f-vplay/sd.img`. No owner project was modified.

| Project | Role | SETTINGS SHA-256 | Sample |
|---|---|---|---|
| Boot project, name `Project` | Project A | not a `/Projects` folder; it is the workspace loaded by the boot snapshot | none in the pool at boot |
| `/Projects/Gamma`, name `Gamma01` | Project B | `d276e88bdbb92fa63eb6f8f7c0d51f947a49b1b573a9e8fd93dcd72cefc9dca3` | `000 gamma.wav`, 1,644 bytes, SHA-256 `6017375c90623ce662e438211a0a6c8b8f3de2a86855b7219531dd134263c71a` |
| `/Projects/Delta`, name `Delta01` | Second replacement, same pattern-length class | `a4ae704046193437f5748afe764c80f3f0679bfc040008c2ff89fcd18f7b00f3` | `000 delta.wav`, 1,644 bytes, SHA-256 `6c8986266e87e00dbf0f410698203b021ff58cf34c7ce306380979879801fbea` |
| `/Projects/Nope` | Load-failure attempt | 4 zero bytes | no sample |

Gamma's loaded PCM is the historical A2J-S0C span. After Open, slot 0 is named `gamma`, 800 frames, pointer `0x804d900c`, SHA-256 `a0aa500fae18361e762b7ec42f670a9497c0be899b6e0742976f37535fda3f78`.

Delta's sample is Gamma's waveform with byte 200 flipped, so the file hashes differ. Both SETTINGS blobs are 549 bytes and differ by the project name field (`Gamma01` versus `Delta01`).

Pattern and track identifiers are not stored as different numbers in these fixtures. The boot project and Gamma both report live pattern id 0 and Audio Lab track 8. Gamma's native pattern length is 16. The boot project's native length is 64. A matching pattern id and track id across these projects is an observed identity collision of the tuple, not evidence that the projects are the same project. The project name and the sample slot are what changed.

## Rhythm records

Audio Lab reads `/AudioLab/source.gar`. The records are the existing GAR1 fixtures.

| Record | SHA-256 | Use |
|---|---|---|
| `s64.gar`, 80 bytes | `6c69fcdf0e750c5f7ca6a7c6beeedc8096a2017163d46ff680d81e92b1e3d158` | Matching record for the 64-step boot project |
| `s16.gar`, 80 bytes | `3fd4e0063a60546431a9906bdfd3c6936c1b07a124ea1a573dee076527f1fe75` | Matching record for Gamma's 16-step pattern, written over the same directory entry after the load |
| `/AudioLab/mismatch.gar` | `1f109b631ff41d8c5bae6e3e952feb912da70c53fe7afea17a5c6a11a95403c3` | `s64.gar` with the checksum byte flipped. The loader does not read this path |

`genesis_audio_load` returns `GA_ERR_CHANGED` when the record's step count, tempo, or sensitivity disagrees with the request. That is a record mismatch, not a sample-content mismatch. The boot project cannot preview `s16.gar`, and Gamma cannot preview `s64.gar`. The swap is a fixture change between the two acquisitions. It is not a firmware change.
