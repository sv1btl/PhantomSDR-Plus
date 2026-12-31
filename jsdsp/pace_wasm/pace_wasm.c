/* pace_wasm.c — thin WebAssembly wrapper around the PACE V1 receiver.
 *
 * PACE is by Pieter Ibelings (N4IP), MIT licence, see pace/LICENSE and
 * https://github.com/ibelinp/pace-vocoder. Only the receiver is used here.
 *
 * The worker writes the weights file into the module's memory file system,
 * calls pw_open(path), then for each block of 8 kHz audio: copies up to
 * PW_CHUNK samples to pw_in_ptr(), calls pw_rx(n) and reads pw_rx()'s count
 * of 16 kHz speech samples from pw_out_ptr(). */
#include <string.h>
#include "pace/pace.h"

#define PW_CHUNK 4096

static pace_t *M = 0;
static float in_buf[PW_CHUNK];
static float out_buf[PACE_RX_MAX_OUT(PW_CHUNK)];
static pace_status_t st;

int pw_open(const char *path) {
    if (M) { pace_close(M); M = 0; }
    M = pace_open(path);
    memset(&st, 0, sizeof st);
    return M ? 1 : 0;
}

void pw_reset(void) { if (M) pace_rx_reset(M); memset(&st, 0, sizeof st); }

int pw_chunk(void) { return PW_CHUNK; }
float *pw_in_ptr(void) { return in_buf; }
float *pw_out_ptr(void) { return out_buf; }

int pw_rx(int n) {
    if (!M || n <= 0) return 0;
    if (n > PW_CHUNK) n = PW_CHUNK;
    int k = pace_rx(M, in_buf, n, out_buf);
    pace_rx_status(M, &st);
    return k;
}

int pw_sync(void) { return st.sync; }
float pw_snr(void) { return st.snr_db; }
float pw_offset(void) { return st.freq_offset; }
const char *pw_callsign(void) { return st.callsign; }
const char *pw_grid(void) { return st.grid; }
