# PhantomSDR-Plus — Guide

This guide brings together, in one printable document, what a sysop and a listener need most: how to install, configure and run a station, how to use the admin panel, how to listen with the receiver page and its decoders, and what to do when something goes wrong. Every topic ends with a link to its full chapter on GitHub, where all the details are.

The examples use the ports that `install.sh` suggests: **9000** for the public page, **9001** for the main receiver, **9002** and up for further receivers, **9010** for the admin panel. Your station may use others.

## 1. What PhantomSDR-Plus is

PhantomSDR-Plus turns a computer with an SDR receiver into a public **WebSDR**: many listeners, each in their own browser, tune the same receiver independently, with a live waterfall, audio in every common mode and more than thirty decoders running in the page. Nothing has to be installed on the listener's side; a browser on a computer, tablet or phone is enough.

The station runs on Linux. The receiver program (`spectrumserver`) takes the samples from the SDR, computes the waterfall for everybody and demodulates the audio for each listener separately. Around it sit a small web proxy (`proxy.py`) that gives the whole station one public port, an admin panel for remote management, and optional helpers for FreeDV RADE, DRM, statistics and spot reporting.

### Supported receivers

| Receiver | Typical use | Notes |
|---|---|---|
| RX-888 MkII | HF 0–30 MHz, the whole band at once | Direct sampling; the heaviest case for the CPU |
| RTL-SDR (also Blog V4) | VHF/UHF, for example 2 m or the FM band | About 2–3 MHz wide |
| SDRplay RSP1A | HF or VHF | Through SoapySDR |
| Airspy HF+ | HF and parts of VHF | Through SoapySDR |
| HackRF One | wideband | |
| RigExpert Fobos | HF (direct sampling) or VHF/UHF | Through SoapySDR |

One computer can run several receivers, each with a button in the page header, and two computers can share one public address (chapter 7).

### What you need

| | Minimum | Recommended |
|---|---|---|
| Operating system | 64-bit Ubuntu 22.04 / 24.04 / 26.04, Debian 12 / 13, Fedora, Arch or openSUSE Tumbleweed | Ubuntu 24.04 LTS |
| CPU | dual-core, 2 GHz or more | quad-core or better (Ryzen 5 2600, Intel i5-6500T or better) |
| Memory | 4 GB | 8 GB or more |
| Disk | 10 GB free | 20 GB or more on an SSD |
| Graphics | — | AMD or NVIDIA card with OpenCL, which takes the FFT off the CPU |
| Network | 100 Mbps | 1 Gbps |

Every listener receives a continuous stream of audio and waterfall, so the upload speed of your internet connection sets how many listeners the station can carry. For https:// you also need a DNS name; a free dynamic-DNS name is fine.

