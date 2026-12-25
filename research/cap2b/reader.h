/* Isolated reader-source model.
 * Native Play+ facts used by the model:
 *   - no sample-track note-off
 *   - Stop does not end a voice
 *   - completion can leave the source pointer stored
 *   - slicer audition reactivates a reader when RD_DATA still matches
 * The adapter adds a generation. Retirement is an explicit ack, never inferred
 * from Stop, inactivity, or pointer retention.
 */
#ifndef CAP2B_READER_H
#define CAP2B_READER_H

#include <stdint.h>

enum rd_err {
    RD_OK = 0,
    RD_E_STATE = 1,
    RD_E_RETIRED = 2,
    RD_E_BUSY = 3,
    RD_E_STALE = 4
};

struct rd_native {
    const int16_t *data;
    uint32_t pos;
    uint8_t active;
    uint8_t reverse;
    uint8_t stopped;
};

struct rd_adapter {
    struct rd_native native;
    uint32_t gen;
    uint32_t bound_gen;
    uint32_t outstanding;
    uint8_t retired;
    uint8_t acked;
};

void rd_note_on(struct rd_native *r, const int16_t *data, int reverse);
void rd_complete(struct rd_native *r);
void rd_stop(struct rd_native *r);
int rd_audition(struct rd_native *r, const int16_t *sample);
int rd_native_read(struct rd_native *r, int16_t *out);

void rd_adapter_bind(struct rd_adapter *a, const int16_t *data, uint32_t gen);
int rd_adapter_begin_read(struct rd_adapter *a, uint32_t gen);
int rd_adapter_end_read(struct rd_adapter *a, uint32_t gen);
int rd_adapter_retire(struct rd_adapter *a, uint32_t gen);
int rd_adapter_ack(struct rd_adapter *a, uint32_t gen);

#endif
