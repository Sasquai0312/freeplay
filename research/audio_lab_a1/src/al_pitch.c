#include "audio_lab.h"
#include <math.h>

/* YIN (de Cheveigné & Kawahara): difference function + cumulative mean
 * normalization. work must hold ≥ n floats. */
al_status al_pitch_yin(const float *x, uint32_t n, float rate, float min_hz, float max_hz,
                       float *freq_out, float *conf_out, float *work)
{
    uint32_t tau_min, tau_max, tau, t;
    float *d = work;
    float running = 0.0f;
    float best_tau_f;
    float best_val = 1.0f;
    uint32_t best_tau = 0;
    float threshold = 0.12f;
    float s0, s1, s2, a, b, c, better;

    if (!x || n < 32 || !freq_out || !conf_out || !work || rate <= 0.0f || min_hz <= 0.0f ||
        max_hz <= min_hz)
        return AL_ERR_PARAM;

    tau_max = (uint32_t)(rate / min_hz);
    tau_min = (uint32_t)(rate / max_hz);
    if (tau_min < 2)
        tau_min = 2;
    if (tau_max >= n / 2)
        tau_max = n / 2 - 1;
    if (tau_max <= tau_min)
        return AL_ERR_PARAM;

    d[0] = 1.0f;
    for (tau = 1; tau <= tau_max; tau++) {
        float sum = 0.0f;
        for (t = 0; t + tau < n; t++) {
            float diff = x[t] - x[t + tau];
            sum += diff * diff;
        }
        d[tau] = sum;
    }

    running = 0.0f;
    d[0] = 1.0f;
    for (tau = 1; tau <= tau_max; tau++) {
        running += d[tau];
        if (running > 0.0f)
            d[tau] *= (float)tau / running;
        else
            d[tau] = 1.0f;
    }

    best_tau = 0;
    best_val = 1.0f;
    for (tau = tau_min; tau + 1 <= tau_max; tau++) {
        if (d[tau] < threshold) {
            while (tau + 1 <= tau_max && d[tau + 1] < d[tau])
                tau++;
            best_tau = tau;
            best_val = d[tau];
            break;
        }
        if (d[tau] < best_val) {
            best_val = d[tau];
            best_tau = tau;
        }
    }

    if (best_tau < tau_min) {
        *freq_out = 0.0f;
        *conf_out = 0.0f;
        return AL_OK;
    }

    /* parabolic interpolation */
    if (best_tau > 1 && best_tau + 1 <= tau_max) {
        s0 = d[best_tau - 1];
        s1 = d[best_tau];
        s2 = d[best_tau + 1];
        a = s0;
        b = s1;
        c = s2;
        better = 0.5f * (a - c) / (a - 2.0f * b + c + 1e-12f);
        best_tau_f = (float)best_tau + better;
    } else {
        best_tau_f = (float)best_tau;
    }

    *freq_out = rate / best_tau_f;
    *conf_out = 1.0f - best_val;
    if (*conf_out < 0.0f)
        *conf_out = 0.0f;
    if (*conf_out > 1.0f)
        *conf_out = 1.0f;
    return AL_OK;
}

/* Normalized autocorrelation peak search. */
al_status al_pitch_nacf(const float *x, uint32_t n, float rate, float min_hz, float max_hz,
                        float *freq_out, float *conf_out, float *work)
{
    uint32_t tau_min, tau_max, tau, t;
    float energy = 0.0f;
    float best = -1.0f;
    uint32_t best_tau = 0;
    float *acf = work;
    float best_tau_f, s0, s1, s2, better;

    if (!x || n < 32 || !freq_out || !conf_out || !work || rate <= 0.0f)
        return AL_ERR_PARAM;

    tau_max = (uint32_t)(rate / min_hz);
    tau_min = (uint32_t)(rate / max_hz);
    if (tau_min < 2)
        tau_min = 2;
    if (tau_max >= n / 2)
        tau_max = n / 2 - 1;
    if (tau_max <= tau_min)
        return AL_ERR_PARAM;

    for (t = 0; t < n; t++)
        energy += x[t] * x[t];
    if (energy < 1e-12f) {
        *freq_out = 0.0f;
        *conf_out = 0.0f;
        return AL_OK;
    }

    for (tau = 0; tau <= tau_max; tau++) {
        float sum = 0.0f;
        for (t = 0; t + tau < n; t++)
            sum += x[t] * x[t + tau];
        acf[tau] = sum / energy;
    }

    for (tau = tau_min + 1; tau + 1 < tau_max; tau++) {
        if (acf[tau] > acf[tau - 1] && acf[tau] >= acf[tau + 1] && acf[tau] > best) {
            best = acf[tau];
            best_tau = tau;
        }
    }
    if (best_tau == 0) {
        for (tau = tau_min; tau <= tau_max; tau++) {
            if (acf[tau] > best) {
                best = acf[tau];
                best_tau = tau;
            }
        }
    }

    if (best_tau < tau_min || best < 0.2f) {
        *freq_out = 0.0f;
        *conf_out = 0.0f;
        return AL_OK;
    }

    if (best_tau > 1 && best_tau + 1 <= tau_max) {
        s0 = acf[best_tau - 1];
        s1 = acf[best_tau];
        s2 = acf[best_tau + 1];
        better = 0.5f * (s0 - s2) / (s0 - 2.0f * s1 + s2 + 1e-12f);
        best_tau_f = (float)best_tau + better;
    } else {
        best_tau_f = (float)best_tau;
    }

    *freq_out = rate / best_tau_f;
    *conf_out = best;
    if (*conf_out > 1.0f)
        *conf_out = 1.0f;
    return AL_OK;
}