Full chapter: [Installation Guide — System Requirements](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/INSTALLATION.md#system-requirements)

## 2. Installing

### Run the installer

```bash
cd ~
git clone https://github.com/sv1btl/PhantomSDR-Plus
cd PhantomSDR-Plus
bash install.sh
```

Use the script for your system; they all do the same work and look the same:

| System | Script |
|---|---|
| Ubuntu, Debian | `install.sh` |
| Fedora | `install_fedora.sh` |
| Arch | `install_arch.sh` |
| openSUSE Tumbleweed | `install_opensuse.sh` |

Nothing has to be prepared by hand: no dependency list, no Node.js, no OpenCL packages to hunt down. The installer asks its questions first, then asks for the sudo password once and works on its own: from about twenty minutes to well over an hour, depending on the computer and on whether RADE is installed (its download is the long part). At the end it starts the receiver and prints the address listeners use. Every run writes a report, `install.txt`, with the verdict of each step.

> **Already running PhantomSDR-Plus?** Do not install again — update it (chapter 8). The installer offers to stop a running station first if you do run it.

### The station questions

The installer starts with `configure-station.sh`, which asks five groups of questions. ENTER takes the value shown in brackets.

| # | Asked | Notes |
|---|---|---|
| 1 | Which receiver | The one plugged in is recognised and suggested. For an RTL-SDR it also asks whether it is a Blog V4. |
| 2 | What to receive | Ready choices for each receiver (for example *HF 0–30 MHz* for the RX888, *2 m* for an RTL-SDR), or your own centre frequency and sample rate. |
| 3 | Your station | Callsign, name, e-mail, QTH locator, city and country, antenna, computer, ITU region (suggested from the locator). |
| 4 | Internet | Your public address (IP or DNS name), whether to list the receiver on sdr-list.xyz and on the websdr.org map, and whether to serve it over https:// too. Type a name or an IP here, not a port. |
| 5 | Ports and extras | Admin panel, FreeDV RADE, DRM, statistics, WebSDR relay, start at boot — and the public port. |

The answers are saved in `station.conf`, and from it the wizard writes everything that has to agree: the receiver's `config-<receiver>.toml`, `frontend/site_information.json` and the relay's settings. The start scripts read the frequency and sample rate from `station.conf` themselves, so they never need editing. To change anything later, run the same questions again; ENTER keeps each answer, and on an installed station the change is carried everywhere it is needed:

```bash
bash configure-station.sh          # ask again
bash configure-station.sh --show   # print the current answers
```

### What the installer does

| Step | What happens |
|---|---|
| 1 | Offers to stop the PhantomSDR-Plus services already running (only on a computer that has them) |
| 2 | Detects the distribution, asks the station questions and the sudo password, once |
| 3–6 | Installs every build dependency, with Node.js 22 through nvm if the system's is missing or too old |
| 7 | Builds the receiver program (backend) |
| 8 | Builds the driver for your receiver, with its udev rule, so the server never needs sudo for the device |
| 9 | Writes the receiver's `.toml` and `site_information.json` from your answers |
| 10–11 | Builds the desktop page and the `/mobile` page |
| 12 | Installs OpenCL for the graphics hardware it finds |
| 13 | Installs the admin panel (or, without it, only the proxy on the public port) |
| 14–16 | Installs the WebSDR relay, FreeDV RADE, DRM and the statistics server, if you chose them |
| 17–19 | Adds the KiwiSDR client emulation and rebuilds the backend |
| 20 | Chooses the FFT accelerator — OpenCL only when a device really answers, otherwise the CPU — and sets up start at boot and https:// if you chose them |
| 21–22 | Starts the receiver and prints the summary: the address, the port to forward, and every step with its verdict |

### One port on the router

Everything listeners use goes through one public port, so only that one is forwarded on the router:

| Port | What | Open on the router |
|---|---|---|
| 9000 | the receiver page (`proxy.py`), which also carries `/admin`, `/rade`, `/drm`, `/stats` and `/relay` | **yes, only this one** |
| 9001 | the main receiver (spectrumserver) | no |
| 9002+ | further receivers on the same computer | no |
| 9010 | admin panel | no |
| 9011 | statistics server | no |
| 9012 | FreeDV RADE decoder | no |
| 9013 | WebSDR diversity relay | no |
| 9014 | where Caddy hands https visitors to `proxy.py` | no |
| 9015 | DRM decoder | no |

A port that is already in use is skipped for the next free one. The public port must be 1024 or higher. For https:// forward ports 443 and 80 as well (chapter 7).

### Extras the installer offers

- **FreeDV RADE** digital voice decoding, V1 and V2 (`install_rade.sh`, which can also be run later).
- **DRM** digital shortwave broadcasting, decoded on the server (`setup-drm.sh`).
- **Autorun spot reporter**: background FT8/FT4/JS8/WSPR decoding with reports to PSK Reporter and WSPRnet (chapter 6).
- **Statistics server** for the public statistics page, and the **WebSDR relay** for receive diversity with WebSDRs.
- **Start at boot**, and **https://** with a free certificate.

Full chapter: [Installation Guide](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/INSTALLATION.md)

## 3. Configuration

On a station installed with the station questions, everything in this chapter is already written from your answers. Change it with `bash configure-station.sh` where you can; edit the files below only for what the wizard does not cover.

### The receiver's configuration file

Each receiver has a `config-<receiver>.toml` (for example `config-rx888mk2.toml` or `config-rtl.toml`). The settings you are most likely to touch:

| Section and key | Meaning |
|---|---|
| `[server] port` | the receiver's own port (9001 behind the proxy) |
| `[server] otherusers` | 1 shows the other listeners on the waterfall, 0 hides them |
| `[server] iq` | `true` offers the IQ mode to listeners |
| `[server] threads` | server threads |
| `[websdr] register_online` | list the receiver on sdr-list.xyz |
| `[websdr] name`, `antenna`, `grid_locator`, `hostname` | what the directory listing shows |
| `[input] sps` | sample rate: sets how wide the receiver is |
| `[input] frequency` | the base (centre) frequency in Hz |
| `[input] fft_size` | FFT size; higher gives finer waterfall resolution |
| `[input] accelerator` | `"opencl"`, `"cuda"` or `"none"` |
| `[input] audio_compression` | `"opus"` or `"flac"` |
| `[input] analog_smeter_offset` | the one S-meter calibration, for both meters |
| `[input.defaults] frequency`, `modulation` | where a new listener starts, and in which mode |
| `[input.defaults] volume` | the volume slider position (0–100) of a first-time listener |
| `[limits]` | per-address connection limits (chapter 13) |
| `[activity]` | the activity markers: `enabled = false`, or the bands to watch |
| `[kiwi_emulation] enabled` | `true` lets KiwiSDR software connect (chapter 12) |

Sample rate and FFT size go together:

| Coverage | `sps` | `fft_size` |
|---|---|---|
| 2 MHz | 2048000 | 131072 |
| 3.2 MHz | 3200000 | 131072 |
| 10 MHz | 10000000 | 1048576 |
| 30 MHz | 30000000 | 2097152 |
| 60 MHz | 60000000 | 4194304 |

A changed `.toml` takes effect when the receiver is restarted.

### Two examples

An RTL-SDR on the 2 m band:

```toml
[input]
sps = 2048000
frequency = 145000000
signal = "iq"

[input.driver]
format = "u8"

[input.defaults]
frequency = 145500000
modulation = "FM"
```

An RX-888 MkII on HF, 0–30 MHz by direct sampling:

```toml
[input]
sps = 60000000            # 0-30 MHz
fft_size = 4194304
frequency = 0             # the RX-888 samples from 0 Hz
signal = "real"           # direct sampling gives a real stream, not IQ
accelerator = "opencl"    # "none" if there is no OpenCL device
audio_compression = "flac"

[input.driver]
name = "stdin"
format = "s16"

[input.defaults]
frequency = 7120000
modulation = "LSB"
```

Keep `fft_size` at 4194304 or higher at 60 MSPS: a smaller FFT breaks RADE decoding. 8388608 doubles the waterfall resolution, and the CPU and memory cost with it.

### Receiver drivers

The installer installs the driver of the receiver you chose. To add or reinstall one on a station that is already installed, run its script as your normal user (it calls sudo itself):

| Receiver | Driver script | Start script | Configuration |
|---|---|---|---|
| RX-888 MkII | `./setup-rx888-udev.sh` (the installer builds `rx888_stream`) | `start-rx888mk2.sh` | `config-rx888mk2.toml` |
| RTL-SDR | `./setup-rtlsdr.sh` (`RTL_V4=y` for a Blog V4) | `start-rtl.sh` | `config-rtl.toml` |
| SDRplay RSP1A | `./setup-rsp1a.sh` | `start-rsp1a.sh` | `config-rsp1a.toml` |
| Airspy HF+ | `./setup-airspyhf.sh` | `start-airspyhf.sh` | `config-airspyhf.toml` |
| RigExpert Fobos | `./setup-fobos.sh` | `start-fobos-hf.sh` (HF, 0–25 MHz) / `start-fobos.sh` (25–6000 MHz) | `config-fobos-hf.toml` / `config-fobos.toml` |
| HackRF One | `./setup-hackrf.sh` | `start-hackrf.sh` | `config-hackrf.toml` |

Each script installs a udev rule and adds you to the `plugdev` group, so the receiver never needs sudo: **log out and back in once**, and replug the device. Check that it is seen with `rtl_test` (RTL-SDR), `hackrf_info` (HackRF) or `SoapySDRUtil --find="driver=soapyMiri"` (RSP1A; `driver=fobos`, `driver=airspyhf` for the others).

- The RSP1A uses the open-source driver libmirisdr-5 and needs no background service; SDRplay's own API still works, and `start-rsp1a.sh` picks whichever is installed.
- The Fobos streams one path at a time; starting one of its two start scripts stops the other. Its HF configuration expects OpenCL; without an OpenCL device set `accelerator="none"` there.
- The HackRF writes signed samples, so its configuration needs `format="s8"`.
- For receivers that tune (RTL-SDR, Fobos RF, HackRF), the frequency and sample rate in the start script must match `frequency=` and `sps=` in the configuration; the station questions keep them in step.

### Station information

`frontend/site_information.json` holds what the page shows about the station: `siteSysop` (name and callsign), `siteSysopEmailAddress`, `siteGridSquare`, `siteCity`, `siteHardware`, `siteReceiver`, `siteAntenna`, `siteNote`, `siteIP` (the public address with its port), `siteSDRBaseFrequency` and `siteSDRBandwidth`, `siteRegion` (the IARU region: 1 Europe, Africa, Middle East and northern Asia; 2 the Americas; 3 Asia-Pacific) and `siteChatEnabled`. The admin panel edits it on its **Site Info** page; after a change the page is rebuilt with `./recompile.sh --frontend`.

### Frequency markers

`markers.json` holds your own labels on the waterfall: repeaters, beacons, favourite stations. Edit them most easily on the admin panel's **Markers** page, which also gives each marker a colour. A marker whose mode is a digital mode, such as `FT8`, `NAVTEX` or `DRM`, starts that decoder when clicked. The broadcast lists HFCC and EiBi are added and kept up to date by themselves; station names you do not want can be put on a blacklist.

### The band plan

`frontend/src/bands-config.js` defines the band buttons: each band's edges, its default frequency and mode, its waterfall brightness (Min) and contrast (Max), and the mode of each segment, so that tuning into a CW or LSB segment switches the mode by itself. After a change, rebuild the page with `./recompile.sh --frontend`.

### The start script

Each receiver type has a start script (`start-rx888mk2.sh`, `start-rtl.sh`, `start-rsp1a.sh`, `start-airspyhf.sh`, `start-fobos.sh`, …). It is a launcher and watchdog in one. On a station set up with the station questions it takes the frequency and sample rate from `station.conf`; otherwise only its **RECEIVER CONFIGURATION** block at the top is edited (for example `RX_ARGS="-f 145000000 -s 2048000 -"` for an RTL-SDR). The receiver's arguments can also be given at launch, `RX_ARGS="…" ./start-rtl.sh` (`RX888_ARGS` for the RX888), and the admin panel's **Receivers** page keeps the gain in `main.env`, which every start script reads last.

Full chapter: [Installation Guide — Configuration](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/INSTALLATION.md#configuration)

## 4. Running the station

### Start and stop

```bash
./start-rx888mk2.sh     # or start-rtl.sh, start-rsp1a.sh, start-airspyhf.sh, …
./stop-websdr.sh        # stops the receivers
```

The start script runs the receiver in the background under a watchdog that restarts it if it stops, so **Ctrl+C does not stop it** — use `./stop-websdr.sh`. On a station with several receivers, `start-all.sh` starts them all and `./stop-websdr.sh <name>` stops one.

### Check that it works

1. Follow the log and wait for `Server started normally`:

```bash
tail -f logwebsdr.txt
```

2. Open `http://localhost:9000` on the station, then `http://YOUR_SERVER_IP:9000` from another device on your network, then the public address from outside (a phone on mobile data is a good test of the router forwarding).
3. Click a strong signal: the audio should start and the waterfall should move.
4. Watch the CPU load for a while with `htop` or on the admin panel's Dashboard; an RX888 on 0–30 MHz without OpenCL is the heaviest case.

### Start at boot

```bash
bash setup-autostart.sh            # the start script from station.conf
bash setup-autostart.sh --remove   # no longer start at boot
```

The receiver then starts with the computer without anyone logged in, and stops cleanly at shutdown.

### Rebuilding

After a change to the source code, the band plan or the station information, rebuild with:

```bash
./recompile.sh --both       # or --backend / --frontend
```

### Logs

| File | What is in it |
|---|---|
| `logwebsdr.txt` | the main receiver's log (`logwebsdr-<name>.txt` for the others) |
| `crash.log` | crashes, and what the thermal guard did |
| `install.txt` | the report of the last installer run |
| `logs/` | the admin panel, the proxy, RADE, autorun and other helpers |

All of them can be read, followed and cleared from the admin panel's **Logs** page.

Full chapter: [Installation Guide — Testing and Verification](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/INSTALLATION.md#testing-and-verification)

## 5. The admin panel

### Opening it

The installer sets the panel up when you answer yes; otherwise run `./setup_admin.sh`. Open:

```
http://YOUR_SERVER_IP:9000/admin
```

The first password is **`admin`**. At the first login a one-step wizard asks for a new password — change it straight away. The panel and the proxy run as the systemd services `phantomsdr-admin` and `phantomsdr-proxy`, so they start at boot and come back after a crash:

```bash
sudo systemctl restart phantomsdr-admin
sudo systemctl status phantomsdr-admin phantomsdr-proxy
```

Before the first update from the panel, run `./setup_admin.sh --sudoers` once in a terminal, as your own user: it lets the panel stop and start the station's services, and nothing else.

### The pages

| Page | What it does |
|---|---|
| **Dashboard** | Server status, CPU and memory, top processes, recent log, a terminal; **System Health**; **UPDATES**; the **DRM** and **Receive Diversity** cards |
| **Receivers** | Every receiver, what it covers, its gain and whether it is on the air; change settings, start, stop, rename, delete, add a new one |
| **Config** | View and edit the station's `.toml`, `.sh` and `.json` files |
| **Site Info** | The station's name, location and description |
| **Markers** | Your own frequency markers with colours, the HFCC and EiBi status, an immediate update, the blacklist |
| **Spot Reporting** | The autorun FT8/FT4/JS8/WSPR decoder (chapter 6) |
| **Logs** | Read and follow any log; **Clear Logs** empties them |
| **Chat** | The chat log; delete single messages or clear it all, without a restart |
| **Graphs** | CPU frequency, load, temperature and listeners over 15 minutes to 24 hours |
| **Users** | Every listener; Kick, Ban, network bans, the Time Limiter, a map |
| **Visitors** | Private visitor statistics for 1 to 31 days |
| **Waterfall Message** | A text for one receiver or all, as a banner, a ticker or written into the waterfall |
| **Settings** | Password, folders, ports, start/stop buttons, **HTTPS**, **Thermal Guard**, **Alerts**, **Backup & restore**, appearance |

A **THEME** selector in the top bar chooses Phosphor green, Amber display, Metal panel, Modern dark, Light, or Auto (light by day, dark at night). Below 768 pixels the panel switches to a phone layout with a bottom bar (**DASH**, **RX**, **USERS**, **GRAPHS**, **LOGS**, **☰ MENU**).

### Users: kick, ban and the Time Limiter

The **Users** page lists every listener: name or callsign, location, address, frequency, mode, decoder, time connected and how long they have been idle, with a map. **Kick** disconnects a listener; **Ban ▾** refuses their address for 8, 16 or 24 hours. A whole network can be banned too, by its AS number or provider name, for a flood that comes from many addresses; such a ban stays until you remove it.

The **TIME LIMITER** card disconnects listeners who have stopped using the page: **Off** (the default), 15, 30, 60 or 120 minutes. Use means a click, a key, a touch, the mouse wheel or a CAT knob; just listening, a decoder running alone or a mouse that only moves do not count. The listener is warned a minute before (*"Are you still there?"* with **I'm here**) and afterwards can press **Connect again** — nobody is banned. Listeners on the station's computer or its local network are never disconnected.

### Receivers

Each receiver has **✎ CHANGE SETTINGS**, **■ STOP** / **▶ START** and, for an extra receiver, **DELETE**. For an extra receiver that tunes, the form changes the centre frequency and bandwidth and restarts only that receiver. On every receiver it sets the start frequency and mode, the gain (VGA, attenuation and PGA for an RX888; RF gain or auto for an RTL-SDR), the first-time volume, the IQ settings, the activity markers and the name on its button. Old files go to `admin-backups/` first. **ADD NEW RECEIVER** asks the questions of `add-receiver.sh` and gives the one command to run in a terminal.

### Settings

- **PORTS** lists every port the station uses, with a green ● for the ones in use, and which ones need forwarding on the router.
- **▶ START** and **■ STOP** run the saved start and stop scripts (both drop every listener).
- **HTTPS** checks the https setup, or guides you through turning it on.
- **THERMAL GUARD** sets the guard's mode (chapter 13).
- **Alerts** send an e-mail and/or a Telegram message when a receiver goes off the air, comes back or is restarted, when the thermal guard changes stage, or when `crash.log` gets a new entry. For Telegram, create a bot with @BotFather, press Start in it, get your chat ID from @userinfobot, paste both and press **✉ SEND TEST**.
- **Backup & restore** downloads one zip with the station's own settings (the `.toml` files, `station.conf`, site information, band plan, markers, spot reporting, bans and the extra receivers' files), and restores it later, saving every replaced file in `admin-backups/` first. The admin password and alert secrets are never in it.

### Markers, waterfall message, graphs and visitors

- **Markers** — **YOUR MARKERS** is a table of frequency (kHz), name, mode and colour; a decoder mode such as `FT8` makes the marker start that decoder. **SAVE** checks every row first. **STATUS** shows the HFCC and EiBi editions and how many markers are on the waterfall; **UPDATE NOW** fetches them at once (otherwise every 30 minutes, EiBi once a day). **BLACKLIST** holds HFCC station names you do not want, and **PREVIEW** shows what it would remove before you save. An extra receiver has its own markers, chosen from a list beside the search box.
- **Waterfall Message** — choose the receiver (or **All receivers**), type up to 200 characters, pick a colour and a **DISPLAY**: a banner above the waterfall, a ticker moving across it, text written into the waterfall picture (again every minute), or a banner with one of the other two. **BROADCAST** shows it within 5 seconds; **CLEAR** removes it. It stays after a restart until you clear it; /mobile shows it too, and screen readers announce it.
- **Graphs** — CPU frequency, CPU load, CPU temperature (with guides at 70 and 80 °C) and listeners on one time axis, for 15 minutes to 24 hours; hover to read all four at one moment.
- **Visitors** — for today, 7, 14 or 31 days: visitors, sessions, listening hours, most listening at the same time, per day, busiest UTC hours, countries, decoders, and the addresses with the most sessions at once, each with **BAN ▾**.

### System Health and UPDATES

On the Dashboard, **System Health** shows every receiver on the air or off with its uptime, whether RADE V1 and V2 are ready, free disk space and log sizes, the recent alerts and the last `crash.log` entry. Once a day the panel asks GitHub whether a newer PhantomSDR-Plus or RADE V2 decoder exists. **⬆ SOFTWARE UPDATE…** opens the Software Update window:

| Button | What it does |
|---|---|
| **Update Now…** | shows what would change, then **Install Update** updates the station (`./update.sh --apply --yes`) with a progress bar; listeners are disconnected for a few minutes |
| **Update…** (RADE V2 decoder) | fetches and builds FreeDV's latest RADE V2 decoder; the receivers keep running |
| **Go Back…** (return to a previous version) | lists the kept restore points with version and date; the station returns to how it was before the chosen update |
| **Go Back…** (previous RADE V2 decoder) | puts back the RADE V2 decoder the last RADE update replaced |

The job's log stays on the page, which reconnects by itself while the panel restarts.

Full chapter: [Admin Panel](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/ADMIN_PANEL_SETUP.md)

## 6. Spot reporting

The station can decode FT8, FT4, JS8 and WSPR by itself, around the clock, whether or not anyone is listening, and report what it hears under your callsign: FT8, FT4 and JS8 to **PSK Reporter**, WSPR to **WSPRnet**. It is the autorun daemon, controlled from the admin panel's **Spot Reporting** page.

1. **Identity** — your callsign and grid square (4 or 6 characters), filled in from the station information.
2. **Bands and modes** — tick the band and mode combinations to decode. WSPR also covers 2200 m, 630 m and an extra 80 m channel.
3. **Destinations** — enable PSK Reporter and/or WSPRnet. **Reporting is off by default**: the daemon can decode and log first, so you can check before anything is made public.
4. **Max slots** — how many band/mode slots may run at the same time; each slot uses CPU and one listener place on the receiver.
5. **Start** / **Stop**, and **Start automatically after a reboot or crash**.

The **SCHEDULE** card gives every ticked band and mode 24 boxes, one per UTC hour, so for example 10, 12 and 15 m decode by day and 160 and 80 m by night, sharing the same CPU. **Day** and **Night** fill in the hours from local solar time at your grid square. A saved change reaches a running daemon within 5 seconds, without a restart; only a new callsign or grid needs Stop and Start.

"0 sent" for the first minutes is normal: PSK Reporter uploads every 5 minutes and WSPRnet every 2 minutes. A **REPORTING** badge shows on the waterfall while reporting is on. Only enable bands your receiver really hears, and check that the grid square is right.

Full chapter: [Admin Panel — Spot Reporting](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/ADMIN_PANEL_SETUP.md#spot-reporting-autorun-ft8ft4js8wspr)

## 7. More receivers, two computers, https

### A second receiver on the same computer

```bash
./add-receiver.sh
```

It asks which receiver and what it should cover, installs its driver, picks a free internal port (9002 and up), writes its own folder `instances/<name>/` with its configuration, adds it to `receivers.toml` and starts it. The admin panel's **Receivers** page offers the same as **ADD NEW RECEIVER**. Each receiver is a complete server of its own, with its own waterfall, chat, markers and listeners; `proxy.py` reads `receivers.toml` and sends every visitor to the receiver they chose.

Listeners then see a *Receivers:* line in the page header with one button per receiver. Switching happens in the same page without a reload, a frequency only another receiver covers opens that receiver by itself, and **Show All** puts the other receivers' waterfalls under their own.

The list of receivers is `receivers.toml`:

```toml
[[receiver]]
id       = "hf"
name     = "HF 0-30 MHz (RX-888 MkII)"
port     = 9001
default  = true
launcher = "start-rx888mk2.sh"

[[receiver]]
id       = "vhf"
name     = "2 m (RTL-SDR Blog V4)"
port     = 9002
launcher = "start-rtl.sh"
instance = "vhf"
```

| Key | Meaning |
|---|---|
| `id` | short name used in the address, `?rx=vhf` |
| `name` | the text on the receiver's button |
| `port` | the receiver's own port |
| `host` | where it runs, if not on this computer (see below) |
| `default` | the receiver for a visitor who names none; at most one |
| `launcher` | its start script, for `start-all.sh` |
| `instance` | its folder under `instances/`; left out for the main receiver |

An extra receiver is started on its own with `INSTANCE=vhf ./start-rtl.sh` and stopped with `./stop-websdr.sh vhf`. The proxy re-reads `receivers.toml` when it changes, and open pages re-read the list every 15 seconds.

Full chapter: [Several Receivers](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/MULTI_RECEIVER.md)

### Two computers behind one address

A receiver on a second computer of the same network can share the public address, over http or https. In short:

1. On the second computer, in its receiver's `config-….toml` under `[server]`, set `port=9001`, `host="0.0.0.0"` and `trusted_proxy="<the public computer's local address>"`, and restart that receiver.
2. On the public computer, add a block with `host = "<the second computer's address>"` and its port to `receivers.toml`, then `sudo systemctl restart phantomsdr-proxy`.

```toml
[[receiver]]
id = "second"
name = "VHF"
host = "192.168.1.20"
port = 9001
```

Leave `launcher` out of that block, since this computer does not start that receiver.
3. On the router, forward only the public computer's port.

With `trusted_proxy` the second receiver sees each visitor's own address and location, so its per-address limits and the Time Limiter work, and the public computer's admin panel lists, kicks, bans and time-limits the listeners of both computers. Install the same PhantomSDR-Plus version on both computers; a second computer that refuses the panel is named on the Users page with what to do.

Full chapter: [Two Computers, One Address](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/TWO_COMPUTERS.md)

### https://

With https:// the browser shows the padlock, and the page gets its better audio path (the browser's AudioWorklet needs a secure page). You need a DNS name and ports 443 and 80 forwarded to the station, besides 9000. Choose https in the station questions, or on a running station:

```bash
bash setup-https.sh
bash setup-https.sh --status
```

It installs Caddy, which gets a free Let's Encrypt certificate and renews it by itself, and hands the visitors to `proxy.py` on port 9014. The http address keeps working for websdr.org, Kiwi clients and http-only partners. A station that already has its own reverse proxy (nginx, Nginx Proxy Manager, Apache, Traefik) gets a guide with `bash configure-station.sh --proxy-guide` instead: forward the whole site to `http://<this computer>:9014/`.

Full chapter: [Secure Access (HTTPS)](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/HTTPS.md)

## 8. Keeping the station up to date

### From the admin panel

The Dashboard's **UPDATES** card says when GitHub has a newer version, updates in its own window with a progress bar (**⬆ SOFTWARE UPDATE…**), shows the log and can step back to the previous version (chapter 5).

### From the command line

```bash
cd ~/PhantomSDR-Plus
bash update.sh
```

It downloads the published version, compares it with yours and prints a report, then asks **Update these files now?** — ENTER means no, and nothing is written. Answer `y` and it:

1. stops the receivers, the admin panel, the proxy and the relay of this installation,
2. saves every file it is about to replace in a dated archive in `update-backups/`,
3. writes the new files,
4. starts the admin panel, the proxy and the relay again, so the panel's update window can follow the rest,
5. rebuilds only what changed — the server, the web page, or both,
6. starts again exactly what it stopped, each receiver as itself.

Three kinds of files are treated differently:

| Files | What happens |
|---|---|
| `station.conf`, the receivers' `config-….toml`, `markers.json`, `admin_config.json`, `autorun.json`, `frontend/site_information.json`, `frequencylist/`, the chat history, the logs | **never touched** |
| the start scripts, `stop-websdr.sh`, the installers, `recompile.sh`, `proxy.py`, `admin_server.py`, `frontend/src/bands-config.js` and other files a sysop may edit | updated if you never edited them; **asked** if you did |
| everything else | updated |

For a file you edited, you choose **[K]eep mine**, **[u]pstream** (the new one; yours goes to the backup) or **[b]oth** (the new one is written beside yours as `.new`). A file that matches any earlier published version is simply older and is updated without a question. Nothing is ever deleted.

### Undoing an update, and other options

```bash
./update.sh --restore LAST        # back to the version before the last update
./update.sh --check               # report only — for cron (exit 10 = update waiting)
./update.sh --apply --yes         # never asks; every file you edited is kept
./update.sh --from FILE|DIR       # from a downloaded .zip/.tar.gz or folder, no network
./update.sh --ref v6.6.0          # a tag, branch or commit instead of the current version
```

An old installation without `update.sh` fetches it once:

```bash
curl -fLO https://raw.githubusercontent.com/sv1btl/PhantomSDR-Plus/main/update.sh
```

If the rebuild of a very old installation stops with a compiler or meson error, it needs newer system libraries: run `./install.sh` again; your configuration survives it. The RADE decoders are updated with `./install_rade.sh` (or `./update_rade.sh` for V2 alone).

Full chapter: [Installation Guide — Updating](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/INSTALLATION.md#updating-phantomsdr-plus)

## 9. Listening — the receiver page

### First steps

Open the station's address in a browser, press the start button and **click on a signal** in the waterfall: the receiver tunes there and the audio starts. Type a frequency, or use the band buttons. The waterfall shows frequency across and time going down; dark blue is the noise floor, green and yellow weak to moderate signals, orange, red and white strong ones.

### The page

Under the header (station name and links, frequency searches, **Open Additional Info**) is the spectrum and waterfall with the band plan along the bottom. Below it, three panels: **Audio & Buffer** (volume, squelch, AGC, noise filters, modes, bands) on the left; the frequency display, S-meter, fine tuning, IF filters, tuning steps and **Decoders** in the middle; **Waterfall Controls** (Min/Max, zoom, colour map, Auto Adj., 3D, bookmarks) on the right. In a window 640 to 1379 pixels wide the whole desktop page is scaled down to fit; narrower windows stack the panels.

### Tuning

| How | What it does |
|---|---|
| **Click** on the waterfall | tunes there; **drag** moves the view |
| **Mouse wheel** over the waterfall | zooms; with **Ctrl** or **Shift** it tunes instead |
| **Type a frequency** | click the black frequency box: a number pad opens; type and press **kHz** or **MHz** (on the keyboard Enter means kHz, `M` MHz) |
| **Digits** of the frequency display | hover a digit, then scroll or left-click to raise it, right-click to lower it, by its own place value |
| **Arrow keys** | Up/Down ±10 Hz, Left/Right ±100 Hz; with **Shift** ±1 kHz / ±10 kHz, with **Ctrl** ±100 kHz / ±500 kHz |
| **Band buttons** | frame the whole band with its own brightness and contrast, and return to the last frequency you used there; a second click goes to the band's default |

A typed frequency brings its band the way its band button would, and the mode follows the band plan. A frequency that only another receiver of the station covers opens that receiver, already tuned. **Escape** closes any open pop-up window.

### The scanner

On the **Fine Tuning** row, **◀ ▶** scan down or up and stop on the first channel that rises a chosen number of dB above the band's noise floor; **■** stops; **⊘** locks a channel out (a birdie or a permanent carrier). Its settings: **Range** (the band, or exactly what the waterfall shows), **Scan** (every channel, or skip empty ones by reading the spectrum), **Stop at** (dB above the floor; watch the live figure on the button to choose it), **Resume after** and **Max stay**. The step follows the mode — 1 kHz in SSB, 0.1 kHz in CW, 5 kHz in AM, 9 or 10 kHz on medium wave.

### Modes

| Mode | For |
|---|---|
| **AM** | AM broadcasting, aviation; a second press on AM gives **SAM**, synchronous AM locked to the carrier |
| **QUAM** | C-QUAM AM stereo; the label turns green when the stereo pilot is found |
| **USB**, **LSB** | amateur voice (USB above 10 MHz, LSB below) and the digital modes (USB) |
| **CW**, **CW-L** | Morse code, on the upper or lower side |
| **FM** | narrow FM: VHF repeaters and voice, 12.5 kHz channels above 30 MHz |
| **WBFM** | wideband FM broadcasting |
| **IQ** | the raw signal (12 kHz, or 24/48 kHz where the station allows), for recording or other software, with optional demodulators |
| **AUTO**, **PACE**, **NORA**, **MOND**, **RADE2**, **RADE1** | digital voice: PACE V1, NORA V2, Mondrian and FreeDV RADE (chapter 11) |

Change the bandwidth by dragging the edges of the passband on the waterfall, or in the **IF Filters** window. Picking a digital mode sets both the sideband and the passband.

### Audio controls

- **AGC** — **Auto** (the default), **Fast** (no hang, recovers in about 0.3 s), **Medium** (holds 0.25 s, recovers in about 1.2 s) or **Slow** (holds 1 s, recovers in about 3 s). All give the same loudness; they differ in how quickly the gain comes back after a signal weakens. In AM the AGC follows the carrier, in FM the gain is fixed. While a decoder is open the AGC is held on Slow.
- **NR** — noise reduction for steady hiss, about 10–12 dB less noise between words; CW tones are protected.
- **NB** — noise blanker for clicks, crashes, ignition and power-line noise; the 50/60 Hz hum notches follow it.
- **NS** — slow, steady suppression of band hiss in USB, LSB and AM.
- **AN** — auto notch: removes whistles and carriers, several at once, even drifting ones.
- **SQL** — squelch. In FM it switches on by itself, 2 dB above the channel's noise.
- **CTCSS** — tone squelch for FM, with *Any tone* and the 49 standard tones; its *Heard:* line shows the tone on the channel.
- **AI** — RNNoise speech denoising in your own browser for USB, LSB, AM and SAM voice, with a strength slider: about 10 dB less hiss at 50 %, up to about 20 dB at 100 %.

The filters can be combined freely and never reach the decoders. NR and NS add about 40 ms of delay each, AI about 50 ms.

- **Buffer** — if the audio breaks up, move the buffer one step higher (1 to 6); on a good wired connection keep it low for less delay.
- **Volume** — the slider is remembered; **Mute** silences the page.

### The S-meter

The analog or digital meter shows S-units and dBm, with the SNR and the noise floor (NF). A click on the analog meter changes its face (dark metal, light grey or vintage amber). The **Peak** window shows the strongest level of the last moment; on the analog meter a light-blue second needle holds each peak for a second, on the digital meter the peak's segment stays lit, white up to S9 and red above. Peak hold is on by default; a click on **Peak** switches it off. Above 30 MHz the meter follows the VHF scale of IARU Region 1 (S9 = −93 dBm instead of −73 dBm).

### The waterfall

- **Zoom** — a slider from ×1 (the whole receiver) to ×20 (a few kHz); **In**, **Out**, **Max**, **Min**. **To Band** shows the whole band you are in, with 5 kHz to spare.
- **Min** and **Max** — brightness and contrast; **Auto Adj.** sets them for you from the noise floor across the view, so weak signals stand out.
- **3D** — the spectrum as a relief of the last seconds; click to tune, drag and zoom as usual; **⚙** sets its angle and depth.
- **Activity markers** — a slide switch in the spectrum's corner marks SSB (green), CW (yellow) and digital (magenta) signals in the amateur bands; click one to tune it.
- **Markers** — the station's labels (yellow, or the sysop's colours) and the HFCC broadcast schedule; a click tunes, and on a digital mode starts its decoder.
- **Cursor line** — a dashed yellow line follows the mouse on the spectrum and waterfall, with the frequency in MHz.

### The audio analyser and reports

**Show** opens an analyser of the audio you hear, with a dB grid, peak hold, the dial marked in cyan, and markers for the recommended bandwidths (SSB 300–2700 Hz, ESSB 50–4000 Hz, CW, AM). Under it, in USB and LSB, an **SSB audio report** judges a talking station over 20 seconds: tonal balance against a reference you choose, compression, mains hum, residual carrier, opposite sideband and occupied width, each with a green, amber or red dot. In AM, C-QUAM and FM a report judges modulation depth, sideband balance, deviation, offset and occupied width on the RF spectrum.

### More on the page

- **Your name or callsign** — up to 10 characters, beside **Open Additional Info**; shown to the other listeners, on your chat lines and on your waterfall label. Leave it empty to stay anonymous. No listener's IP address is ever shown to the others.
- **Users** — who is listening, from where, on which frequency, mode and decoder; **Tune** puts you on what they hear. Digital voice (PACE, NORA, Mondrian, RADE) is followed too.
- **Chat** — with the other listeners; **↪ Reply** answers a message, and a frequency in a message is a link that tunes there.
- **Bookmarks** — save frequencies with a name and a label shown on the waterfall; export and import them as a file to share.
- **EiBi** — searches the worldwide EiBi broadcast schedule by station, language, target, band, frequency and time; a click on a row tunes it, and digital modes start their decoder.
- **Propagation** — band conditions from 160 m to 6 m for this receiver's location, from live ionosonde and solar data, on a globe.
- **Recording** — **Audio**, or **Video** with the spectrum and waterfall; **Plotter** draws the signal strength as a running graph and saves it as a picture.
- **Light theme** — the sun/moon button switches between a light and a dark page.
- **Disconnect** — the ⏻ button after the sun/moon button (in the header on `/mobile`) leaves the receiver at once and frees your place, or sets a sleep timer of 15, 30, 60 or 90 minutes; **Connect again** brings you back.
- **Receivers** — on a station with several receivers, one button each, and **Show All** for their live strips.

### On a phone

- **`/mobile`** — a simplified page without a waterfall, using about half the data: frequency entry, steps, modes, S-meter, bands, bookmarks, users and chat.
- **The extended view** — the full page in a phone layout, with the waterfall; the tuned frequency stays in the middle, and a finger drag on the waterfall turns the frequency like a knob.

The frequency and mode travel with you between the two views and in the address bar, so a reload or a shared link returns to the same signal.

### Keyboard and screen readers

The page works with NVDA, JAWS, Narrator, VoiceOver, TalkBack, Orca and ChromeVox; every control has a spoken name and pop-up windows take and return the focus. Shortcuts that work anywhere: **Alt + Shift + F** says the frequency, mode and bandwidth; **Alt + Shift + S** the signal strength, SNR and peak; **Alt + Shift + R** reads the decoders' text aloud; **Alt + Shift + C** reads new chat messages; **Alt + Ctrl** opens the number pad; **Alt + Shift + D** opens Disconnect and the sleep timer; **Alt + Shift + H** says the shortcuts. The keys **l**, **u**, **a**, **q** and **f** change the mode.

Full chapter: [User Guide](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/USER_GUIDE.md)

## 10. Decoders

### Starting a decoder

Every decoder runs in the listener's browser (DRM and RADE on the server), so each listener can decode a different signal. Start one with its button in the **Decoders** row, or switch **Decoder** to **ON** and choose from the list. Its panel opens below the controls; its button again, or **— Select decoder —**, stops it. Only one decoder runs at a time; the QRSS grabber can run beside it.

| Button | Decodes |
|---|---|
| **FT8**, **FT4**, **FT2** | the weak-signal digital modes, 15 / 7.5 / 3.75 second cycles |
| **JS8** | JS8Call keyboard messages |
| **WSPR** | weak-signal propagation beacons, 2-minute slots |
| **CW** | Morse code, with a **CW Browser** for every signal at once |
| **FLDIGI** | ALE 2G HAM, RTTY, PSK31/63/125, QPSK, Olivia, Contestia, FST4W, MFSK16/32/64, MSK144, DominoEX, THOR, THROB, Hellschreiber, MT63, Packet and APRS |
| **SSTV** | slow-scan television pictures |
| **FAX** | HF weather fax charts |
| **NAVTEX** | maritime safety messages |
| **SERVICES** | HFDL aircraft messages, maritime and weather RTTY, DSC, time signals, Selcall, ALE, military modems |
| **DRM** | digital broadcasting (chapter 11) |

A running decoder holds the mode and passband it needs while you retune. Clicking a frequency marker whose mode is a digital mode starts its decoder too. **Decoder ID**, above the buttons, listens for about half a minute and names the mode of an unknown signal with a confidence figure and the measurements behind it; **Use** starts the right decoder. It recognises FT8, FT4, JS8, WSPR, CW, NAVTEX/SITOR-B, RTTY, Weather RTTY, PSK31, Olivia, HF FAX, SSTV and DSC.

### FT8, FT4, FT2 and JS8

| Band | FT8 | FT4 | JS8 |
|---|---|---|---|
| 160 m | 1.840 | — | 1.842 |
| 80 m | 3.573 | 3.575 | 3.578 |
| 40 m | 7.074 | 7.047 | 7.078 |
| 30 m | 10.136 | 10.140 | 10.130 |
| 20 m | 14.074 | 14.080 | 14.078 |
| 17 m | 18.100 | — | 18.104 |
| 15 m | 21.074 | 21.140 | 21.078 |
| 12 m | 24.915 | — | 24.922 |
| 10 m | 28.074 | 28.180 | 28.078 |

Frequencies in MHz, USB dial. FT2 sits a few kHz above FT4 (for example 7.052–7.062 and 14.084 MHz). Each cycle brings a new batch of messages; a long message opens in full with a click on its row, and **Farthest** shows the greatest distance decoded. These modes are tightly timed: keep your computer's clock synchronised, or decoding fails.

### WSPR

Dial frequencies (USB): 1.8366, 3.5686, 7.0386, 10.1387, 14.0956, 18.1046 and 21.0946 MHz. Selecting WSPR sets USB and a 1350–1650 Hz passband. A bar shows the 2-minute slot: cyan while collecting, amber while decoding, empty while waiting for the next even minute.

### CW and QRSS

CW lives at the bottom of each amateur band (7.000–7.040, 14.000–14.070, 21.000–21.080 MHz). Starting the decoder switches to CW; the **Browser — all signals** knob decodes every CW signal between 200 and 3000 Hz at once, one line each. The **QRSS** grabber shows very slow CW beacons as a picture over minutes; its **Band** list tunes to the known windows, the busiest being 10.140 MHz on 30 m.

| Band | Window centre (kHz) |
|---|---|
| 2200 m | 137.70 |
| 630 m | 476.10 |
| 160 m | 1837.90 |
| 80 m | 3569.90 (Knights: 3500.85) |
| 60 m | 5288.55 |
| 40 m | 7039.90 (Knights: 7000.85) |
| 30 m | 10140.00 — the busiest |
| 20 m | 14096.90 |
| 17 m | 18105.90 |
| 15 m | 21095.90 |
| 12 m | 24925.90 |
| 10 m | 28125.70 |
| 6 m | 50294.30 |

### FLDIGI

One window for many keyboard modes: choose the **Variant** (Amateur RTTY, PSK31·63·125, Olivia/Contestia, FST4W, MFSK, MSK144, DominoEX, THOR, THROB, Hellschreiber, MT63, ALE 2G HAM, Packet, APRS), then the **Mode** or speed where the variant has several. Where it has calling frequencies, pick one in **Known frequency** and press **Tune**; otherwise find the signal on the waterfall and use **⟳ Auto-tune Center**. Amateur RTTY, PSK and Olivia have **Browsers** that decode every signal in the passband at once. Packet at 300 Bd is USB below 30 MHz; 1200 Bd is FM above it, and APRS shows the stations on a live map.

| Variant | Centre | Speed | Notes |
|---|---|---|---|
| Amateur RTTY | 1000 Hz | 45.45 Bd, 170 Hz shift | ITA2; **RTTY Browser** |
| PSK31·63·125 (BPSK/QPSK) | 1000 Hz | 31.25 / 62.5 / 125 Bd | Varicode; **PSK Browser** |
| Olivia / Contestia | 1000 Hz | by mode (tones / bandwidth) | strong FEC; **Olivia Browser** |
| FST4W | 1500 Hz | T/R 120–1800 s | weak-signal beacons |
| MFSK16·32·64 | 1500 Hz | by mode | **MFSK Browser** |
| MSK144 | 1500 Hz | T/R 15 / 30 s | meteor scatter |
| DominoEX, THOR | 1500 Hz | by mode | incremental FSK |
| THROB | 1500 Hz | 1, 2 or 4 Bd | tone pairs |
| Hellschreiber | 1500 Hz | by mode | drawn as a picture |
| MT63 | 750, 1000 or 1500 Hz | MT63-500, -1000 or -2000, short or long interleave | robust; MT63-1000 long is the most used |
| ALE 2G HAM | 1625 Hz | 125 Bd | HFLINK channels |
| Packet / APRS | 1200/2200 Hz tones, or 1700 Hz at 300 Bd | 1200 or 300 Bd | AX.25; APRS with a map |

If RTTY text comes out garbled, try **Invert mark / space** first: amateur RTTY and Maritime FSK leave it unchecked, Weather RTTY and Naval RTTY need it checked (their presets do it).

### SSTV, HF FAX and NAVTEX

- **SSTV** — pictures on 14.230 MHz (the main calling frequency), 14.233, 21.340, 28.680, and 7.171 and 3.845 MHz on LSB. The sideband is chosen for you (LSB below 10 MHz, USB above); leave **Mode** on **Auto** for Martin, Scottie and Robot.

| Mode | Picture | Duration |
|---|---|---|
| Martin M1 / M2 | 320×256 colour | 114 s / 58 s |
| Scottie S1 / S2 | 320×256 colour | 110 s / 71 s |
| Scottie DX | 320×256 colour | 269 s |
| Robot 36 / 72 | 320×240 colour | 36 s / 72 s |

- **HF FAX** — pick a station (more than 20 worldwide, such as DDH3/DDK3 Germany, SVJ4 Greece, JMH Japan) and a frequency, press **▶ Tune**; a **Next Transmissions** table counts down to the next broadcasts, amber within 3 minutes and red within 30 seconds.
- **NAVTEX** — 518 kHz (international, English), 490 kHz (national) and five HF channels (4209.5, 6314, 8416.5, 12579, 16806.5 kHz); press **⇒ Tune & Set IF**.

### SERVICES

One window for the utility services, with a **Service** list:

- **HFDL** — messages between aircraft and ground stations: positions, ACARS text, logons. Pick a ground station and frequency, press **⇒ Tune & Set IF** and wait for the 32-second squitters. Each line links the aircraft to FlightAware, and **Map** shows the aircraft that reported a position. Heard well from Europe by day: 17967 and 21955 kHz.
- **Maritime FSK / SITOR**, **Weather RTTY** (the German Weather Service, DWD, on 4583, 7646 and 10100.8 kHz) and **Naval RTTY**.
- **DSC** (ship calls), **Time Signals** (DCF77, MSF, RWM, WWV, WWVH), **HF Selcall**, **ALE 2G**, **AQC-ALE**, the **FSK modes** SITOR-A, ARQ-E and ARQ-E3, **STANAG 4285**, **MIL-STD-188-110A** and **3G ALE**.

| Service | What you get |
|---|---|
| Maritime FSK / SITOR | coast station traffic and safety messages: 2174.5 kHz, NAVTEX 518/490 kHz and the HF SITOR channels (4210 to 26100.5 kHz) |
| Weather RTTY | DWD forecasts in English (4583, 7646, 10100.8 kHz) and German (11039, 14467.3, 147.3 kHz), with the next broadcasts |
| Naval RTTY (PBB CARB) | the Royal Netherlands Navy's channel availability broadcast, 18 frequencies from 2474 to 20098 kHz |
| DSC | digital selective calls of ships: distress, urgency, safety and routine calls with positions |
| Time Signals | date and time from DCF77 (77.5 kHz) and MSF (60 kHz), WWV/WWVH (2.5–25 MHz) with DUT1, RWM (4996, 9996, 14996 kHz) timing only; one to two minutes on a good signal |
| HF Selcall | Codan, Barrett and other land-mobile and maritime selective calls (CCIR 493-4) |
| ALE 2G, AQC-ALE, 3G ALE | automatic link establishment of HF networks |
| SITOR-A, ARQ-E, ARQ-E3 | utility FSK modes |
| STANAG 4285, MIL-STD-188-110A | military serial-tone modems; STANAG 4285 finds its own rate and interleaver |

Each service sets its own mode and filter, and has its own list of known frequencies with **⇒ Tune & Set IF**.

### Tips

- Tune to the frequency the decoder's panel suggests, in the mode shown; most digital modes use USB.
- NR, NB, NS, AN and AI never reach the decoders, and decoders keep running while the page is muted, so you can silence the speaker and leave a decoder or a QRSS grab collecting.
- **Alt + Shift + R** reads decoded text aloud.

Full chapter: [Decoders](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/DECODERS.md)

## 11. RADE and DRM

### FreeDV RADE

**RADE** is FreeDV's digital voice: clear speech from weak HF signals in about 1.5 kHz. Both versions are decoded on the station's server by a small helper that `install_rade.sh` installs (the installer offers it):

- **RADE2** — RADE V2, the stable mode of FreeDV 3.0 and later, always USB. It keeps playing down to about −6 dB SNR.
- **RADE1** — RADE V1: the first press on USB, the default on every band as in FreeDV; the second on LSB, for a station that still transmits there; the third switches it off.

Press the button and tune the station on its USB frequency (on 40 m, 7.174 MHz). The panel shows when the decoder is in sync and the signal-to-noise ratio. With V2, a **Tune up / Tune down 62 Hz** hint appears when the frequency is one carrier off. Any other mode button switches RADE off. The **FreeDV Reporter** list shows the stations on the air now; a click on one tunes there and picks the right RADE version by itself. V1 and V2 speech come out at the same level. The panel also shows the callsigns read from the overs (*Heard CALL · SNR · time UTC*).

The sysop keeps the decoders current with `./install_rade.sh`, `./update_rade.sh` (V2 only) or the Dashboard's **SOFTWARE UPDATE** button; System Health shows whether V1 and V2 are ready. With **FreeDV Reporter, receive only** ticked under System Health, the station is listed on qso.freedv.org as a receive-only station: one row for each frequency where listeners decode RADE, at most 4, with the callsigns heard.

Full chapter: [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RADE_README.md)

### NORA V2

**NORA V2** is a neural digital voice mode by Pieter Ibelings, N4IP: speech from weak HF signals in less than 1 kHz on USB. It is decoded in your own browser, not on the server, so the station needs nothing installed for it.

Press **NORA** next to the Mode heading (or pick **Nora v2** in the Decoder list, after DRM) and tune the station's frequency (on 40 m, 7.177 MHz); the decoder finds it up to about 150 Hz off. The first time, the browser loads the decoder (about 7 MB, kept for later visits). The panel shows when the decoder is in sync, the SNR and the callsigns heard. **NORA Map** lists the NORA stations on the air now, from hamdv.rfcake.com; **RADE too**, ticked by default, adds the RADE stations, and a click on a frequency tunes there and starts the right decoder.

With **NORA map (hamdv.rfcake.com), receive only** ticked under System Health, the station is listed on that map as a receive-only station while listeners decode NORA V2, as on FreeDV Reporter. It is off by default and separate from FreeDV Reporter.

Full chapter: [RADE README — NORA V2](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RADE_README.md#nora-v2)

### Mondrian

**Mondrian**, by the same author, is the wider mode: 2.3 kHz on USB (350–2650 Hz), with better sound when there is room and a good signal. Press **MOND** next to **NORA** (or pick **Mondrian** in the Decoder list) and tune the station's frequency; the decoder finds it up to about 200 Hz off. It is decoded in your browser with the Mondrian Lite weights (3.2 MB, loaded once), and shares NORA's window, the **NORA Map** list and the map listing.

Full chapter: [RADE README — Mondrian](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RADE_README.md#mondrian)

### PACE V1

**PACE V1**, by the same author, is the mode for weak signals: one carrier only 600 Hz wide on USB (1200–1800 Hz), with which most words still come through at −8 dB on the author's tests. Press **PACE**, the second button next to the Mode heading, after AUTO (or pick **PACE v1** in the Decoder list), and tune the station's frequency carefully: the decoder finds it up to about 50 Hz off. It is decoded in your browser with the author's weights (6.9 MB, loaded once), and shares NORA's window, the **NORA Map** list and the map listing (mode PACEV1).

Full chapter: [RADE README — PACE V1](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RADE_README.md#pace-v1)

### AUTO

**AUTO**, the first button next to the Mode heading (also on `/mobile`), runs the right digital voice decoder by itself. It looks up the stations that the NORA map and FreeDV Reporter report within 300 Hz of the dial (rows updated in the last 15 minutes; `/mobile` uses the NORA map only), prefers the station transmitting now or most recently, starts its decoder and tunes to the station. A hand retune within 300 Hz is brought back to the station; with nothing reported the receiver is set to USB and the button turns amber. A station slightly off frequency is received where it is, for that over only: the shown frequency does not move. Press **AUTO** again to switch it off; the decoder keeps running.

Full chapter: [RADE README — AUTO](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RADE_README.md#auto)

### DRM

**DRM** (Digital Radio Mondiale) is digital broadcasting on shortwave and medium wave. It is decoded on the station's server, so it plays in every browser, xHE-AAC included.

1. Press **DRM**. The mode reads DRM and the passband covers the whole 10 kHz channel.
2. Pick a broadcast in the selector and click **⇒ Tune**, or tune to the centre of a DRM channel yourself.
3. Watch the lamps: once **Audio** is green, sound comes out.

The selector lists the DRM Reception Project schedule, refreshed every hour, with the broadcasts beamed towards this station first. The panel shows the sync lamps (Signal, Time, Frame, FAC, SDC, Audio), **WMER** (from about 10 dB the audio decodes), MER, SNR, the robustness mode, bandwidth, QAM, protection and codec, and the station's name, language and text message. While DRM is on, the receiver's own audio is muted. The sysop builds the decoder with `./setup-drm.sh` and sets on the Dashboard how many DRM listeners may decode at once (1–20).

Full chapter: [Decoders — DRM](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/DECODERS.md#13-drm)

## 12. Receive diversity, KiwiSDR software, rig control

### Receive diversity

Combine your receiver with a second receiver somewhere else and listen to whichever of the two has the better signal at the moment. When one site drops into a fade, the other usually has not. It is selection, with a short crossfade at each switch, and the voice loudness is matched so a switch does not jump.

1. Open the **Receive Diversity** panel below the decoder windows.
2. Choose the second receiver's type: **PhantomSDR+** (`host:9000`), **KiwiSDR** (`host:8073`), **UberSDR** (its normal web port) or **WebSDR** (`host:8901`).
3. Type its address, or pick one you saved, and press **Start**.
4. Tune your own receiver as usual; the second one follows frequency, mode and passband.

Everything runs in the listener's browser; only a WebSDR as partner needs the station's WebSDR relay. You listen one to three seconds behind real time, and the decoders keep using the local receiver. What you gain is continuity on a fluttery path, and often less local noise, not a stronger signal.

Full chapter: [Receive Diversity](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RECEIVE_DIVERSITY.md)

### KiwiSDR software

With `[kiwi_emulation] enabled = true` in the receiver's configuration, software written for KiwiSDR — AetherSDR, kiwiclient, kiwirecorder and others — connects directly to the station, on the same port, with real retuning, waterfall, S-meter and IQ. It is off until you switch it on.

Full chapter: [KiwiSDR Client Emulation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/Aether_config.md)

### Rig control

Keep your own transceiver and a receiver on the same frequency, mode and filter width: turn the rig's dial and the waterfall follows; click a signal and the rig tunes there; the receiver can mute while you transmit. It moves only your own listening session. Three ways:

- **Desktop PhantomSDR+**, the desktop application for Linux and Windows, with its **Rig** menu: built-in support for Icom, Yaesu, Kenwood, Elecraft, FlexRadio and QRP Labs rigs, more than 300 rigs through Hamlib, rigctld or flrig, and Icom LAN/WiFi. Version 7.0 also controls 24 older Icom, Kenwood and Yaesu rigs through a CI-V or CAT cable, and shows the rig's own waterfall and S-meter where the rig sends them.
- The **TCI-CAT** button on the receiver page: **TCI** for ExpertSDR, AetherSDR, Thetis or any Hamlib rig through the included bridge, or **Direct USB** straight to the rig over its USB cable (Chrome, Edge, Opera or Firefox 151+, on an https:// page), with **CAT Sync**, **Split** and **Mute on TX**.
- The **CATsync Tool**, a separate Windows program that syncs frequency and mode.

Full chapter: [Rig Control](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RIG_CONTROL.md)

## 13. Protecting the station

### Connection limits

A public receiver can be flooded by one address opening many sessions. Three layers defend it:

1. **The receiver** — limits per address under `[limits]` in its configuration:

```toml
[limits]
per_ip=3            # listeners at once from one address
per_ip_sockets=0    # sockets at once; 0 means per_ip * 4 + 4
per_ip_rate=40      # new connections per minute from one address
per_ip_ban_s=600    # seconds an address that breaks the rate is refused
```

Everything is off until you set it; three listeners per address is a good start. The station's own computer is never limited, and behind `proxy.py` the limits count the real visitor address.

2. **The kernel** — `setup-firewall.sh` adds an optional nftables layer that sheds a flood before the server reads a byte, and cannot lock you out of your own machine.
3. **The browser** — a refused listener is told why, and the page does not retry by itself.

The admin panel's bans, of single addresses and of whole networks, come on top.

Full chapter: [Connection Limits](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/CONNECTION_LIMITS.md)

### Thermal guard

A WebSDR keeps the CPU busy all day. The thermal guard reads the CPU temperature every 2 seconds and climbs a ladder: warn, throttle (lower the CPU clock by 20 %), stop the server, and restart it once the CPU has stayed cool for 5 minutes. The thresholds come from your own CPU.

| Mode | Warns | Throttles | Stops | Restarts |
|---|:--:|:--:|:--:|:--:|
| `log` (the default) | ✓ | — | — | — |
| `throttle` | ✓ | ✓ | — | — |
| `stop` | ✓ | ✓ | ✓ | — |
| `stop+restart` | ✓ | ✓ | ✓ | ✓ |

It ships in `log` mode, which only writes what it would have done to `crash.log`: nothing is protected until you choose a mode. Check first with `python3 thermal_guard.py --once`, leave it in `log` for a few days, then arm it: admin panel → **Settings** → **THERMAL GUARD** → **MODE** → `stop+restart`, the recommended mode for a public, unattended station. After two thermal stops in an hour it stops restarting by itself and leaves the server down for you to look at.

Full chapter: [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/THERMAL_GUARD.md)

### Statistics

The optional statistics server collects listener statistics for the public **Statistics** page; the admin panel's **Visitors** page keeps private statistics for the sysop: visitors, sessions, listening hours, busiest hours and countries.

Full chapter: [Statistics Server](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/README.md)

## 14. Troubleshooting

### For listeners

| Problem | Try |
|---|---|
| No sound | Press the start button; check that the browser tab and the computer are not muted; click a strong signal; try another mode; reload the page (F5). |
| Distorted sound | Lower the volume, use the right mode (an AM signal in AM), narrow the filter. |
| Sound breaks up or lags | Move the buffer one step higher; use Wi-Fi or a cable rather than mobile data; close other tabs. |
| Waterfall stops | Check the connection, close other tabs, reload the page. |
| A decoder shows nothing | Tune to the frequency its panel suggests, in the mode shown; for FT8, FT4 and WSPR check your computer's clock. |
| *Disconnected … without activity* | The station's Time Limiter; press **Connect again**. |
| *You disconnected* / *The sleep timer disconnected you* | Your own **⏻ Disconnect** or sleep timer; press **Connect again**. |
| *This receiver refused the connection* | The station's connection limit (everyone sharing your internet connection counts as one address), or a page out of date; close other tabs open on the same station and reload. |

### For sysops

| Problem | Check |
|---|---|
| The installation failed | Read `install.txt`: it shows which step failed and why. Run the installer again after fixing it. |
| The receiver does not start | `tail -f logwebsdr.txt`; is the receiver plugged in? Run `./stop-websdr.sh`, then the start script again. |
| The device is not found | Unplug it and plug it in again; log out and in after installing (group permissions). An RTL-SDR must not be held by the kernel's DVB-T driver, an RSP1A not by the kernel's msi2500 driver; `logwebsdr.txt` shows which driver the start script picked. |
| No page from other computers | The firewall, and the forwarding of the public port (9000) on the router. |
| Port already in use | Another program or a second copy of the receiver: `./stop-websdr.sh`, then start again. |
| No OpenCL device | `clinfo` lists none: install the graphics driver's OpenCL package, or run with `accelerator = "none"`. |
| High CPU, audio drops for everyone | Use OpenCL; lower the number of spot-reporting slots; check the thermal guard and the Graphs page. |
| The admin panel does not open | `sudo systemctl status phantomsdr-admin phantomsdr-proxy`; restart them. |
| https does not work | `bash setup-https.sh --status`; ports 443 and 80 forwarded, the DNS name points to your address. |
| Something is wrong after an update | `./update.sh --restore LAST`, or **⬆ SOFTWARE UPDATE… → Go Back…** on the Dashboard. |
| The build stops after an update | An old installation needs newer libraries: run `./install.sh` again. |

Full chapters: [Installation Guide — Troubleshooting](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/INSTALLATION.md#troubleshooting), [User Guide — Troubleshooting](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/USER_GUIDE.md#troubleshooting)

## 15. Commands at a glance

Run them from inside the `PhantomSDR-Plus` folder.

### Installing and setting up

| Command | What it does |
|---|---|
| `bash install.sh` | full installer for Ubuntu/Debian (`install_fedora.sh`, `install_arch.sh`, `install_opensuse.sh` for the others) |
| `bash configure-station.sh` | asks the station questions again and rewrites every config file |
| `bash configure-station.sh --show` | prints the current answers |
| `bash configure-station.sh --proxy-guide` | guide for a station behind your own reverse proxy |
| `./add-receiver.sh` | adds one more receiver |
| `./setup-rtlsdr.sh`, `./setup-rsp1a.sh`, `./setup-airspyhf.sh`, `./setup-fobos.sh`, `./setup-hackrf.sh`, `./setup-rx888-udev.sh` | install or reinstall a receiver's driver |
| `./install_rade.sh` | installs or updates the FreeDV RADE decoders |
| `./setup-drm.sh` | builds the DRM decoder |
| `bash setup-https.sh` | sets up https:// with Caddy (`--status` checks it) |
| `bash setup-autostart.sh` | starts the receiver at boot (`--status`, `--remove`) |

### Running

| Command | What it does |
|---|---|
| `./start-rx888mk2.sh` (or the start script of your receiver) | starts or restarts the receiver with its watchdog |
| `./start-all.sh` | starts every receiver in `receivers.toml` |
| `INSTANCE=vhf ./start-rtl.sh` | starts the extra receiver set up in `instances/vhf/` |
| `./stop-websdr.sh` | stops every receiver (`./stop-websdr.sh vhf` only that one) |
| `RADE_ENABLED=0 ./start-rx888mk2.sh` | starts without the RADE helper (`DRM_ENABLED=0` without DRM) |
| `tail -f logwebsdr.txt` | follows the receiver's log |
| `./recompile.sh --both` | rebuilds the server and the page (`--backend`, `--frontend`) |

### Updating

| Command | What it does |
|---|---|
| `bash update.sh` | reports what would change, then asks |
| `./update.sh --check` | report only (exit 10 = an update is waiting) |
| `./update.sh --apply --yes` | updates without asking; your edited files are kept |
| `./update.sh --restore LAST` | puts back the version before the last update |
| `./update.sh --from FILE` | updates from a downloaded `.zip`/`.tar.gz` or folder |
| `./update_rade.sh` | updates the RADE V2 decoder (`--revert` puts the previous one back) |

### Admin panel and protection

| Command | What it does |
|---|---|
| `./setup_admin.sh` | sets up the admin panel |
| `./setup_admin.sh --sudoers` | lets the panel restart the station's services (once, before updating from the panel) |
| `sudo systemctl restart phantomsdr-admin phantomsdr-proxy` | restarts the panel and the proxy; the receivers keep running |
| `sudo journalctl -u phantomsdr-admin -f` | follows the panel's log |
| `python3 thermal_guard.py --once` | shows what the thermal guard measures and its thresholds |
| `./setup-firewall.sh` | the optional kernel (nftables) flood guard |
| `./waterfall.sh` | changes the default minimum waterfall level |
| `./smeter_theme.sh` | chooses the default S-meter face |

Full chapter: [Appendix — Command Reference](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/Appendix.md)

## 16. Where to read more

The complete documentation is on GitHub, in seven languages: <https://github.com/sv1btl/PhantomSDR-Plus/tree/main/docs>

| Chapter | About |
|---|---|
| [Installation Guide](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/INSTALLATION.md) | requirements, installers, configuration, receivers, updating, troubleshooting |
| [Admin Panel](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/ADMIN_PANEL_SETUP.md) | every page of the admin panel |
| [User Guide](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/USER_GUIDE.md) | every control of the receiver page |
| [Decoders](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/DECODERS.md) | every decoder, its frequencies and settings |
| [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RADE_README.md) | FreeDV RADE V1 and V2 |
| [Several Receivers](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/MULTI_RECEIVER.md), [Two Computers](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/TWO_COMPUTERS.md), [HTTPS](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/HTTPS.md) | larger stations and secure access |
| [Receive Diversity](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RECEIVE_DIVERSITY.md), [Rig Control](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RIG_CONTROL.md), [KiwiSDR Emulation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/Aether_config.md) | listening with two receivers, with your own rig, with KiwiSDR software |
| [Connection Limits](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/CONNECTION_LIMITS.md), [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/THERMAL_GUARD.md), [Statistics Server](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/README.md) | protecting and watching the station |
| [Appendix](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/Appendix.md) | every command in one table |
