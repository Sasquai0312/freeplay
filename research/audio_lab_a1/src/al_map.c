#include "audio_lab.h"

al_status al_map_to_genesis(const al_result *notes, uint32_t sample_rate, const al_map_config *cfg,
                            al_map_result *out)
{
    uint32_t i;
    uint32_t tps;
    uint32_t pattern_ticks;
    double sec_per_tick;
    double frames_per_sec;
    int occupied[64];
    uint32_t steps;

    if (!notes || !cfg || !out || !out->events)
        return AL_ERR_PARAM;
    if (sample_rate == 0)
        return AL_ERR_PARAM;
    if (cfg->steps != 16 && cfg->steps != 32 && cfg->steps != 64)
        return AL_ERR_UNSUPPORTED;
    if (cfg->ticks_per_step == 0 || cfg->dest_bpm <= 0.0f)
        return AL_ERR_PARAM;

    steps = cfg->steps;
    tps = cfg->ticks_per_step;
    pattern_ticks = steps * tps;
    frames_per_sec = (double)sample_rate;
    /* At dest_bpm: ticks_per_step correspond to one step; assume 1 step = 1 beat when subdivision=1 */
    {
        double beats_per_sec = (double)cfg->dest_bpm / 60.0;
        double steps_per_sec = beats_per_sec * (double)(cfg->subdivision ? cfg->subdivision : 1u);
        double ticks_per_sec = steps_per_sec * (double)tps;
        sec_per_tick = 1.0 / ticks_per_sec;
    }

    out->count = 0;
    out->truncated = 0;
    out->collisions = 0;
    out->warnings = 0;
    for (i = 0; i < steps; i++)
        occupied[i] = 0;

    /* FIT mode: scale so last onset+dur maps into pattern */
    {
        double span_frames = 0.0;
        double scale = 1.0;
        if (cfg->time_mode == AL_TIME_FIT && notes->count > 0) {
            for (i = 0; i < notes->count; i++) {
                double end = (double)notes->notes[i].onset_frame + (double)notes->notes[i].duration_frames;
                if (end > span_frames)
                    span_frames = end;
            }
            if (span_frames > 0.0) {
                double span_ticks_preserve =
                    (span_frames / frames_per_sec) / sec_per_tick;
                if (span_ticks_preserve > 0.0)
                    scale = (double)pattern_ticks / span_ticks_preserve;
            }
        }

        for (i = 0; i < notes->count; i++) {
            const al_note *n = &notes->notes[i];
            double onset_sec = (double)n->onset_frame / frames_per_sec;
            double dur_sec = (double)n->duration_frames / frames_per_sec;
            double onset_ticks_f = (onset_sec / sec_per_tick) * scale;
            double dur_ticks_f = (dur_sec / sec_per_tick) * scale;
            uint32_t tick;
            uint32_t dur;
            uint32_t step;
            al_gen_event ev;

            if (dur_ticks_f < 1.0)
                dur_ticks_f = 1.0;

            if (cfg->quantize) {
                step = (uint32_t)(onset_ticks_f / (double)tps + 0.5);
                if (step >= steps) {
                    out->truncated++;
                    out->warnings |= AL_WARN_PAST_BOUNDARY;
                    continue;
                }
                tick = step * tps;
            } else {
                /* Host may keep microtiming in al_gen_event; native Apply rejects off-grid. */
                if (onset_ticks_f < 0.0)
                    onset_ticks_f = 0.0;
                tick = (uint32_t)(onset_ticks_f + 0.5);
                step = tick / tps;
                if (step >= steps) {
                    out->truncated++;
                    out->warnings |= AL_WARN_PAST_BOUNDARY;
                    continue;
                }
            }

            dur = (uint32_t)(dur_ticks_f + 0.5);
            if (dur < 1)
                dur = 1;
            /* Clamp duration to remaining pattern (and typically ≤ one step for mono native) */
            if (tick + dur > pattern_ticks)
                dur = pattern_ticks - tick;
            if (dur > tps)
                dur = tps; /* native-compatible gate ≤ one step */

            if (occupied[step]) {
                out->collisions++;
                out->warnings |= AL_WARN_COLLISION;
                /* Deterministic policy: later note replaces earlier on same step */
                {
                    uint32_t j;
                    for (j = 0; j < out->count; j++) {
                        if (out->events[j].tick == step * tps) {
                            out->events[j].note = n->midi;
                            out->events[j].velocity = n->velocity ? n->velocity : 1;
                            out->events[j].duration = dur;
                            out->events[j].channel = cfg->channel;
                            break;
                        }
                    }
                }
                continue;
            }

            if (out->count >= out->capacity) {
                out->truncated++;
                out->warnings |= AL_WARN_TRUNCATED_MAP;
                continue;
            }

            ev.tick = tick;
            ev.note = n->midi;
            ev.velocity = n->velocity ? n->velocity : 1;
            ev.channel = cfg->channel;
            ev._pad = 0;
            ev.duration = dur;
            out->events[out->count++] = ev;
            occupied[step] = 1;
        }
    }

    return AL_OK;
}
