#include "reader.h"

void rd_note_on(struct rd_native *r, const int16_t *data, int reverse)
{
    r->data = data;
    r->pos = 0;
    r->active = 1;
    r->reverse = reverse ? 1 : 0;
    r->stopped = 0;
}

void rd_complete(struct rd_native *r)
{
    /* Natural completion silences the voice and leaves the source pointer. */
    r->active = 0;
}

void rd_stop(struct rd_native *r)
{
    /* Transport Stop does not retire the reader and does not clear the pointer. */
    r->stopped = 1;
}

int rd_audition(struct rd_native *r, const int16_t *sample)
{
    /* slicer.c: audition proceeds only when the retained pointer still matches. */
    if (!r->data || r->data != sample)
        return RD_E_STATE;
    r->active = 1;
    r->pos = 0;
    return RD_OK;
}

int rd_native_read(struct rd_native *r, int16_t *out)
{
    if (!r->active || !r->data)
        return RD_E_STATE;
    if (out)
        *out = r->data[r->pos];
    if (r->reverse) {
        if (r->pos)
            r->pos--;
    } else {
        r->pos++;
    }
    return RD_OK;
}

void rd_adapter_bind(struct rd_adapter *a, const int16_t *data, uint32_t gen)
{
    a->native.data = data;
    a->native.pos = 0;
    a->native.active = 1;
    a->native.reverse = 0;
    a->native.stopped = 0;
    a->gen = gen;
    a->bound_gen = gen;
    a->outstanding = 0;
    a->retired = 0;
    a->acked = 0;
}

int rd_adapter_begin_read(struct rd_adapter *a, uint32_t gen)
{
    if (a->retired || a->bound_gen != gen)
        return RD_E_RETIRED;
    a->outstanding++;
    return RD_OK;
}

int rd_adapter_end_read(struct rd_adapter *a, uint32_t gen)
{
    if (a->bound_gen != gen || !a->outstanding)
        return RD_E_STALE;
    a->outstanding--;
    return RD_OK;
}

int rd_adapter_retire(struct rd_adapter *a, uint32_t gen)
{
    if (a->bound_gen != gen)
        return RD_E_STALE;
    a->retired = 1;
    a->native.active = 0;
    /* Pointer may remain stored. New reads are refused by the retired flag. */
    return RD_OK;
}

int rd_adapter_ack(struct rd_adapter *a, uint32_t gen)
{
    if (a->bound_gen != gen || !a->retired)
        return RD_E_STATE;
    if (a->outstanding)
        return RD_E_BUSY;
    a->acked = 1;
    a->native.data = 0;
    return RD_OK;
}
