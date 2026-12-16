# Preservation audit before H6

**Pinned commit** `521c339dbc28e4ac5fc234515cf01f2c1e4e73c4` on `codex/audio-lab-a2jh5b-mod-symbol-recovery`, with sole parent `0091111299f2f88efc744ed0d4ae8fe5ed4cf343`. The branch was pushed and the head of [draft PR #29](https://github.com/Sasquai0312/freeplay/pull/29) verified against that SHA. Its base is `cursor/audio-lab-a2jh5a-acceptance-gap-closure-3a35`. The connector could not create the PR. Publication succeeded using the authorized owner's locally authenticated GitHub CLI. No account-default change was needed.

## Integrity and publication [S01, S02, S03, S33–S36, S39]

1. The initial tracked diff was empty. The complete list of untracked changes was confined to the H5B evidence directory. The original local ZIP SHA-256 is `bd0d8406cf633deae4d6408933b350497c1c2934bccecaaace98cc9dc2d78038`. All 39 files matched the ZIP byte for byte. All 38 non-manifest entries matched SHA256SUMS. The local input hashes, including archived temporary harness copies, 45 effective-source size/hash entries, PPF, link map, snapshot, SD and three WAV hashes were checked without firmware execution.
2. The Git copy removes three host-specific absolute checkout prefixes in original.log. The original traceback digest was `56f0dbee076fa6154f11a1d315026dad18b9c1e716437ccfe48c20e01d391101`. The new digest is recorded in the committed manifest. The original archive remains untouched. No result text, fixture, predicate or matrix cell changed during publication. Statements in H5B describing an uncommitted branch refer to its original closeout.
3. The staged file set and entire staged blob contents were compared with the audited directory. All 39 files are UTF-8 research, logs or test-only diffs. No PPF, SD image, WAV, snapshot, object, toolchain, executable firmware, credential or implementation change was staged. No tracked change outside that directory. No production PR or merge.
4. H5B audit.py reapplied both diffs without invoking the emulator. It matched all 64 original check syntax trees, ordered check names, group totals and the 118 inherited rows including line endings. The only change from H5A is H5-A16. Its historical H5A columns remain BLOCKED. The H5B result field is PASS.

## Input and coverage review [N03, C03, S02]

A normalized comparison of original and recovered harness bodies found the following material differences. The seven groups split only at independent original boot boundaries. Each restore received an isolated copy of the original pre-baked SD. Within groups the original input sequences, delay values, control arms, target selection, thresholds and failure comparisons remain. The archived hashes identify the scripts that produced the logs.

| Affected checks | Equivalence conclusion |
|---|---|
| 1–20 and 22–57 | Original checks retained. Group selection and detail printing do not change targets. Playback, signed ranges, mapping isolation, clear/unmap, note-start diversity and UI/persistence controls ran on native paths. |
| 21, idle LFO | The missing getter was used only with index 0. The same raw word under the live validated Pages → Mod owner was read before and after the same 400 ms stopped interval. Stable no-time repeat, 18 native tick writes, matching final word and 128 raw Matrix reads across both indices constrain the substitution. No invalid-index claim. |
| 58–64, MIDI presets | One navigation input changed from row 6 to row 7 to address the same intended MIDI menu after the Genesis insertion. Row 6 reached Scales and failed all seven. The corrected route additionally required CC Mapping. All later edit, save and reload predicates stayed intact. |

The classification is functional equivalence for the original requirements. The unmodified harness still encounters the missing getter. No monolithic rerun is claimed. The interrupted duplicate verifier remains incomplete.

## Repeatable evidence checks

Run from the H6 checkout with the pinned ancestors available. These commands audit records only.

```bash
git diff --name-status 0091111299f2f88efc744ed0d4ae8fe5ed4cf343 521c339dbc28e4ac5fc234515cf01f2c1e4e73c4
(cd research/audio_lab_a2jh5b && sha256sum -c SHA256SUMS)
python3 research/audio_lab_a2jh5b/audit.py
(cd research/audio_lab_a2jh6 && sha256sum -c SHA256SUMS)
```
