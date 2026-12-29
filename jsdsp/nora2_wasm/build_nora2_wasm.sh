#!/usr/bin/env bash
# build_nora2_wasm.sh — compile the NORA V2 receiver to WebAssembly.
#
# Needs emscripten (emsdk or the distribution's "emscripten" package).
#
#   cd ~/PhantomSDR-Plus/jsdsp/nora2_wasm
#   bash build_nora2_wasm.sh
#
# Writes:
#   frontend/public/decoders/nora2.wasm   the receiver
#   frontend/src/modules/nora2.mjs        its JavaScript loader
#
# The weights, frontend/public/decoders/nora2.bin, are the author's file
# v2/weights/nora2.bin, unchanged. The sources in ./nora2 are NORA V2 by
# Pieter Ibelings (N4IP), MIT licence, from github.com/ibelinp/nora-vocoder
# commit 7b4b3d1 (27 December 2026), unchanged.

set -euo pipefail
cd "$(dirname "$0")"
HERE="$PWD"
ROOT="$(cd ../.. && pwd)"
WORK="${NORA2_WORK:-$HERE/.build}"

command -v emcc >/dev/null || { echo "[build] emcc not found (install emscripten)"; exit 1; }
echo "[build] $(emcc --version | head -1)"

EXPORTS='["_nw_open","_nw_reset","_nw_chunk","_nw_in_ptr","_nw_out_ptr","_nw_rx","_nw_sync","_nw_snr","_nw_offset","_nw_callsign","_nw_grid","_malloc","_free"]'

mkdir -p "$WORK"
# -O3 -ffast-math as the author asks; 128-bit SIMD runs in every current browser.
emcc -O3 -ffast-math -msimd128 -std=c99 \
    nora2_wasm.c nora2/nora2.c \
    -s MODULARIZE=1 -s EXPORT_ES6=1 -s ENVIRONMENT=web,worker,node \
    -s EXPORT_NAME=createNora2Module -s ALLOW_MEMORY_GROWTH=1 -s INITIAL_MEMORY=33554432 -s STACK_SIZE=4194304 \
    -s FILESYSTEM=1 -s FORCE_FILESYSTEM=1 \
    -s EXPORTED_FUNCTIONS="$EXPORTS" \
    -s EXPORTED_RUNTIME_METHODS='["UTF8ToString","stringToUTF8","FS","HEAPF32","HEAPU8"]' \
    -o "$WORK/nora2.mjs"

mkdir -p "$ROOT/frontend/public/decoders" "$ROOT/frontend/src/modules"
cp "$WORK/nora2.wasm" "$ROOT/frontend/public/decoders/nora2.wasm"
sed 's|new URL("nora2.wasm",import.meta.url)|new URL(/* @vite-ignore */ "nora2.wasm",import.meta.url)|' "$WORK/nora2.mjs" > "$ROOT/frontend/src/modules/nora2.mjs"
echo "[build] OK: $(stat -c %s "$ROOT/frontend/public/decoders/nora2.wasm") bytes"
