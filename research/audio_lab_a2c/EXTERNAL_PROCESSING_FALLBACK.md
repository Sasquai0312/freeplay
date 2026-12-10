# R9 — External processing fallback

## Role

Fallback if native resource gates stay unresolved. **Not** a replacement for the owner’s on-device goal. No production companion app built in A2C.

## Host workflow (A1 already provides)

1. Select WAV  
2. Analyze (`al_analyze` / CLI)  
3. Generate MIDI-compatible events  
4. Preview on host  
5. Export SMF (host tooling path from A1 mapping docs)  
6. Transfer into Genesis via a **separately verified** mechanism — TBD

## Native import / MIDI recording

| Capability | Evidence | Suitable for lab ingest? |
|---|---|---|
| Sample import (`fw_import_files` / export.c) | WAV/sample files into pool | Audio in — not MIDI event import |
| Native SMF / MIDI file import | **Not found** in docs/CFW search this phase | **Do not claim** |
| Native MIDI Apply microtiming | Unsupported (prior phases) | N/A |
| External MIDI out | Prior: initial destination external MIDI only | Possible host→device live notes — unverified lab path |
| Pattern write from host file | Not established | UNKNOWN |

**Host SMF export does not establish native MIDI file import.**

## When to use

If R1+R2 cannot be closed for any native candidate, keep A1 host engine as the transcription tool and research a verified event-transfer path as a later phase — without blocking compact-native research.
