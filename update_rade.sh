#!/usr/bin/env bash
# =============================================================================
# update_rade.sh — update the RADE V2 decoder (FreeDV's rade_c) and rebuild
# the web page. SV1BTL — https://github.com/sv1btl/PhantomSDR-Plus
#
# It asks nothing and needs no sudo, so it is what the admin panel's
# "Update RADE V2 decoder" button runs; it works the same from a terminal:
#
#     ./update_rade.sh            update
#     ./update_rade.sh --revert   back to the decoder the last update replaced
#
# What it does:
#   1. git pull of ~/rade_c (or $RADE_C_DIR) from FreeDV, if FreeDV has more;
#   2. rebuilds it — the decoder that was working is kept aside first and put
#      back if the new one does not build or does not answer;
#   3. rebuilds the web page (./recompile.sh --frontend).
#
# The PhantomSDR-Plus server is not rebuilt and no receiver is restarted:
# the server never runs the decoder itself. rade_helper.py starts a fresh
# decoder for every RADE2 listener, so the new one is used from the next RADE2
# connection. Only when FreeDV renames the decoder program is the RADE sidecar
# restarted (./rade.sh restart), because it picks the name when it starts.
#
# A first install, or an update that needs new system packages, is
# ./install_rade.sh in a terminal.
#
# --revert puts back the decoder that was working before the last update
# (kept in build/previous/) and its source version, then rebuilds the page.
#
# Exit status: 0 = updated, reverted or already up to date; anything else = see the
# last [ERROR] line (nothing was changed, or the old decoder and its source
# were put back).
# =============================================================================
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RADE_C_DIR="${RADE_C_DIR:-$HOME/rade_c}"
BIN="$RADE_C_DIR/build/src"
KEEP="$RADE_C_DIR/build/previous"

info()  { echo "[INFO]  $*"; }
ok()    { echo "[OK]    $*"; }
warn()  { echo "[WARN]  $*"; }
error() { echo "[ERROR] $*"; }

# rade_c's receiver is rade_rx_iq since 2026-11-20 (rade_c #37); radae_rx is
# the old name.
rx_bin() { [[ -x "$BIN/rade_rx_iq" ]] && echo "$BIN/rade_rx_iq" || echo "$BIN/radae_rx"; }
# A decoder that answers --help with its --v2 option is one that runs.
rx_works() { local b; b="$(rx_bin)"; [[ -x "$b" ]] && "$b" --help 2>&1 | grep -q -- '--v2'; }

# RADE V2 callsigns: FreeDV's "RADE reliable text" is not in rade_c's own
# receiver, so rade_c-patches/rade-v2-text.patch adds it (FreeDV's own
# rade_text.cpp; rade_rx_iq then prints "rade_text: <call>"). The patch is
# taken off before FreeDV's source is updated, so git pull sees FreeDV's files
# as FreeDV made them, and put back on before the build. If a new rade_c no
# longer fits it, rade_c is built without it: V2 decodes as before, without
# callsigns.
RADE_TEXT_PATCH="$HERE/rade_c-patches/rade-v2-text.patch"
rade_text_on()   { [[ -f "$RADE_TEXT_PATCH" ]] && git -C "$RADE_C_DIR" apply -R --check "$RADE_TEXT_PATCH" 2>/dev/null; }
rade_text_fits() { [[ -f "$RADE_TEXT_PATCH" ]] && git -C "$RADE_C_DIR" apply --check "$RADE_TEXT_PATCH" 2>/dev/null; }
rade_text_off()  { if rade_text_on; then git -C "$RADE_C_DIR" apply --whitespace=nowarn -R "$RADE_TEXT_PATCH"; fi; return 0; }
rade_text_put()  { rade_text_on && return 0; rade_text_fits && git -C "$RADE_C_DIR" apply --whitespace=nowarn "$RADE_TEXT_PATCH"; }

