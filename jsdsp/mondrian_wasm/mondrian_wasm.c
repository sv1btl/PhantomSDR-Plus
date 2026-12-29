/* mondrian_wasm.c — thin WebAssembly wrapper around the Mondrian receiver.
 *
 * Mondrian is by Pieter Ibelings (N4IP), MIT licence, see mondrian/LICENSE and
 * https://github.com/ibelinp/mondrian-vocoder. Only the receiver is used here.
 *
 * The worker writes the weights file into the module's memory file system,
 * calls mw_open(path), then for each block of 8 kHz audio: copies up to
 * MW_CHUNK samples to mw_in_ptr(), calls mw_rx(n) and reads mw_rx()'s count
 * of 16 kHz speech samples from mw_out_ptr(). */
#include <string.h>
#include "mondrian/mondrian.h"

#define MW_CHUNK 4096

static mondrian_t *M = 0;
static float in_buf[MW_CHUNK];
static float out_buf[MONDRIAN_RX_MAX_OUT(MW_CHUNK)];
static mondrian_status_t st;

int mw_open(const char *path) {
    if (M) { mondrian_close(M); M = 0; }
    M = mondrian_open(path);
    memset(&st, 0, sizeof st);
    return M ? 1 : 0;
}

void mw_reset(void) { if (M) mondrian_rx_reset(M); memset(&st, 0, sizeof st); }

int mw_chunk(void) { return MW_CHUNK; }
float *mw_in_ptr(void) { return in_buf; }
float *mw_out_ptr(void) { return out_buf; }

int mw_rx(int n) {
    if (!M || n <= 0) return 0;
    if (n > MW_CHUNK) n = MW_CHUNK;
    int k = mondrian_rx(M, in_buf, n, out_buf);
    mondrian_rx_status(M, &st);
    return k;
}

int mw_sync(void) { return st.sync; }
float mw_snr(void) { return st.snr_db; }
float mw_offset(void) { return st.freq_offset; }
const char *mw_callsign(void) { return st.callsign; }
const char *mw_grid(void) { return st.grid; }
