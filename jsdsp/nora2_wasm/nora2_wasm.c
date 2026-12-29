/* nora2_wasm.c — thin WebAssembly wrapper around the NORA V2 receiver.
 *
 * NORA V2 is by Pieter Ibelings (N4IP), MIT licence, see nora2/LICENSE and
 * https://github.com/ibelinp/nora-vocoder. Only the receiver is used here.
 *
 * The worker writes the weights file into the module's memory file system,
 * calls nw_open(path), then for each block of 8 kHz audio: copies up to
 * NW_CHUNK samples to nw_in_ptr(), calls nw_rx(n) and reads nw_rx()'s count
 * of 16 kHz speech samples from nw_out_ptr(). */
#include <string.h>
#include "nora2/nora2.h"

#define NW_CHUNK 4096

static nora2_t *M = 0;
static float in_buf[NW_CHUNK];
static float out_buf[NORA2_RX_MAX_OUT(NW_CHUNK)];
static nora2_status_t st;

int nw_open(const char *path) {
    if (M) { nora2_close(M); M = 0; }
    M = nora2_open(path);
    memset(&st, 0, sizeof st);
    return M ? 1 : 0;
}

void nw_reset(void) { if (M) nora2_rx_reset(M); memset(&st, 0, sizeof st); }

int nw_chunk(void) { return NW_CHUNK; }
float *nw_in_ptr(void) { return in_buf; }
float *nw_out_ptr(void) { return out_buf; }

int nw_rx(int n) {
    if (!M || n <= 0) return 0;
    if (n > NW_CHUNK) n = NW_CHUNK;
    int k = nora2_rx(M, in_buf, n, out_buf);
    nora2_rx_status(M, &st);
    return k;
}

int nw_sync(void) { return st.sync; }
float nw_snr(void) { return st.snr_db; }
float nw_offset(void) { return st.freq_offset; }
const char *nw_callsign(void) { return st.callsign; }
const char *nw_grid(void) { return st.grid; }
