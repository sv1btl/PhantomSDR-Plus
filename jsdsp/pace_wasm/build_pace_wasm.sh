#!/usr/bin/env bash
# build_pace_wasm.sh — compile the PACE V1 receiver to WebAssembly.
#
# Needs emscripten (emsdk or the distribution's "emscripten" package).
#
#   cd ~/PhantomSDR-Plus/jsdsp/pace_wasm
#   bash build_pace_wasm.sh
#
# Writes:
#   frontend/public/decoders/pace.wasm   the receiver
#   frontend/src/modules/pace.mjs        its JavaScript loader
#
# The weights, frontend/public/decoders/pace.bin, are the author's file
# weights/pace.bin, unchanged. The sources in ./pace are PACE V1 by
# Pieter Ibelings (N4IP), MIT licence, from github.com/ibelinp/pace-vocoder
# commit af21d2c (30 December 2026, version 1.0.2), unchanged.

set -euo pipefail
cd "$(dirname "$0")"
HERE="$PWD"
ROOT="$(cd ../.. && pwd)"
WORK="${PACE_WORK:-$HERE/.build}"

command -v emcc >/dev/null || { echo "[build] emcc not found (install emscripten)"; exit 1; }
echo "[build] $(emcc --version | head -1)"

EXPORTS='["_pw_open","_pw_reset","_pw_chunk","_pw_in_ptr","_pw_out_ptr","_pw_rx","_pw_sync","_pw_snr","_pw_offset","_pw_callsign","_pw_grid","_malloc","_free"]'

mkdir -p "$WORK"
# -O3 -ffast-math as the author asks; 128-bit SIMD runs in every current browser.
emcc -O3 -ffast-math -msimd128 -std=c99 \
    pace_wasm.c pace/pace.c pace/net.c \
    -s MODULARIZE=1 -s EXPORT_ES6=1 -s ENVIRONMENT=web,worker,node \
    -s EXPORT_NAME=createPaceModule -s ALLOW_MEMORY_GROWTH=1 -s INITIAL_MEMORY=33554432 -s STACK_SIZE=4194304 \
    -s FILESYSTEM=1 -s FORCE_FILESYSTEM=1 \
    -s EXPORTED_FUNCTIONS="$EXPORTS" \
    -s EXPORTED_RUNTIME_METHODS='["UTF8ToString","stringToUTF8","FS","HEAPF32","HEAPU8"]' \
    -o "$WORK/pace.mjs"

mkdir -p "$ROOT/frontend/public/decoders" "$ROOT/frontend/src/modules"
cp "$WORK/pace.wasm" "$ROOT/frontend/public/decoders/pace.wasm"
sed 's|new URL("pace.wasm",import.meta.url)|new URL(/* @vite-ignore */ "pace.wasm",import.meta.url)|' "$WORK/pace.mjs" > "$ROOT/frontend/src/modules/pace.mjs"
echo "[build] OK: $(stat -c %s "$ROOT/frontend/public/decoders/pace.wasm") bytes"
