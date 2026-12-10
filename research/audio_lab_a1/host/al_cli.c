/* Host audition CLI — not a native Play+ export capability.
 * Usage:
 *   audio_lab analyze <wav> --mode melody|rhythm [--algo yin|nacf] [--json out.json]
 *   audio_lab convert <wav> --mode melody|rhythm --bpm N --steps 16|32|64 [--mid out.mid] [--json out.json]
 */
#define _POSIX_C_SOURCE 200809L
#include "al_wav.h"
#include "audio_lab.h"
#include "genesis.h"
#include "genesis_smf.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static void usage(void)
{
    fprintf(stderr,
            "audio_lab analyze <wav> --mode melody|rhythm [--algo yin|nacf] [--json out.json]\n"
            "audio_lab convert <wav> --mode melody|rhythm --bpm N --steps 16|32|64 "
            "[--mid out.mid] [--json out.json] [--fit]\n"
            "Host audition only. Does not claim native SD or firmware export support.\n");
}

static const char *arg_val(int argc, char **argv, const char *key)
{
    int i;
    for (i = 0; i < argc - 1; i++) {
        if (strcmp(argv[i], key) == 0)
            return argv[i + 1];
    }
    return NULL;
}

static int arg_has(int argc, char **argv, const char *key)
{
    int i;
    for (i = 0; i < argc; i++) {
        if (strcmp(argv[i], key) == 0)
            return 1;
    }
    return 0;
}

static void write_json(FILE *fp, const al_result *r, const al_config *cfg, const al_map_result *map,
                       const al_map_config *mcfg, double ms, const char *path)
{
    uint32_t i;
    fprintf(fp, "{\n");
    fprintf(fp, "  \"source\": \"%s\",\n", path);
    fprintf(fp, "  \"host_audition\": true,\n");
    fprintf(fp, "  \"native_export\": false,\n");
    fprintf(fp, "  \"mode\": \"%s\",\n", cfg->mode == AL_MODE_RHYTHM ? "rhythm" : "melody");
    fprintf(fp, "  \"pitch_algo\": \"%s\",\n", cfg->pitch_algo == AL_PITCH_NACF ? "nacf" : "yin");
    fprintf(fp, "  \"sample_rate\": %u,\n", r->sample_rate);
    fprintf(fp, "  \"frames_processed\": %u,\n", r->frames_processed);
    fprintf(fp, "  \"processing_ms\": %.3f,\n", ms);
    fprintf(fp, "  \"peak_scratch_bytes\": %u,\n", r->peak_scratch_bytes);
    fprintf(fp, "  \"warnings\": %u,\n", r->warnings_or);
    fprintf(fp, "  \"notes\": [\n");
    for (i = 0; i < r->count; i++) {
        const al_note *n = &r->notes[i];
        fprintf(fp,
                "    {\"onset_frame\":%u,\"duration_frames\":%u,\"midi\":%u,\"velocity\":%u,"
                "\"freq_hz\":%.4f,\"cents\":%.2f,\"pitch_conf\":%.4f,\"onset_conf\":%.4f,"
                "\"warnings\":%u}%s\n",
                n->onset_frame, n->duration_frames, n->midi, n->velocity, (double)n->freq_hz,
                (double)n->cents, (double)n->pitch_conf, (double)n->onset_conf, n->warnings,
                (i + 1 < r->count) ? "," : "");
    }
    fprintf(fp, "  ]");
    if (map && mcfg) {
        fprintf(fp, ",\n  \"genesis_map\": {\n");
        fprintf(fp, "    \"steps\": %u,\n", mcfg->steps);
        fprintf(fp, "    \"ticks_per_step\": %u,\n", mcfg->ticks_per_step);
        fprintf(fp, "    \"dest_bpm\": %.3f,\n", (double)mcfg->dest_bpm);
        fprintf(fp, "    \"quantize\": %d,\n", mcfg->quantize);
        fprintf(fp, "    \"time_mode\": \"%s\",\n",
                mcfg->time_mode == AL_TIME_FIT ? "fit" : "preserve");
        fprintf(fp, "    \"truncated\": %u,\n", map->truncated);
        fprintf(fp, "    \"collisions\": %u,\n", map->collisions);
        fprintf(fp, "    \"channel_note\": \"stored for host SMF only; not native-persisted\",\n");
        fprintf(fp, "    \"microtiming_native\": false,\n");
        fprintf(fp, "    \"events\": [\n");
        for (i = 0; i < map->count; i++) {
            const al_gen_event *e = &map->events[i];
            fprintf(fp,
                    "      {\"tick\":%u,\"note\":%u,\"velocity\":%u,\"channel\":%u,\"duration\":%u}%s\n",
                    e->tick, e->note, e->velocity, e->channel, e->duration,
                    (i + 1 < map->count) ? "," : "");
        }
        fprintf(fp, "    ]\n  }");
    }
    fprintf(fp, "\n}\n");
}

