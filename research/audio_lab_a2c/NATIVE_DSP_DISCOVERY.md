# R4 — Native DSP capability discovery

## Method

Source trace of FreePlay CFW sample slicer, waveform UI, modulation, and pages. Distinguish visualization/playback from PCM analysis primitives.

## Candidates

| Symbol / site | Purpose | I/O | Convention | Side effects | Memory | Context | Ownership | Confidence | Reusable analysis? |
|---|---|---|---|---|---|---|---|---|---|
| `cfw_draw_wave` (`sliceview.c`) | Min/max column waveform draw | `sample*`, display span | CFW draw | Display list only | Stack locals; reads `smp->ch[]` | UI draw | Sample pool RO | High | **No** — visualization |
| `cfw_env_gain` (`mod.c`) | ADSR-style gain curve for playback/UI | floats t,a,d,s,r → gain | C float | None | None | Audio IRQ + UI | Voice params | High | **No** — playback envelope, not onset/amp analysis |
| Pages VU / peak hold (`pages.c`) | Output meter from DMA buffer | live out peaks | UI | Reads `fw_audio_out` | Small UI state | Main/UI | Stock meter | High | **No** — and `fw_audio_out` forbidden as lab PCM source |
| Filter response draw (`pages.c`) | UI curve | page params | UI | Draw | — | UI | — | High | **No** |
| Slicer Points / start-end | Slice markers 0..32767 | user points | UI | May write slice metadata | UI heap objs | UI | Sample meta | High | **No** PCM analysis |
| FFT / YIN / autocorr / pitch / onset / tempo estimators in CFW | — | — | — | — | — | — | — | — | **Not found** |

## Search notes

Grep over `cfw/src` for fft, yin, autocorr, pitch estimation, onset, transient, zero-cross analysis did not yield reusable DSP primitives — only UI words (“Tempo”, “pitch” as MIDI note params in Genesis) and playback envelopes.

## Verdict

Stock/CFW code **does not** currently expose evidenced reusable functions for amplitude-envelope analysis, transient detection, pitch estimation, FFT, autocorrelation, or tempo estimation suitable for Audio Lab. Waveform paths are display-oriented. **Do not invoke** these as DSP substitutes without new evidence.
