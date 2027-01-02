#!/usr/bin/env bash
# build_mondrian_wasm.sh — compile the Mondrian receiver to WebAssembly.
#
# Needs emscripten (emsdk or the distribution's "emscripten" package).
#
#   cd ~/PhantomSDR-Plus/jsdsp/mondrian_wasm
#   bash build_mondrian_wasm.sh
#
# Writes:
#   frontend/public/decoders/mondrian.wasm   the receiver
#   frontend/src/modules/mondrian.mjs        its JavaScript loader
#
# The weights, frontend/public/decoders/mondrian_lite.bin, are the author's file
# weights/mondrian_lite.bin, unchanged. The sources in ./mondrian are Mondrian by
# Pieter Ibelings (N4IP), MIT licence, from github.com/ibelinp/mondrian-vocoder
# commit c3c62ee (1 January 2027: carriers taken out, static crashes), unchanged;
# rx.inc includes notch.inc.

set -euo pipefail
cd "$(dirname "$0")"
HERE="$PWD"
ROOT="$(cd ../.. && pwd)"
WORK="${MONDRIAN_WORK:-$HERE/.build}"

command -v emcc >/dev/null || { echo "[build] emcc not found (install emscripten)"; exit 1; }
echo "[build] $(emcc --version | head -1)"

EXPORTS='["_mw_open","_mw_reset","_mw_chunk","_mw_in_ptr","_mw_out_ptr","_mw_rx","_mw_sync","_mw_snr","_mw_offset","_mw_callsign","_mw_grid","_malloc","_free"]'

mkdir -p "$WORK"
# -O3 -ffast-math as the author asks; 128-bit SIMD runs in every current browser.
emcc -O3 -ffast-math -msimd128 -std=c99 \
    mondrian_wasm.c mondrian/mondrian.c \
    -s MODULARIZE=1 -s EXPORT_ES6=1 -s ENVIRONMENT=web,worker,node \
    -s EXPORT_NAME=createMondrianModule -s ALLOW_MEMORY_GROWTH=1 -s INITIAL_MEMORY=33554432 -s STACK_SIZE=4194304 \
    -s FILESYSTEM=1 -s FORCE_FILESYSTEM=1 \
    -s EXPORTED_FUNCTIONS="$EXPORTS" \
    -s EXPORTED_RUNTIME_METHODS='["UTF8ToString","stringToUTF8","FS","HEAPF32","HEAPU8"]' \
    -o "$WORK/mondrian.mjs"

mkdir -p "$ROOT/frontend/public/decoders" "$ROOT/frontend/src/modules"
cp "$WORK/mondrian.wasm" "$ROOT/frontend/public/decoders/mondrian.wasm"
sed 's|new URL("mondrian.wasm",import.meta.url)|new URL(/* @vite-ignore */ "mondrian.wasm",import.meta.url)|' "$WORK/mondrian.mjs" > "$ROOT/frontend/src/modules/mondrian.mjs"
echo "[build] OK: $(stat -c %s "$ROOT/frontend/public/decoders/mondrian.wasm") bytes"
