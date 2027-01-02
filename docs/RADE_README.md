# RADE v1 Digital Voice for PhantomSDR-Plus

> **Port 9012.** On a station set up by `install.sh` the sidecar listens only inside the computer, on `PORT_RADE` (9012), and the page reaches it as `/rade` on the public port 9000 through `proxy.py`, so there is nothing to open on the router.

**RADE** (Radio AutoencoDEr) is FreeDV's flagship HF digital voice mode. It uses a Machine Learning / DSP hybrid (the FARGAN neural vocoder) to deliver high-quality speech over HF radio at SNRs as low as −2 dB, in just 1500 Hz of RF bandwidth — narrower than an SSB signal.

This document covers the complete integration of RADE v1 receive support into PhantomSDR-Plus, implemented as a Python sidecar (`rade_helper.py`) that bridges the browser to the `radae_rxe.py` + `lpcnet_demo` decode pipeline.

It also decodes **RADE V2**, the new waveform of FreeDV 3.0, with the **RADE2** button — see [RADE V2 — RADE2](#rade-v2--rade2).

## Installing it — the short way

```bash
cd ~/PhantomSDR-Plus
./install_rade.sh
```

That is the whole installation. The script installs the system packages through whichever package manager the machine has (apt, pacman, dnf or zypper), falls back to pip for anything a distribution does not ship, upgrades `websockets` if the distro version is older than the 11.0 the sidecar needs, clones and builds radae, checks the model weights, rebuilds the frontend and starts the sidecar. On Ubuntu 22.04 it hands over to `install_rade_ubuntu22.sh` for you. `./install.sh` offers to run it as part of the normal PhantomSDR-Plus installation, so on a fresh machine RADE is already there. It also builds FreeDV's rade_c for RADE V2; if that step fails, RADE V1 is installed anyway.

**This document explains how RADE works and how to run it.** The installation is always done by `./install_rade.sh` (or by `./install.sh`, which offers it).

---

## Table of Contents

1. [Installing it — the short way](#installing-it--the-short-way)
2. [How It Works](#how-it-works)
3. [Architecture Overview](#architecture-overview)
4. [RADEL vs RADEU](#radel-vs-radeu)
   - [RADE V2 — RADE2](#rade-v2--rade2)
5. [Prerequisites](#prerequisites)
6. [Sidecar control](#sidecar-control)
7. [Port 9012](#port-9012)
8. [Using RADE in the Browser](#using-rade-in-the-browser)
   - [FreeDV Reporter, receive only](#freedv-reporter-receive-only)
   - [NORA V2](#nora-v2)
   - [Mondrian](#mondrian)
   - [PACE V1](#pace-v1)
   - [AUTO](#auto)
9. [Verification and Debugging](#verification-and-debugging)
10. [Environment Variables](#environment-variables)
11. [Troubleshooting](#troubleshooting)
12. [Updating RADE v1](#updating-rade-v1)

---

## How It Works

RADE v1 cannot run in the browser — it requires PyTorch and the FARGAN neural vocoder, which are too large for WASM. The solution is a Python sidecar process (`rade_helper.py`) that runs on the same server as PhantomSDR-Plus.

> **Important:** `freedv_rx` from the codec2 repository does **not** support RADEV1. The RADE decode pipeline lives entirely in the separate `radae` repository by David Rowe (VK5DGR). Do not attempt to use codec2's `freedv_rx` for RADE.

When you select RADE in the browser:

1. The frontend sets the underlying demodulation to USB or LSB — the C++ server demodulates the SSB signal as normal.
2. The raw demodulated PCM is tapped in `audio.js` **before** any mute or squelch gating — `radae_rxe.py` needs continuous input to maintain frame sync.
3. Each PCM chunk is zero-padded from real f32 to complex f32 (real + 0.0 imaginary) — this is what `radae_rxe.py` expects on stdin.
4. The sidecar pipes those samples into `radae_rxe.py`, which outputs vocoder features.
5. `lpcnet_demo -fargan-synthesis` converts the features into s16 speech at 16000 Hz.
6. The sidecar converts s16 → f32 and sends it back to the browser as binary WebSocket frames.
7. The browser plays the decoded speech via the Web Audio API at 16000 Hz.

The C++ server (`spectrumserver.cpp`) is not modified at all.

---

## Architecture Overview

```
┌────────────────────────────────────────────────────────────────────┐
│  Browser                                                           │
│                                                                    │
│  Decoder → "RADE v1 — RADEL (LSB)" / "RADEU (USB)"               │
│       │                                                            │
│  audio.js ── demod cmd (LSB/USB) ──────────► C++ spectrumserver   │
│       │                                              │             │
│       │  raw SSB PCM @ audioOutputSps ◄─────────────┘             │
│       │  (tapped before mute gate, zero-padded to complex f32)     │
│       │                                                            │
│       │  binary WebSocket ──► ws://host:9000/rade                       │
│       ▼                                                            │
├────────────────────────────────────────────────────────────────────┤
│  rade_helper.py  (port 9012)                                       │
│                                                                    │
│  resample to 8000 Hz if needed                                     │
│  zero-pad real f32 → complex f32 pairs                             │
│       │ stdin pipe                                                  │
│       ▼                                                            │
│  radae_rxe.py  --model_name model19_check3/.../checkpoint_100.pth  │
│       │ stdout pipe (vocoder features f32)                         │
│       ▼                                                            │
│  lpcnet_demo  -fargan-synthesis  -  -                              │
│       │ stdout (s16 PCM @ 16000 Hz)                                │
│       │ converted → f32 by sidecar                                 │
│       │ binary WebSocket frames ──► browser                        │
│       ▼                                                            │
├────────────────────────────────────────────────────────────────────┤
│  Browser                                                           │
│                                                                    │
│  _radePlayPCM() → AudioContext.createBuffer(16000 Hz) → speaker   │
└────────────────────────────────────────────────────────────────────┘
```

---

## RADEL vs RADEU

RADE v1 is always transmitted over SSB. FreeDV works RADE on **USB on every band**, so RADEU is the default here too; RADEL is kept for a station that still transmits on LSB. On USB the same channel sits 3 kHz lower on the dial than on LSB (7177 kHz LSB = 7174 kHz USB); the FreeDV markers on the waterfall use the USB dials.

| Mode  | Sideband | Use on bands                             |
|-------|----------|------------------------------------------|
| RADEU | USB      | every band — the default                |
| RADEL | LSB      | only for a station still on LSB         |

---

## RADE V2 — RADE2

**RADE V2** is the new waveform of FreeDV 3.0: about 800 Hz wide instead of 1500 Hz, with no pilot symbols, and about 3 dB more sensitive at low SNR. It is a stable FreeDV mode. PhantomSDR-Plus decodes it next to RADE V1:

| Button | Version | Sideband | Filter |
|---|---|---|---|
| **RADE2** | RADE V2 | USB on every band | 1040–1930 Hz |
| **RADE1** (RADEU / RADEL) | RADE V1 | USB / LSB | 700–2200 Hz |

V2 is decoded on the server by FreeDV's C port **rade_c** (`rade_rx_iq --v2` and its own `lpcnet_demo`), built in its own folder `~/rade_c`, so the V1 installation in `~/radae` is never touched. `./install_rade.sh` clones and builds it (step "rade_c (RADE V2)"); if that step fails it only warns, and RADE V1 is installed anyway. `rade_helper.py` uses rade_c from the next RADE2 connection — no restart is needed — and without it RADE2 tells the listener "RADE V2 is not installed on this station yet". A V2 decode costs about 1 % of one CPU core per listener (V1: about 70–80 %).

**On the air**

- Tune within about **±30 Hz** of the station's frequency. One carrier off (about 30–90 Hz) V2 does not lock; the panel says *V2 signal ~62 Hz off — tune up* (or *down*) with a **▲ Tune up 62 Hz** / **▼ Tune down 62 Hz** button that moves the dial, and /mobile shows the same on its RADE status line. The hint appears only when the decoder reports it steadily for about 2 seconds — never for RADE V1, and not on ordinary voice. It needs rade_c from 17 November 2026 or later.
- Each over starts **2–3 s late**: while V2 locks it keeps the signal, then plays the beginning of the over.
- Below about **−2 dB SNR** V2's audio is muted and the panel says "Searching for signal…" — unless the last 2 seconds look like real V2 (the decoder sees its signal most of the time and its frequency estimate stays steady); then it plays down to about **−6 dB**. On busy LSB phone frequencies heard on USB (40 m) V2 can lock onto ordinary voices and play garbled sound; those never look steady, so they stay muted. `RADE_V2_MIN_SNR` and `RADE_V2_WEAK_SNR` set the two levels.
- Between overs the panel goes back to "Searching for signal…".

**To bring the decoder up to date**, run `./update_rade.sh` — or press **⬆ SOFTWARE UPDATE… → Update…** on the admin panel's Dashboard — and new RADE2 connections then use the new build. It fetches and builds FreeDV's latest rade_c, keeps the decoder that was working (and puts it back if the new one does not build), and rebuilds the web page; the server is not rebuilt and no receiver is restarted. `./update_rade.sh --revert` (or **⬆ SOFTWARE UPDATE… → Go Back…**) goes back to the decoder the last update replaced. The same update brings in rade_c's fixes before that: the update of 17 November 2026 added the tuning hint and stops V2 from locking onto a station one carrier off. `install_rade.sh` and `update_rade.sh` also build FreeDV's own callsign code into the decoder (`rade_c-patches/rade-v2-text.patch`), so the RADE panel and FreeDV Reporter show the callsigns of V2 stations. The patch is taken off before FreeDV's source is updated and put back before the build; if a newer rade_c no longer fits it, the decoder is built without it and V2 still decodes, without callsigns.

---

## Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| PhantomSDR-Plus | any | with Vite/Svelte frontend |
| Linux | Ubuntu 24.04+ / Debian Bookworm+ | tested |
| Python | 3.8+ | for `rade_helper.py` and `radae_rxe.py` |
| radae repo | latest master | provides `radae_rxe.py` and `lpcnet_demo` |
| cmake | 3.10+ | to build `lpcnet_demo` from radae |
| PyTorch | 2.0+ | required by `radae_rxe.py` |
| Node.js | 16+ | for `npm run build` |
| websockets (Python) | 10–16+ | `pip3 install websockets` — all versions supported |
| matplotlib | any | required by `radae_rxe.py` at import time |
| numpy | 1.23+ | required; also enables resampling |
| scipy | any | optional, enables accurate resampling |

---

## Sidecar control

**You normally do not need a separate RADE control script.** The receiver launchers start the sidecar once the server is confirmed up, restart it if it exits, and report its state in their closing summary — `✔ RADE sidecar running`, or a `·` note explaining why it was not activated (not installed, `RADE_ENABLED=0`, or no `python3`). `./stop-websdr.sh` stops it along with the server. To run the server without RADE, start it with `RADE_ENABLED=0`.

`rade.sh` ships for standalone use — running the sidecar without the PhantomSDR-Plus launcher, or testing it on its own:

```bash
chmod +x ~/PhantomSDR-Plus/rade.sh
cd ~/PhantomSDR-Plus
./rade.sh start      # start sidecar with self-restarting watchdog
./rade.sh stop       # stop sidecar + watchdog + all lpcnet_demo children
./rade.sh restart    # stop then start cleanly
./rade.sh status     # show running / stopped + process info
```

Sidecar activity is logged to `~/PhantomSDR-Plus/rade.log`:

```bash
tail -f ~/PhantomSDR-Plus/rade.log
```

> **Do not mix the two while the server is running.** If a launcher's watchdog is active it will bring the sidecar back within about five seconds, so `./rade.sh stop` looks like it failed. To stop RADE while the server runs, either start the server with `RADE_ENABLED=0`, or stop everything with `./stop-websdr.sh`.

> If you do run `rade.sh` standalone, **always use `./rade.sh stop`** — `pkill -f rade_helper.py` alone will not beat its own watchdog, which respawns the process within 3 seconds.

---

## Port 9012

The sidecar listens on TCP port **9012**, inside the computer only. The browser reaches it through `proxy.py` as `/rade` on the public port 9000, so no other port has to be opened on the router or in a firewall.

```bash
# Is the sidecar listening?
ss -tlnp | grep 9012
```

---

## Using RADE in the Browser

1. Open your PhantomSDR-Plus web interface
2. Find active stations at **[qso.freedv.org](https://qso.freedv.org)**
3. Tune to the station's dial frequency
4. In **Decoder Options**, select:
   - **RADE v2 · RADE2** for RADE V2, USB on every band
   - **RADE v1 — RADEU (USB)** on every band (the usual one)
   - **RADE v1 — RADEL (LSB)** only for a station still transmitting on LSB
5. Click **Decoder: ON**

### The RADE1 button (one-touch)

Steps 4 and 5 can be replaced by a single press. The **RADE1** button does it for both sidebands: the first press starts RADE V1 on USB (the button reads *RADE1 U*), the second switches it to LSB (*RADE1 L*), the third switches it off. It is available in three places:

- next to the **Mode** heading on the main panel;
- inside the **Modes** popup window;
- inside the **Bands** popup window.

Pressing one selects the decoder, switches the decoder ON, closes the popup you pressed it in, and scrolls the RADE panel into view. The button turns blue while RADE is running. **Press the same button again to switch RADE off** — the panel closes and mode and passband revert as described below. The buttons, the **Decoder Options** dropdown and the ON/OFF button all share the same state.

A **RADE2** button sits before RADE1 in the same three places (and a RADE2 button on `/mobile`); it starts RADE V2 on USB — see [RADE V2 — RADE2](#rade-v2--rade2).

Choosing another mode while RADE runs — a mode button (LSB, USB, AM, FM, CW …), the Modes pop-up or the **l**, **u**, **a**, **q** and **f** keys — switches RADE off, as pressing its button again would, and the receiver goes to the mode you chose. Another RADE button still switches between the RADE decoders, and mode changes the page makes by itself (the band plan while tuning, a link) leave RADE running.

### FreeDV Reporter

**📡 FreeDV Reporter** in the RADE panel opens a live list of the FreeDV stations on the band you are tuned to (from qso.freedv.org): callsign, locator, frequency, whether they are transmitting, their mode — **RADEV1** or **RADEV2** — and whom they last heard. A small **USB** or **LSB** after the frequency is the sideband the station's own FreeDV reports; only newer FreeDV versions with rig control send it.

Click a station's frequency to tune to it. With RADE on, the decoder follows the station: a **RADEV2** station starts **RADE2**; a **RADEV1** station starts **RADE1** on the sideband it reports or, when it reports none, on USB. A station that has not transmitted yet leaves RADE2 on if it is on.

### Callsigns heard

FreeDV sends the operator's callsign with every over: RADE V1 at the end of the over, RADE V2 every few seconds during it. The decoder reads it, and the RADE panel shows the last five under its status line as **Heard VK5KVA · 12 dB · 19:21 UTC**, the newest first. A callsign is shown only when it decodes without error, so on a weak or fading signal some overs bring none. RADE V2 callsigns need the station's V2 decoder built with FreeDV's callsign code (see [RADE V2](#rade-v2--rade2)).

### Panel indicator states

| Indicator | Meaning |
|---|---|
| 🔴 Red — "Connecting to sidecar…" | Port 9012 unreachable or sidecar not running |
| 🟡 Yellow — "Searching for signal…" | Sidecar connected, no RADE frame detected yet |
| 🟡 Yellow — "V2 signal ~62 Hz off — tune up / down" | RADE V2 only: a V2 station one carrier off; the **▲ / ▼ 62 Hz** button retunes |
| 🟢 Green — "Synced · SNR x.x dB" | Decoding — speech is playing |

### When you turn the decoder OFF

Mode and passband automatically revert to the correct default for the current frequency as defined in `bands-config.js` — identical to FAX, NAVTEX, FSK.

---

## FreeDV Reporter, receive only

The station can list itself on [FreeDV Reporter](https://qso.freedv.org) as a **receive-only** station, so FreeDV operators see that they are heard there:

- **One row per frequency.** Each frequency where listeners run a RADE decoder gets its own row, under the station's callsign and locator; listeners within 300 Hz of each other share a row. At most **4 rows**: when more frequencies are in use, those with the most listeners are listed.
- A row appears after a listener has stayed **10 seconds** on a frequency, and goes **30 seconds** after its last listener leaves or tunes away.
- Each row reports what its decoders hear: the mode (**RADEV1** or **RADEV2**), the SNR and the callsigns read from the overs (see [Callsigns heard](#callsigns-heard)). Its message is *PhantomSDR-Plus WebSDR, receive only*, and its software *PhantomSDR-Plus* with the version.
- Nothing about the listeners is reported: no addresses, names or numbers.
- In the RADE window's **FreeDV Reporter** list, this station's own rows are highlighted in light blue with a *this receiver* tag beside the callsign (screen readers say *this receiver* too), and come first, above the transmitting stations. A radio of the sysop's on the same callsign is not marked.

**Switching it on.** It is **off** by default. On the admin panel's **Dashboard**, in the **SYSTEM HEALTH** card, tick **FreeDV Reporter, receive only** under the RADE lines; the line below it then says *on as SV1ABC KM17VX - listed while listeners decode RADE*, or which frequencies are listed. Unticking it takes every row off within a few seconds. The setting is kept in `admin_config.json` (`"freedv_reporter": true`).

**What it needs:**

- `siteCallsign` (or a callsign in `siteSysop`) and `siteGridSquare` in `frontend/site_information.json`; the locator is sent with 6 characters.
- The RADE sidecar (`rade_helper.py`, see [Sidecar control](#sidecar-control)): it holds the connections to qso.freedv.org, so the station needs outgoing https access.
- For RADE V2 callsigns, the V2 decoder built with the callsign patch: `./update_rade.sh` (or **⬆ SOFTWARE UPDATE… → Update…**) adds it. RADE V1 callsigns need nothing more.

When a row opens, `rade.log` says `[FreeDV Reporter] listed as SV1ABC, receive only, on 14.2360 MHz`.

---

## NORA V2

**NORA V2** is a neural digital voice mode by Pieter Ibelings, N4IP ([github.com/ibelinp/nora-vocoder](https://github.com/ibelinp/nora-vocoder), MIT licence). It carries speech in less than 1 kHz on USB, about 1.1 to 1.9 kHz above the dial, and keeps decoding on weak signals. Unlike RADE it is decoded **in the listener's browser**: the page loads the author's decoder, built for the web, with its weights (about 7 MB, loaded once and then kept by the browser). The station needs nothing installed for it, and it decodes without the RADE sidecar.

- **Starting it.** Press **NORA**, the third of the six buttons next to the **Mode** heading (after **PACE**, before **MOND**, **RADE2** and **RADE1**, also in the **Modes** popup window), or pick **Nora v2** in the **Decoder** list, after DRM. On `/mobile` it is the **NORA** chip. Pressing another of the five buttons switches straight to that decoder; any other mode switches NORA off.
- **Tuning.** Tune the station's dial frequency (on 40 m, 7.177 MHz). The decoder finds a station up to about 150 Hz off.
- **The panel** shows *Decoder OK* when the decoder is loaded and *Frame Sync* while it hears a NORA signal, with the SNR, the frequency offset and the callsigns heard (the last five, with locator, SNR and time UTC). Screen readers say when a signal is found or lost and read each callsign.
- **Sound.** While NORA runs, the only sound is decoded speech: the receiver's own audio is muted, as with RADE. From antenna to ear NORA adds about 0.6 s.
- **Lossless audio.** Every digital voice decoder (RADE V1, RADE V2, NORA V2, Mondrian and PACE V1) is fed lossless FLAC, never Opus. While one runs, the page tells the server that it takes no Opus, and the server keeps that listener on FLAC, also on a station whose `audio_compression` is `"opus"`; C-QUAM cannot switch it to Opus meanwhile. When the decoder stops, the listener returns to the station's own setting. Nothing to set.

### NORA Map

**NORA Map** in the NORA panel opens a live list of the stations on the [NORA map](https://hamdv.rfcake.com) (hamdv.rfcake.com, run by NORA's author) on the band you are tuned to: callsign, locator, frequency, whether they are transmitting, their mode and whom they last heard. **RADE too**, ticked by default, adds the RADE stations the map shows. Click a station's frequency to tune to it: a NORA station keeps NORA on, a RADE station starts its RADE decoder. **open in tab** opens the map itself. The station's proxy fetches the list for all listeners together, every 10 seconds (`/nora-map.json`).

### NORA map, receive only

As on FreeDV Reporter (see [FreeDV Reporter, receive only](#freedv-reporter-receive-only)), the station can list itself on the NORA map as a **receive-only** station: one row for each frequency where listeners run NORA V2 (listeners within 300 Hz share a row, at most 4 rows), with the mode **NORAV2**, the SNR and the callsigns heard. A row appears after a listener has stayed 10 seconds on a frequency and goes 30 seconds after the last one leaves. Nothing about the listeners is reported. In the **NORA Map** list this station's own rows are highlighted with a *this receiver* tag and come first, and the NORA panel tells the listener that what the decoder hears is shown on the map.

**Switching it on.** It is **off** by default and separate from FreeDV Reporter: NORA is never sent to FreeDV Reporter, and ticking FreeDV Reporter does not list the station on the NORA map. On the admin panel's **Dashboard**, in **SYSTEM HEALTH**, tick **NORA map (hamdv.rfcake.com), receive only**; the line below it says *on as SV1ABC KM17VX - listed while listeners decode NORA V2*, or which frequencies are listed. The setting is kept in `admin_config.json` (`"nora_reporter": true`).

**What it needs:** `siteCallsign` and `siteGridSquare`, as for FreeDV Reporter, and the RADE sidecar running. The browser tells the sidecar what its decoder hears, and the sidecar reports only listeners that the station's own listener list shows on NORA V2. A listener who already had NORA running when it was switched on presses **NORA** again. When a row opens, `rade.log` says `[NORA map] listed as SV1ABC, receive only, on 7.1770 MHz`.

---

## Mondrian

**Mondrian** is the wider neural digital voice mode by the same author, Pieter Ibelings, N4IP ([github.com/ibelinp/mondrian-vocoder](https://github.com/ibelinp/mondrian-vocoder), MIT licence): a 2.3 kHz signal on USB, 350 to 2650 Hz above the dial, which sounds better than NORA when there is room and a good signal. Like NORA V2 it is decoded **in the listener's browser**, with the author's **Mondrian Lite** weights (3.2 MB, loaded once and then kept by the browser). Lite receives the same signal as full Mondrian, from full and Lite stations alike, with a quarter of the computing, so it keeps up on ordinary computers and phones; the full 15 MB weights ran only about three times faster than real time on a fast PC. The station needs nothing installed for it.

- **Starting it.** Press **MOND**, the fourth of the six buttons next to the **Mode** heading (after **PACE** and **NORA**, also in the **Modes** popup window), or pick **Mondrian** in the **Decoder** list, after Nora v2. On `/mobile` it is the **MOND** chip. The mode under the frequency reads **MOND** (USB, 150–2850 Hz).
- **Tuning.** Tune the station's dial frequency; the decoder finds a station up to about 200 Hz off.
- **The panel** is NORA's window, titled *Mondrian*, with the same lamps, SNR, offset and callsigns heard. Mondrian, NORA and RADE cannot decode each other: both ends must use the same mode.
- **NORA Map and the map listing.** The **NORA Map** list shows the Mondrian stations as well, and a click on one starts Mondrian. With **NORA map (hamdv.rfcake.com), receive only** on, the station is also listed for the listeners who decode Mondrian, with the mode **MONDRIAN1**. Mondrian is never sent to FreeDV Reporter.
- **Carriers and static crashes (1 January 2027).** The decoder is the author's version of 1 January 2027: it finds steady carriers on top of the signal (a broadcast station, someone tuning up) and takes out up to four at a time, and it limits static crashes. In a test with two strong carriers on a Mondrian signal, the old decoder locked only a fifth to a third of the time and read no callsign; the new one kept the whole speech and the callsign. The signal and the weights are unchanged, so old and new stations work together.

---

## PACE V1

**PACE V1** is the newest neural digital voice mode by the same author, Pieter Ibelings, N4IP ([github.com/ibelinp/pace-vocoder](https://github.com/ibelinp/pace-vocoder), MIT licence), made for weak signals: one carrier only 600 Hz wide, 1200 to 1800 Hz above the dial on USB. On the author's tests most words still come through at −8 dB, where NORA V2 and RADE V2 lose many; on strong signals NORA V2 sounds a little better and has less delay. Like NORA V2 it is decoded **in the listener's browser**, with the author's weights (6.9 MB, loaded once and then kept by the browser). The station needs nothing installed for it.

- **Starting it.** Press **PACE**, the second of the six buttons next to the **Mode** heading (after **AUTO**, before **NORA**, also in the **Modes** popup window), or pick **PACE v1** in the **Decoder** list, before Nora v2. On `/mobile` it is the **PACE** chip. The mode under the frequency reads **PACE** (USB, 1100–1900 Hz).
- **Tuning.** Tune the station's dial frequency; the decoder finds a station up to about 50 Hz off, so tune more carefully than for NORA.
- **The panel** is NORA's window, titled *PACE V1*, with the same lamps, SNR, offset and callsigns heard (PACE sends the callsign at both ends of an over and in pauses). The author measures about 0.84 s from mouth to ear. PACE, NORA, Mondrian and RADE cannot decode each other: both ends must use the same mode.
- **NORA Map and the map listing.** The **NORA Map** list shows the PACE stations as well, and a click on one starts PACE. With **NORA map (hamdv.rfcake.com), receive only** on, the station is also listed for the listeners who decode PACE, with the mode **PACEV1**. PACE is never sent to FreeDV Reporter.
- **Version 1.0.4 (1 January 2027).** Fewer dropouts after lost audio (a sound card or a busy computer that drops or adds a few milliseconds), in strong echoes, and when a receive filter cuts into the signal. The author asks for a receive filter that keeps at least 1100 to 1900 Hz; the **PACE** button sets exactly that, so if you narrow the passband by hand, do not go inside it. The signal and the weights are unchanged.

---

## AUTO

**AUTO** finds the digital voice mode for you. It is the first of the six buttons next to the **Mode** heading (before **PACE**, also in the **Modes** popup window); on `/mobile` it is the **AUTO** chip before **PACE**. While it is on, the page looks at the stations reported near the dial and runs the right decoder itself.

- **Where it looks.** The **NORA map** (hamdv.rfcake.com) and **FreeDV Reporter**; `/mobile` uses the NORA map only. A station counts when it is reported within 300 Hz of the dial and its map row was updated in the last 15 minutes. AUTO looks every 10 seconds and again just after a retune.
- **Which station it follows.** A station transmitting now comes first, then the one that transmitted most recently, then a radio set to a mode (the row updated last wins), then what a listener there decodes. This receiver's own receive-only row is skipped. When the stations change mode, AUTO follows within about 10–15 seconds of the map showing the change.
- **What it does.** It starts the decoder of that mode (PACE V1, NORA V2, Mondrian, RADE V2, or RADE V1 on the sideband the station reports) with its mode and passband, and tunes the dial to the station's reported frequency. If you tune by hand within 300 Hz of the station, AUTO brings the dial back to it about a second after you stop turning; further away it follows whatever is reported there.
- **Nothing reported.** The decoder that runs is kept and the button turns amber. The receiver is set to USB, the sideband of every digital voice mode (below 10 MHz the band's usual LSB would leave a USB station outside the filter).
- **A station slightly off frequency.** PACE, NORA V2 and Mondrian measure the station's offset. From 20 Hz on, AUTO moves only the receiver onto the station for that over: the dial and the shown frequency stay where they are, and the receiver returns to the dial as soon as the over ends. Smaller offsets are corrected inside the decoders. A RADE V2 station one carrier (about 62 Hz) off, which RADE V2 cannot lock on, is received 62 Hz over until it locks and for the rest of its over. RADE V1, and RADE V2 once locked, correct their offset themselves.
- **Modes this page does not decode** (ESCHER, 700D) are named in the button's hover text, and the decoder is left as it is.
- **Switching it off.** Press **AUTO** again: the decoder keeps running, and if AUTO had set USB the band's own mode comes back. Pressing one of the voice buttons yourself also switches AUTO off.
- **Hover text and screen readers.** The hover text names the station, where it was reported and any receive shift; screen readers hear each choice, each tuning step and each shift, with the callsign spelled out.

---

## Verification and Debugging

### Is the sidecar running?

```bash
ps aux | grep rade_helper | grep -v grep
ss -tlnp | grep 9012
```

### Watch live activity

```bash
tail -f ~/PhantomSDR-Plus/rade.log
```

When a browser connects:
```
[RADE] client connected: x.x.x.x:XXXXX
[RADE] x.x.x.x:XXXXX  sps=12000 sideband=LSB
[RADE] x.x.x.x:XXXXX spawning pipeline (torch_threads=1)
```

### Browser console (F12)

```
[RADE] ▶ ENABLED LSB @ 12000 Hz → helper ws://localhost:9000/rade
```
Good — WebSocket opened. The Hz value matches your server's `audioOutputSps` (typically 8000–12000 Hz).

```
[RADE] sidecar socket error
```
The sidecar is unreachable — check that it is running (`ss -tlnp | grep 9012`) and that `proxy.py` is running.

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `RADE_HELPER_PORT` | `9012` | TCP port the sidecar listens on |
| `RADE_HELPER_HOST` | `0.0.0.0` | Bind address (`127.0.0.1` if behind a proxy) |
| `RADAE_DIR` | `~/radae` | Root of the radae repository |
| `RADE_MODEL` | `RADAE_DIR/model19_check3/checkpoints/checkpoint_epoch_100.pth` | Model weights |
| `LPCNET_DEMO` | `RADAE_DIR/build/src/lpcnet_demo` | lpcnet_demo binary |
| `RADE_AUXDATA` | `1` | Set to `0` to pass `--noauxdata` to `radae_rxe.py` |
| `RADE_TORCH_THREADS` | `1` | PyTorch/OpenBLAS threads per `radae_rxe.py` instance — limits CPU usage |
| `RADE_PIN_CORES` | `1` | Pin each decode pipeline to its own core set; `0` disables pinning |
| `RADE_CORES_PER_CLIENT` | `2` | Cores allocated per client when pinning is enabled |
| `RADE_C_DIR` | `~/rade_c` | Root of rade_c (RADE V2) |
| `RADE_C_RX` | `RADE_C_DIR/build/src/rade_rx_iq` (`radae_rx`) | rade_c receiver program |
| `RADE_C_LPCNET` | `RADE_C_DIR/build/src/lpcnet_demo` | rade_c's own lpcnet_demo |
| `RADE_V2_MIN_SNR` | `-2` | V2 audio is muted below this SNR (dB) |
| `RADE_V2_WEAK_SNR` | `-6` | Down to this SNR (dB) V2 still plays while the signal looks like real V2; set it to `RADE_V2_MIN_SNR` or higher to switch that off |
| `RADE_V2_TARGET_DB` | `-16` | Level V2 speech is brought towards, in dBFS (`0` = off) |

---

## Troubleshooting

### Red banner — "Sidecar not reachable"

```bash
# Is sidecar running?
ps aux | grep rade_helper | grep -v grep

# Start it manually for testing
python3 ~/PhantomSDR-Plus/rade_helper.py &
```

---

### `lpcnet_demo: No such file or directory`

The radae build did not complete. Rebuild:

```bash
cd ~/radae/build
cmake .. && make -j$(nproc)
ls src/lpcnet_demo     # should exist now
```

---

### Yellow indicator — "Searching for signal" — never syncs

- Confirm the sideband: RADEU (USB) on every band; RADEL only if the station transmits on LSB (its FreeDV Reporter entry shows LSB)
- Check [qso.freedv.org](https://qso.freedv.org) to confirm a station is currently transmitting
- RADE v1 uses 30 carriers in 1500 Hz BW — it appears as a compact cluster on the waterfall
- Allow up to 1.5 seconds for acquisition
- RADE2: if the panel says *V2 signal ~62 Hz off*, press its **▲ / ▼ 62 Hz** button (or retune by about 62 Hz)

---

### Multiple simultaneous users

Each browser connection spawns its own independent `radae_rxe.py` + `lpcnet_demo` pair, so each user can tune to a different frequency freely.

By default `radae_rxe.py` uses **all available CPU cores** for PyTorch matrix operations, causing ~900% CPU usage per instance. `rade_helper.py` limits this with two optimisations:

1. `OMP_NUM_THREADS=1` (and MKL/OpenBLAS equivalents) — limits PyTorch to 1 thread
2. Numpy-vectorised audio conversion functions — eliminates Python loop overhead

Result: each instance uses roughly **~8–10%** of one core, sufficient for real-time RADE decode. If you hear audio dropouts, raise to 2 threads:

```bash
RADE_TORCH_THREADS=2 ./start-rx888mk2.sh     # or your receiver's launcher
# standalone: RADE_TORCH_THREADS=2 ./rade.sh restart
```

| Simultaneous RADE users | Approximate CPU |
|---|---|
| 1 | ~9% |
| 5 | ~45% |
| 10 | ~90% |
| 20 | ~180% |

On an i5-12450H (12 threads) with spectrumserver using ~42% and rx888_stream ~11%, you have roughly **1000% headroom** — enough for **20+ simultaneous** RADE users before CPU becomes a concern.

---

## Updating RADE v1

**To update RADE, run `./install_rade.sh` again.** It pulls the latest radae and rade_c, rebuilds them and restarts the sidecar; the receiver itself needs no restart. For the RADE V2 decoder alone, `./update_rade.sh` (or the admin panel's **⬆ SOFTWARE UPDATE… → Update…**) is enough: it asks nothing and needs no sudo.

---

*Developed and tested on PhantomSDR-Plus (sv1btl/PhantomSDR-Plus fork) with RX-888 MK2 on Ubuntu 24.04. The C++ server is not modified.*

*RADE is developed by David Rowe VK5DGR and the FreeDV team.* *See [freedv.org/radio-autoencoder](https://freedv.org/radio-autoencoder).*

---

### Full uninstall and fresh re-install

Here's the full teardown before re-running install_rade.sh:
1. Stop the sidecar cd ~/PhantomSDR-Plus && ./rade.sh stop
2. Remove the radae repo and build rm -rf ~/radae
3. Remove torch (installed in user local) pip3 uninstall -y torch rm -rf ~/.local/lib/python3.11/site-packages/torch*
4. Remove apt Python packages (optional — skip if used by other things) sudo apt-get remove -y python3-numpy python3-scipy python3-matplotlib python3-websockets sudo apt-get autoremove -y
5. Verify everything is gone python3 -c "import torch" 2>&1        # should say ModuleNotFoundError ls ~/radae 2>&1                        # should say No such file or directory
6. Fresh install chmod +x ~/PhantomSDR-Plus/install_rade.sh ~/PhantomSDR-Plus/install_rade.sh