# The web page is rebuilt after every change of decoder.
rebuild_page() {
    if [[ -f "$HERE/recompile.sh" ]]; then
        info "Rebuilding the web page (./recompile.sh --frontend)…"
        if ( cd "$HERE" && bash ./recompile.sh --frontend ); then
            ok "Web page rebuilt"
        else
            warn "The web page did not rebuild — run it by hand:  ./recompile.sh --frontend"
        fi
    else
        warn "recompile.sh not found in $HERE — web page not rebuilt"
    fi
}
# The sidecar chose the decoder's file name when it started.
sidecar_if_renamed() {
    local new_name; new_name="$(basename "$(rx_bin)")"
    if [[ "$new_name" != "$1" ]] && pgrep -f rade_helper.py >/dev/null 2>&1 && [[ -x "$HERE/rade.sh" ]]; then
        info "The decoder is now called $new_name — restarting the RADE sidecar"
        ( cd "$HERE" && ./rade.sh restart ) && ok "RADE sidecar restarted" \
            || warn "Could not restart it — run ./rade.sh restart"
    else
        ok "In use from the next RADE2 connection — no receiver restart needed"
    fi
}

if [[ "${1:-}" == "--revert" ]]; then
    echo "=== RADE V2 decoder: back to the previous version — $(date '+%Y-%m-%d %H:%M:%S') ==="
    if [[ ! -f "$KEEP/commit" ]] || [[ ! -d "$RADE_C_DIR/.git" ]]; then
        error "No previous decoder is kept here — nothing to go back to"
        exit 2
    fi
    PREV="$(cat "$KEEP/commit")"
    CUR="$(git -C "$RADE_C_DIR" rev-parse HEAD 2>/dev/null || echo unknown)"
    if [[ "$CUR" == "$PREV" ]]; then
        ok "The RADE V2 decoder is already the previous version (${PREV:0:8})"
        exit 0
    fi
    OLD_NAME="$(basename "$(rx_bin)")"
    rade_text_off
    if ! git -C "$RADE_C_DIR" reset -q --hard "$PREV" 2>/dev/null; then
        rade_text_put
        error "Version ${PREV:0:8} is not in $RADE_C_DIR any more — nothing was changed"
        exit 4
    fi
    rade_text_put || true
    for f in rade_rx_iq radae_rx lpcnet_demo; do
        [[ -f "$KEEP/$f" ]] && cp -p "$KEEP/$f" "$BIN/$f"
    done
    if ! rx_works; then
        error "The kept decoder does not answer — run ./update_rade.sh to build the current one"
        exit 5
    fi
    ok "RADE V2 decoder back to ${PREV:0:8} (was ${CUR:0:8})"
    rebuild_page
    sidecar_if_renamed "$OLD_NAME"
    echo "=== Done: RADE V2 decoder at $(git -C "$RADE_C_DIR" rev-parse --short HEAD) ==="
    exit 0
fi

echo "=== RADE V2 decoder update — $(date '+%Y-%m-%d %H:%M:%S') ==="

if [[ ! -d "$RADE_C_DIR/.git" ]]; then
    error "No RADE V2 decoder at $RADE_C_DIR — install it once with ./install_rade.sh"
    exit 2