int main(int argc, char **argv)
{
    const char *cmd;
    const char *path;
    const char *mode_s;
    const char *algo_s;
    const char *json_path;
    const char *mid_path;
    const char *bpm_s;
    const char *steps_s;
    al_wav_source wav;
    al_source src;
    al_config cfg;
    al_scratch scratch;
    void *scratch_mem = NULL;
    al_note notes[AL_NOTES_MAX];
    al_result result;
    al_status st;
    struct timespec t0, t1;
    double ms;
    int do_convert;

    if (argc < 3) {
        usage();
        return 2;
    }
    cmd = argv[1];
    path = argv[2];
    do_convert = strcmp(cmd, "convert") == 0;
    if (strcmp(cmd, "analyze") != 0 && !do_convert) {
        usage();
        return 2;
    }

    al_config_defaults(&cfg);
    mode_s = arg_val(argc, argv, "--mode");
    if (mode_s) {
        if (strcmp(mode_s, "rhythm") == 0)
            cfg.mode = AL_MODE_RHYTHM;
        else if (strcmp(mode_s, "melody") == 0)
            cfg.mode = AL_MODE_MELODY;
        else {
            fprintf(stderr, "bad --mode\n");
            return 2;
        }
    }
    algo_s = arg_val(argc, argv, "--algo");
    if (algo_s && strcmp(algo_s, "nacf") == 0)
        cfg.pitch_algo = AL_PITCH_NACF;

    st = al_wav_open(&wav, path);
    if (st != AL_OK) {
        fprintf(stderr, "wav open failed: %d\n", (int)st);
        return 1;
    }
    al_wav_as_source(&wav, &src);

    scratch_mem = malloc(al_scratch_bytes());
    if (!scratch_mem || al_scratch_bind(&scratch, scratch_mem, al_scratch_bytes()) != AL_OK) {
        fprintf(stderr, "scratch alloc failed\n");
        al_wav_close(&wav);
        free(scratch_mem);
        return 1;
    }
    al_result_init(&result, notes, AL_NOTES_MAX);

    clock_gettime(CLOCK_MONOTONIC, &t0);
    st = al_analyze(&src, &cfg, &scratch, &result);
    clock_gettime(CLOCK_MONOTONIC, &t1);
    ms = (t1.tv_sec - t0.tv_sec) * 1000.0 + (t1.tv_nsec - t0.tv_nsec) / 1e6;
    al_wav_close(&wav);

    if (st != AL_OK) {
        fprintf(stderr, "analyze failed: %d\n", (int)st);
        free(scratch_mem);
        return 1;
    }

    printf("notes=%u frames=%u rate=%u ms=%.2f scratch=%u warnings=%u\n", result.count,
           result.frames_processed, result.sample_rate, ms, result.peak_scratch_bytes,
           result.warnings_or);

    if (do_convert) {
        al_map_config mcfg;
        al_gen_event gevents[AL_NOTES_MAX];
        al_map_result map;
        gen_event gen_storage[AL_NOTES_MAX];
        gen_buf gbuf;
        uint32_t i;

        al_map_config_defaults(&mcfg);
        bpm_s = arg_val(argc, argv, "--bpm");
        steps_s = arg_val(argc, argv, "--steps");
        if (bpm_s)
            mcfg.dest_bpm = (float)atof(bpm_s);
        if (steps_s)
            mcfg.steps = (uint32_t)atoi(steps_s);
        if (arg_has(argc, argv, "--fit"))
            mcfg.time_mode = AL_TIME_FIT;
        mcfg.quantize = 1;

        al_map_result_init(&map, gevents, AL_NOTES_MAX);
        st = al_map_to_genesis(&result, result.sample_rate, &mcfg, &map);
        if (st != AL_OK) {
            fprintf(stderr, "map failed: %d\n", (int)st);
            free(scratch_mem);
            return 1;
        }
        printf("mapped=%u truncated=%u collisions=%u\n", map.count, map.truncated, map.collisions);

        mid_path = arg_val(argc, argv, "--mid");
        if (mid_path) {
            gen_smf_opts opt;
            opt.tpq = (uint16_t)mcfg.ticks_per_step;
            opt.tempo_us = (uint32_t)(60000000.0 / (double)mcfg.dest_bpm);
            gen_buf_init(&gbuf, gen_storage, AL_NOTES_MAX);
            for (i = 0; i < map.count; i++) {
                gen_event e;
                e.tick = gevents[i].tick;
                e.note = gevents[i].note;
                e.velocity = gevents[i].velocity;
                e.channel = gevents[i].channel;
                e._pad = 0;
                e.duration = gevents[i].duration;
                gen_buf_push(&gbuf, &e);
            }
            if (gen_smf_write_path(mid_path, &gbuf, &opt) != 0) {
                fprintf(stderr, "smf write failed\n");
                free(scratch_mem);
                return 1;
            }
            printf("wrote host audition MIDI %s\n", mid_path);
        }

        json_path = arg_val(argc, argv, "--json");
        if (json_path) {
            FILE *fp = fopen(json_path, "w");
            if (!fp) {
                free(scratch_mem);
                return 1;
            }
            write_json(fp, &result, &cfg, &map, &mcfg, ms, path);
            fclose(fp);
        }
    } else {
        json_path = arg_val(argc, argv, "--json");
        if (json_path) {
            FILE *fp = fopen(json_path, "w");
            if (!fp) {
                free(scratch_mem);
                return 1;
            }
            write_json(fp, &result, &cfg, NULL, NULL, ms, path);
            fclose(fp);
        }
    }

    free(scratch_mem);
    return 0;
}
