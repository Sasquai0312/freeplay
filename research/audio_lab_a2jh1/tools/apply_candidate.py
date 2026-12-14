#!/usr/bin/env python3
"""Install the A2J-H1 prototype into a patched A2J-A worktree.

Drops the on-device rhythm engine. Replaces the sample-pool binding with the
record's phrase length, sensitivity, and tempo. Leaves destination hash,
recovery, and the other labs in place.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ENGINE = '          "../../../genesis/engine/al_rhythm.c",\n'
AUDIO = '          "../../src/genesis_audio.c",\n'

BINDING = '''static int audio_binding_ok(const struct genesis_ui *g, const struct genesis_audio *a, void *ctx)
{
    struct sample s;
    float bpm, expect;
    if (!a || a->magic != GA_MAGIC || a->src != g->asrc || a->steps != g->len || a->pad != g->dens)
        return 0;
    if (!genesis_audio_source_matches(a, ctx))
        return 0;
    if (!cfw_sample_get(ctx, a->src, &s))
        return 0;
    bpm = project_bpm(ctx);
    if (!(bpm >= 20.0f && bpm <= 400.0f))
        return 0;
    expect = s.rate * 15.0f / bpm;
    return expect == a->step_frames;
}'''

BINDING_NEW = '''static int audio_binding_ok(const struct genesis_ui *g, const struct genesis_audio *a, void *ctx)
{
    if (!a || a->magic != GA_MAGIC || a->phase != GA_DONE)
        return 0;
    if (a->steps != g->len || a->pad != g->dens)
        return 0;
    return genesis_audio_tempo_ok(a, project_bpm(ctx));
}'''

GENERATE_OLD = '''    if (a && a->phase == GA_DONE && !audio_binding_ok(g, a, ctx))
        a->phase = GA_CANCELLED;
    if (!a || a->phase != GA_DONE) {
        a = genesis_audio_get(&g->audio);
        g->st = ST_ERR;
        g->dirty = 1;
        if (!a)
            say(ctx, "No memory", "");
        else if (genesis_audio_begin(a, ctx, g->asrc, g->len, project_bpm(ctx), (float)g->dens / 100.0f) != GA_RUN)
            say(ctx, "No sample", "");
        else {
            a->pad = g->dens;
            g->st = ST_RUN;
            say(ctx, "Analyzing", "");
        }
        return GEN_AUDIO_STARTED;
    }
    a->phase = GA_IDLE;'''

GENERATE_NEW = '''    if (a && a->phase == GA_DONE && !audio_binding_ok(g, a, ctx))
        genesis_audio_retire(a);
    if (!a || a->phase != GA_DONE) {
        int ph;
        a = genesis_audio_get(&g->audio);
        g->dirty = 1;
        if (!a) {
            g->st = ST_ERR;
            say(ctx, "No memory", "");
        } else {
            ph = genesis_audio_begin(a, ctx, 0, g->len, project_bpm(ctx), (float)g->dens / 100.0f);
            if (ph != GA_DONE) {
                g->st = ST_ERR;
                say(ctx, ph == GA_ERR_CHANGED ? "Record mismatch" : "No record", "");
            }
        }
        if (!a || a->phase != GA_DONE) {
            /* The snapshot was retired above. invalidate drops the preview,
             * its event count, and the destination binding. State is already
             * ST_ERR, so this does not return the UI to configuration. */
            invalidate(g);
            g->st = ST_ERR;
            return GEN_AUDIO_STARTED;
        }
    }'''

LOOP_OLD = '''    e.note = g->root;
    e.channel = 0;
    e._pad = 0;
    e.duration = gate_ticks(g);
    for (i = 0; i < g->len && i < GA_STEPS; i++) {
        if (!a->vel[i])
            continue;
        e.tick = i * GEN_TPS;
        e.velocity = (u8)clampi(a->vel[i], g->vmin, g->vmax);
        st = gen_buf_push(buf, &e);
        if (st != GEN_OK)
            break;
    }'''

LOOP_NEW = '''    e.channel = 0;
    e._pad = 0;
    for (i = 0; i < GA_STEPS; i++) {
        u32 word = genesis_audio_event_word(a, i, (u32)g->root | ((u32)g->vmin << 8) | ((u32)g->vmax << 16),
                                            gate_ticks(g));
        if (!word)
            break;
        e.note = (u8)word;
        e.velocity = (u8)(word >> 8);
        e.tick = ((word >> 16) & 0xffu) * GEN_TPS;
        e.duration = gate_ticks(g);
        st = gen_buf_push(buf, &e);
        if (st != GEN_OK)
            break;
    }'''

RETIRE_OLD = '''static void audio_retire_done(void *audio)
{
    struct genesis_audio *a = audio;
    if (a && a->magic == GA_MAGIC && a->phase == GA_DONE)
        a->phase = GA_CANCELLED;
}'''

RETIRE_NEW = '''static void audio_retire_done(void *audio)
{
    genesis_audio_retire(audio);
}'''


def replace(text: str, old: str, new: str, label: str) -> str:
    if old not in text:
        raise SystemExit(f"missing pattern: {label}")
    return text.replace(old, new, 1)


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: apply_candidate.py WORKTREE REPO", file=sys.stderr)
        return 2
    root = Path(sys.argv[1])
    repo = Path(sys.argv[2])
    src = repo / "research" / "audio_lab_a2jh1" / "src"
    target = root / "cfw/targets/playplus-1.3.0/target.json"
    text = target.read_text()
    if ENGINE not in text or AUDIO not in text:
        raise SystemExit("source list is not the A2J-A list")
    text = text.replace(ENGINE, "", 1)
    text = text.replace(AUDIO, AUDIO + '          "../../src/snapshot_load.c",\n', 1)
    target.write_text(text)
    shutil.copy(src / "genesis_audio.c", root / "cfw/src/genesis_audio.c")
    shutil.copy(src / "genesis_audio.h", root / "cfw/src/genesis_audio.h")
    shutil.copy(src / "snapshot_load.c", root / "cfw/src/snapshot_load.c")
    ui = root / "cfw/src/genesis_ui.c"
    body = ui.read_text()
    body = replace(
        body,
        "#define GEN_TPS 480u\n",
        "#define GEN_TPS 480u\nstatic float project_bpm(void *ctx);\n",
        "bpm prototype",
    )
    body = replace(body, BINDING, BINDING_NEW, "binding")
    body = replace(body, GENERATE_OLD, GENERATE_NEW, "generate")
    body = replace(body, LOOP_OLD, LOOP_NEW, "event loop")
    body = replace(body, RETIRE_OLD, RETIRE_NEW, "retire")
    body = replace(
        body,
        "    if (g->lab == LAB_AUDIO && (p == P_ASRC || p == P_LEN || p == P_DENS))\n",
        "    if (g->lab == LAB_AUDIO && (p == P_LEN || p == P_DENS))\n",
        "length retire",
    )
    body = replace(
        body,
        "    if (g->lab == LAB_AUDIO && !genesis_audio_source_matches(g->audio, ctx))\n"
        "        return GEN_MIDI_ERR_BUSY; /* analysis source no longer matches the preview binding */\n",
        "    if (g->lab == LAB_AUDIO && (!genesis_audio_source_matches(g->audio, ctx) ||\n"
        "                                !genesis_audio_tempo_ok(g->audio, project_bpm(ctx))))\n"
        "        return GEN_MIDI_ERR_BUSY; /* snapshot tempo or completion no longer matches */\n",
        "preflight",
    )
    ui.write_text(body)
    print("prototype applied")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