fi
missing=()
for c in git cmake make; do command -v "$c" >/dev/null 2>&1 || missing+=("$c"); done
command -v cc >/dev/null 2>&1 || command -v gcc >/dev/null 2>&1 || missing+=("a C compiler")
if (( ${#missing[@]} )); then
    error "Missing: ${missing[*]} — run ./install_rade.sh in a terminal (it installs them)"
    exit 2
fi

# ── 1. FreeDV's latest ──────────────────────────────────────────────────────
OLD="$(git -C "$RADE_C_DIR" rev-parse HEAD 2>/dev/null || echo unknown)"
if ! git -C "$RADE_C_DIR" fetch origin --quiet 2>/dev/null; then
    error "GitHub could not be reached — nothing was changed"
    exit 3
fi
NEW="$(git -C "$RADE_C_DIR" rev-parse origin/main 2>/dev/null || echo unknown)"
if [[ "$OLD" == "$NEW" ]] && rx_works; then
    if rade_text_on; then
        ok "The RADE V2 decoder is up to date (${OLD:0:8}) — nothing to do"
        exit 0
    elif ! rade_text_fits; then
        ok "The RADE V2 decoder is up to date (${OLD:0:8}) — nothing to do (built without V2 callsigns: the callsign patch does not fit this version)"
        exit 0
    fi
    info "Adding the RADE V2 callsign reading to the decoder (${OLD:0:8})"
fi
OLD_NAME="$(basename "$(rx_bin)")"
TEXT_WAS_ON=false
rade_text_on && TEXT_WAS_ON=true

if [[ "$OLD" != "$NEW" ]]; then
    info "FreeDV has a newer version: ${OLD:0:8} → ${NEW:0:8}"
    git -C "$RADE_C_DIR" log --oneline --no-decorate "$OLD..$NEW" 2>/dev/null | head -20 | sed 's/^/        /'
    rade_text_off
    if ! git -C "$RADE_C_DIR" pull --ff-only --quiet 2>/dev/null; then
        rade_text_put
        error "Cannot fast-forward $RADE_C_DIR (local changes?) — see: cd $RADE_C_DIR && git status"
        exit 4
    fi
    ok "Source updated"
fi
if rade_text_put; then
    ok "RADE V2 callsign reading: on"
else
    warn "The RADE V2 callsign patch does not fit FreeDV's version ${NEW:0:8} — building without V2 callsigns"
fi

# ── 2. Build, keeping the working decoder aside ─────────────────────────────
# Kept aside with the source version it was built from, for --revert.
mkdir -p "$KEEP"
rm -f "$KEEP/commit" "$KEEP"/rade_rx_iq "$KEEP"/radae_rx "$KEEP"/lpcnet_demo
for f in rade_rx_iq radae_rx lpcnet_demo; do
    [[ -x "$BIN/$f" ]] && cp -p "$BIN/$f" "$KEEP/$f"
done
[[ -x "$KEEP/rade_rx_iq" || -x "$KEEP/radae_rx" ]] && [[ "$OLD" != unknown ]] && echo "$OLD" > "$KEEP/commit"

# The decoder that was working, and its source with it: left at the new
# commit, the source would make the next run (and the panel's check) believe
# the update had been made.
put_back() {
    local f
    for f in rade_rx_iq radae_rx lpcnet_demo; do
        [[ -f "$KEEP/$f" ]] && cp -p "$KEEP/$f" "$BIN/$f"
    done
    rade_text_off
    [[ "$OLD" != unknown && "$OLD" != "$NEW" ]] && git -C "$RADE_C_DIR" reset -q --hard "$OLD"
    if $TEXT_WAS_ON; then rade_text_put; fi
    return 0
}

info "Building the RADE V2 decoder (a minute or two)…"
if ! { cmake -S "$RADE_C_DIR" -B "$RADE_C_DIR/build" -DCMAKE_BUILD_TYPE=Release \
       && cmake --build "$RADE_C_DIR/build" -j"$(nproc)"; }; then
    put_back
    error "The build failed — the decoder that was working is back in place."
    error "If FreeDV now needs new packages, run ./install_rade.sh in a terminal."
    exit 5
fi
if ! rx_works || [[ ! -x "$BIN/lpcnet_demo" ]]; then
    put_back
    error "The new decoder does not answer — the one that was working is back in place."
    exit 5
fi
ok "RADE V2 decoder built: $(rx_bin)"

# ── 3. The web page ─────────────────────────────────────────────────────────
rebuild_page
sidecar_if_renamed "$OLD_NAME"
echo "=== Done: RADE V2 decoder at $(git -C "$RADE_C_DIR" rev-parse --short HEAD) ==="
exit 0
