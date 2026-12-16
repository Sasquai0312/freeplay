# Environment and reproduction

PR #28 was fetched into a fresh WSL Git repository in work/freeplay. WSL Ubuntu 22.04.3 initially lacked clang, llvm-nm, pip and pyelftools. Neither Cursor's /tmp/freeplay-g6d nor its H4/H5 worktrees, PPF, map, ELF objects, IR, relocations or snapshots were present there. An initial ephemeral worktree disappeared across WSL sessions. Only the persistent /var/tmp/h5benv/wt2 reconstruction was accepted.

The owner file was in Downloads/PlayPlus_v1.3.0(1)/PlayPlus_v1.3.0/PlayPlus_v1.3.0.ppf. The detached tree copy matched the input SHA. Clang and LLVM 18.1.3 from Ubuntu noble were extracted locally with their loader and libraries, without a system upgrade. The relocated Clang required its bundled 18/include directory on C_INCLUDE_PATH for stddef.h. Python 3.10 used local pyelftools 0.33, Capstone 5.0.9, Unicorn 2.1.4, numpy 2.2.6, Pillow 12.3.0 and Keystone 0.9.2. No external emulator media was needed. pyfat generated the disposable FAT32 SD.

The helper's fallback text insertion gave 69c289926d80ce338ee6b951546af006017788a1f803aaca7ca2465b4554e523 for genesis_ui.c. That attempt also lacked pyelftools. A fresh G6D tree using the explicit patch instead matched 1b0a313f0131e5da1f7f72be313f57768b4189fa12834239559800696a0eb93f. All 45 size/hash rows (39 distinct files) passed. The manifest does not hash every tool or engine file. The pinned overlay recipe and final PPF hash provide additional checks. inputs.sha256 records tool and intermediate identities.

## Rebuild from the pinned checkout

Use an empty working directory D outside the research folder, with absolute STOCK_PPF set to the owner's verified file. Use native Clang/LLVM 18.1.3 on PATH and the Python dependencies above. The preparation prefix ends before H2A's output creation and build. Only H4 is built.

```bash
git fetch --depth=1 origin 5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c
export G6D_GIT="$PWD" STOCK_PPF
R="$PWD/research"
sed '/^mkdir -p .*OUT/,$ d' "$R/audio_lab_a2jh2a/tools/a2jh2a_build.sh" > "$R/audio_lab_a2jh2a/tools/prep.local"
bash "$R/audio_lab_a2jh2a/tools/prep.local" "$D/wt2" "$D/base"
git -C "$D/wt2" apply "$R/audio_lab_a2jh4/tools/a2jh4_err_encoder_swallow.patch"
awk -F '\t' '$2=="effective_source" || $2=="worktree_file" {print $4"  "$1}' "$R/audio_lab_a2jh5/EFFECTIVE_SOURCE_MANIFEST.tsv" > "$D/source.sha"
(cd "$D/wt2" && sha256sum -c "$D/source.sha")
export CFW_EXT_CODEGEN=irint CFW_EXT_CFLAGS=-fno-jump-tables CFW_SKIP_LLD=1
C2A_KEEP_PPF=1 bash "$R/audio_lab_a2jh4/tools/a2jh4_build.sh" "$D/wt2" "$D/build2"
P="$D/build2/PlayPlus_FreePlay_01.ppf"
E="$R/audio_lab_a2jh5b"
PYTHONPATH="$D/wt2/cfw/tools:$PYTHONPATH" python3 "$E/inspect_link.py" "$D/build2"
```

## Mod only

Use a clean disposable test checkout and fresh VPLAY_DIR. In this run the original harness generated its three deterministic Waves before the reset boot. No GAR or project fixture replaces the required Mod WAV card. The original staging run stops at the expected lookup error. Hash the PPF, map, snapshot and card together before reuse. The new run used copies of the same pristine SD made before each restore. No post-restore host edits to FAT.

```bash
export VPLAY_DIR="$D/vplay"
mkdir -p rebuild/export
awk 'BEGIN{print "address\t_\t_\t_\t_\tname"} NF==2 && /^0x/{print $1"\t_\t_\t_\t_" "\t"$2}' "$D/build2/link.map" > rebuild/export/functions.tsv
python3 -u cfw/tests/vdev_mod.py "$P"
sha256sum "$VPLAY_DIR"/mod/{*.snap,sd.img,wavs/*}
VPLAY_DIR="$D/control" PYTHONPATH="cfw/vdev:$PYTHONPATH" python3 "$E/ownership.py" "$P"
patch -o cfw/tests/h5b_group.py cfw/tests/vdev_mod.py < "$E/groups.patch"
patch -o cfw/tests/h5b_cc.py cfw/tests/h5b_group.py < "$E/cc.patch"
python3 -u cfw/tests/h5b_cc.py "$P"
```

For isolated repetitions use H5B_GROUP=1 through 7 individually. A single group never qualifies as the entire gate. The original row-6 control uses group 7 before applying cc.patch. harness.patch records the earlier ungrouped instrumentation, an alternative to groups.patch. Do not stack it with groups.patch.
