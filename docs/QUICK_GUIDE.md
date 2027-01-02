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

### What the computer needs

| | Minimum | Recommended | For an RX888 on 0–30 MHz with many listeners |
|---|---|---|---|
| CPU | two cores, 2 GHz | four cores (Ryzen 5 2600, Intel i5-6500T or better) | six cores or more |
| Memory | 4 GB | 8 GB | 16 GB |
| Disk | 10 GB free | 20 GB on an SSD | an NVMe SSD |
| Graphics | — | AMD or NVIDIA with OpenCL | a dedicated GPU with OpenCL or CUDA |
| Network | 100 Mbit/s | 1 Gbit/s | 1 Gbit/s or better |

Ubuntu 24.04 LTS is the recommended system; Ubuntu 22.04 and 26.04, Debian 12 and 13, the latest Fedora, Arch and openSUSE Tumbleweed (not Leap) are supported too. The upload of your internet line matters more than its download: every listener takes a stream of audio and waterfall.

### Notes for each receiver

The installer sets up the driver for the receiver you choose. On a station that is already installed, the receiver's own setup script does the same job on its own; each one installs the driver, adds a udev rule and the `plugdev` group, so the receiver never needs `sudo`. **Log out and back in once** after it, for the group to take effect. The scripts can be run again at any time to update the driver.

| Receiver | Setup script | Start script | Check it is seen |
|---|---|---|---|
| RX888 MkII | built by the installer; `./setup-rx888-udev.sh` for the rules | `start-rx888mk2.sh` | the log shows `rx888_stream running` |
| RTL-SDR (`RTL_V4=y` for a Blog V4) | `./setup-rtlsdr.sh` | `start-rtl.sh` | `rtl_test` |
| SDRplay RSP1A | `./setup-rsp1a.sh` | `start-rsp1a.sh` | `SoapySDRUtil --find="driver=soapyMiri"` |
| RigExpert Fobos SDR | `./setup-fobos.sh` | `start-fobos-hf.sh` (HF) or `start-fobos.sh` (RF) | `SoapySDRUtil --find="driver=fobos"` |
| Airspy HF+ | `./setup-airspyhf.sh` | `start-airspyhf.sh` | `SoapySDRUtil --find="driver=airspyhf"` |
| HackRF One | `./setup-hackrf.sh` | `start-hackrf.sh` | `hackrf_info` |

- **RX888 MkII.** After the rules are installed, replug the device once. It samples 0–30 MHz directly at 60 MSPS, the heaviest case for the computer: an OpenCL graphics card is strongly recommended.
- **RTL-SDR.** If it is not found, the kernel's DVB-T driver may hold it (`lsusb | grep Realtek` shows whether it is plugged in); the setup script blacklists that driver.
- **SDRplay RSP1A.** The setup script installs the open-source driver and blacklists the kernel's `msi2500` and `msi001` drivers, which would otherwise claim the device. A station already set up with SDRplay's own API keeps it: `start-rsp1a.sh` chooses by itself, and `grep "RSP1A driver" logwebsdr.txt` shows which one it used.
- **RigExpert Fobos.** It streams one path at a time: `start-fobos-hf.sh` for the HF inputs, 0–25 MHz by direct sampling, and `start-fobos.sh` for 25–6000 MHz; starting one stops the other. The HF path is as heavy as the RX888 and its configuration uses OpenCL; on a computer without it set `accelerator = "none"`.
- **Airspy HF+** streams 912 kHz of IQ.
- **HackRF One** streams one window at a time: the centre and sample rate in the `RX_ARGS` line of `start-hackrf.sh` must match `frequency` and `sps` in `config-hackrf.toml`, and the configuration needs `format = "s8"`.

More receivers on the same computer (for example an RX888 for HF and an RTL-SDR for 2 m) are added with `add-receiver.sh` (chapter 7).

### When the installer stops

The installer prints every step with its verdict and writes the report to `install.txt`. When a step fails, read the lines above its verdict: a missing package or a download that timed out is the usual cause; fix it and run the installer again. The answers to the station questions are saved in `station.conf`, and the receiver's `.toml` and the site information are written from them, so a change to those belongs in `bash configure-station.sh`.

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

### What happens at a start

The start script starts the receiver under its watchdog, then the helpers that belong to it: the RADE helper for the RADE decoders and, where it is installed, the DRM helper. It tries the SDR up to three times before it gives up, and the log says which driver and settings ran. A receiver that stops is started again by the watchdog, so a crash costs the listeners one reload. `./stop-websdr.sh` stops the watchdog too, so nothing comes back by itself; on a station with several receivers `./stop-websdr.sh <name>` stops only that one. In the admin panel, **Settings** has **▶ START** and **■ STOP** for the default start script, and the **Receivers** page stops or starts each receiver; the Dashboard's **System Health** shows every receiver on air or off with its uptime.

A test receiver that must not disturb the running station needs its own instance name (`PHANTOMSDR_INSTANCE=<name>` in front of the command), so that its chat and its helpers stay apart from the live receiver's.

### When it does not start

- Read `logwebsdr.txt` first: the last lines nearly always name the cause.
- OpenCL errors: set `accelerator = "none"` in the receiver's `.toml` to check the rest of the station, then install the OpenCL driver for your graphics card.
- The SDR is not found: unplug it and plug it in again, and connect a USB 3 device to a USB 3 port.
- The page opens on the station but not from outside: check the router's forwarding of port 9000 and the computer's firewall; `./setup_admin.sh --firewall` opens it on Fedora and openSUSE.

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

### Alerts in detail

A monitor inside the admin panel looks at the station every 30 seconds. Each event has its own tick box:

| Event | When it is sent |
|---|---|
| **off the air** | a receiver has not answered for about a minute (two checks in a row) |
| **back on air** | it answers again |
| **restarted** | it answers as a new process: restarted by the watchdog, a start script or the thermal guard |
| **thermal guard** | the guard changes stage (normal, warn, throttle, stopped) |
| **crash.log** | the `crash.log` of any receiver gets a new entry; the message carries its last lines |

The same alert is sent at most once every 5 minutes. The first check after the panel starts only learns the current state, so restarting the panel sends nothing. For **e-mail**, fill in your provider's SMTP server, port and security (SSL on port 465, STARTTLS on 587), user, password and **TO**; **FROM** may be a full address, `Name <address>`, or only a name, in which case **USER** must be a full address. **✉ SEND TEST** saves the form first and then says, for each channel, whether the message went out or what is still missing. The settings are kept in `admin_config.json`, the panel's private file, which is never part of a backup or an update; a saved password or token is shown as `********` and stays as it is unless you type a new one.

### Backup and restore in detail

**DOWNLOAD BACKUP** gives one zip named `phantomsdr-settings-<call>-<date>.zip`. It holds every `*.toml` of the installation (the receivers' configurations and `receivers.toml`), `station.conf`, `frontend/site_information.json`, `frontend/src/bands-config.js`, `markers.json`, `autorun.json` (spot reporting), `websdr_relay.json`, `drm.json`, the two ban lists, and for every extra receiver its `config.toml`, `instance.env` and `markers.json`, with a `BACKUP-INFO.json` that lists the date, the computer and the files. The admin password, the alert secrets, the logs and the program itself are never in it.

**RESTORE** writes back only files of that same list; anything else in the zip is skipped and named. Before a file is replaced, the current one is copied to `admin-backups/restore-<date-time>/`, so a wrong restore can be undone by hand. The answer says what to do next: restart the receivers after a `.toml`, `instance.env` or `station.conf`; rebuild the page with `./recompile.sh --frontend` after the site information or the band settings; restart `phantomsdr-websdr-relay` after the relay settings.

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

### The schedule in detail

Under **BANDS & MODES**, the **SCHEDULE** card has a row for every ticked band and mode, with 24 boxes for the hours 00 to 23 UTC. A ticked box means that slot decodes and reports in that hour; in the other hours it sleeps with its connection to the receiver closed, so it costs no CPU and takes none of the receiver's listener places. A slot with every hour ticked runs all day, which is how every existing configuration starts.

- Click a box to tick or untick it, or drag across several. **24h** ticks every hour, **Clear** none.
- **Day** and **Night** mean 06–18 and 18–06 local *solar* time at your grid square (for KM17, Day is about 04–15 UTC). Solar time is right for any station and does not move with daylight saving.
- The band button of a row (for example **→ 20m**) gives the other ticked modes of that band the same hours.
- **show local time** labels the columns in your browser's time; the schedule itself is always kept in UTC.
- The **AT ONCE** row counts the slots running in each hour. A red number is above **MAX SLOTS**, and **SAVE CONFIG** refuses until you fix it. MAX SLOTS limits the slots running at the same time, not over the day, so a schedule lets more bands share the same computer.
- The dot before each row is green while that slot decodes, amber while it opens for its next hour or closes, and grey while it sleeps or the daemon is stopped.

A slot opens a little before its first hour, about 25 seconds for FT8 and JS8 and just over 2 minutes for WSPR, so that the first cycle of the hour is decoded; it closes a few seconds after its last hour. A connection that drops, because the receiver was restarted for example, is opened again after 30 seconds.

### Starting by itself, counters and limits

With **Start automatically after a reboot or crash** ticked and saved, the admin panel starts the daemon about a minute after it comes up itself, then checks every minute that it still runs. **STOP always wins**: after STOP the daemon stays off, reboots included, until you press START, and the status card says `ON, held by STOP`. A daemon that dies five times within 15 minutes is left alone for 30 minutes.

The tiles under **SPOTS UPLOADED PER DECODER** count the spots uploaded since the daemon last started. The number beside each checkbox is that band and mode's all-time total; amber with a dot in front (`·123`) means decoded but not uploaded yet, which is normal between uploads. **FREE ALL SLOTS** unticks everything, switches both destinations off, stops the daemon and erases the all-time counters; it cannot be undone.

The daemon is light, but the receiver is the real limit: an RX888 at 30 MHz needs OpenCL. WSPR costs the most, about 30 seconds of one core per band and slot, so on a computer with four cores keep to about six FT8/FT4 slots and three WSPR slots at the same time, and watch the Graphs page.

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

**How the proxy chooses the receiver.** Every receiver is a complete server of its own, with its own SDR, configuration and internal port; `proxy.py` reads `receivers.toml` and sends each request to one of them. It decides by `?rx=<id>` in the address first (the page adds it to everything it opens, so a tab stays on its receiver), then by the `rx` cookie, then by the host name if a receiver lists it under `hostnames`, and otherwise takes the default receiver.

**Starting them.** `./start-all.sh` starts every receiver that has a `launcher`; set the admin panel's **Default start script** to `start-all.sh`, so that its Restart and the thermal guard bring back every receiver and not only the main one. While a receiver is stopped its button disappears from the page, and it comes back when the receiver runs again; with only one receiver left, the *Receivers:* line goes away. The RADE helper belongs to the main receiver only.

**What listeners see on each receiver.** A page on a second receiver loads that receiver's own `site_information.json`, so its band buttons, starting frequency, users list and station details are its own, and the *Connected Users* and *User Statistics* windows show the receiver whose page they are on. Above 30 MHz the S-meters read VHF S-units (S9 at −93 dBm, the IARU Region 1 standard); the dBm figure is never changed. For an RTL-SDR, `add-receiver.sh` writes a starting calibration at a fixed gain, so check it with a known signal and calibrate again if you change the gain.

**How many fit.** The software sets no limit; the hardware does. An RTL-SDR uses about 5–10 % of one core and about 38 Mbit/s of USB. All USB 2 devices share one 480 Mbit/s bus, so three or four RTL-SDRs per bus is a safe figure; add them one at a time, and use a powered hub beyond two. A second wideband receiver competes with the first for USB 3, CPU and GPU. Listeners cost more than receivers: each takes CPU and upload on the receiver they use.

**Traps.** Two RTL-SDR Blog V4 sticks report the same serial: give each its own with `rtl_eeprom -s <serial>`, one stick plugged in at a time, and name it in `instance.env`, or after a reboot they may swap receivers. A KiwiSDR client always lands on the default receiver, so keep `[kiwi_emulation]` off on the others. Give each receiver its own name in `[websdr]`, and behind the proxy set `[websdr] public_port` to the port listeners use, or the directory listing shows the internal one.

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

**Good to know.** Each computer keeps its own admin panel; start, stop and update the second receiver from its own. The public computer's **Users** page lists the listeners of both computers, and its **RX** column says which receiver each one uses. RADE, DRM and the statistics come from the public computer for both receivers, and Kiwi programs always reach the main receiver. Turn the second receiver's own directory listings off in its configuration (`register_online=false` under `[websdr]`, `enabled=false` under `[websdr.org]`).

| Symptom | What to check |
|---|---|
| The second receiver's button is missing | the proxy lists only receivers it can reach: the second receiver is stopped, is bound to `127.0.0.1`, or a firewall blocks its port |
| Every listener of the second receiver shows as Local, or the fourth one is refused | `trusted_proxy` is missing there, or is not the public computer's local address |
| The settings were lost after `configure-station.sh` ran on the second computer | it writes `siteIP` again: put the public address back |

Full chapter: [Two Computers, One Address](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/TWO_COMPUTERS.md)

### https://

With https:// the browser shows the padlock, and the page gets its better audio path (the browser's AudioWorklet needs a secure page). You need a DNS name and ports 443 and 80 forwarded to the station, besides 9000. Choose https in the station questions, or on a running station:

```bash
bash setup-https.sh
bash setup-https.sh --status
```

It installs Caddy, which gets a free Let's Encrypt certificate and renews it by itself, and hands the visitors to `proxy.py` on port 9014. The http address keeps working for websdr.org, Kiwi clients and http-only partners. A station that already has its own reverse proxy (nginx, Nginx Proxy Manager, Apache, Traefik) gets a guide with `bash configure-station.sh --proxy-guide` instead: forward the whole site to `http://<this computer>:9014/`.

**What changes for listeners with https.** Both addresses keep working: directories and the websdr.org map keep listing the http address, and websdr.org's callback and Kiwi clients use http. Over https the browser gives the page the AudioWorklet, a steadier audio path. Receive diversity partners that offer only plain http (most PhantomSDR+ stations and every KiwiSDR) cannot be opened directly from a secure page, so the page reaches them through the station's own relay; keep the relay on, and check it with `https://<your name>/relay/status`. Through the relay the partner sees your station's address, so a partner with a per-address limit counts all your relayed listeners together. For rig control, Chrome and Edge ask once for permission to reach devices on the listener's own computer; refusing it only disables TCI-CAT.

**Only in the house.** Without a DNS name, `bash setup-https.sh --lan` lets Caddy issue its own certificate for the computer's local address. Browsers warn the first time: accept it, or run `sudo caddy trust` on the receiver computer and import Caddy's root certificate on the others.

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

The text before the arrows shows what the scanner is doing: `Scanner` while idle, the frequency it has reached while scanning, `◉ 3s` while it counts down to resume, `◉ 30·22s` while the channel is still busy, and `◉ hold` when it will stay put. The threshold button (for example `30 dB · 4 ▾`) shows the level it measures right now beside the threshold and opens the settings:

| Setting | What it does |
|---|---|
| **Range** | *Scan Band* sweeps the band the scan starts in; *Scan Visible* sweeps exactly what the waterfall shows and follows it if you zoom or drag |
| **Scan** | *Every channel* tunes and listens to each channel in turn; *Skip empty* reads the spectrum and jumps straight to the signals |
| **Stop at** | how far above the band's noise floor a channel must be to stop the scan, in dB; the floor is followed all the time, so one setting works by day and by night |
| **Resume after** | how long a channel must stay quiet before the scan moves on; pauses in speech do not restart it; *Hold* stays until you press a button |
| **Max stay** | moves on after this time even if the signal is still there, so a permanent carrier cannot hold the scan for ever |

An empty channel does not read 0 dB: watch the live figure for a moment and set the threshold above it. The step follows the mode, 1 kHz in SSB, 0.1 kHz in CW, 5 kHz in AM, 9 or 10 kHz on medium wave and 9 kHz on long wave, and stops land on the channel grid. At the edge of its range the scan wraps round and carries on. The settings and the locked-out channels are remembered in your browser.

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

Switch between them with the buttons at the bottom of `/mobile` (**Mobile extended view**, **Full desktop view**) and the **Simplified mobile** button in the extended layout. In the extended view a tap, typed digits, a band button or a link slides the view so the new frequency is centred, at the zoom you chose. The address bar follows your tuning, so reloading the page, bookmarking it or sending the link to someone returns to that exact frequency; a frequency outside the receiver's range is pulled back to the nearest edge, so an old link never leaves you off the band.

The mode follows the band plan on both pages: tune into a segment marked AM, LSB, USB or CW and the receiver switches to that mode. A mode you choose by hand stays while you move inside the same segment, and outside the defined bands your mode is left alone. A running digital voice decoder keeps the receiver, so tuning does not interrupt it. When the view you switch to has no equivalent for your mode, the band plan chooses it; SAM on the simplified page becomes AM with the synchronous detector in the extended view, and back again.

`/mobile` has tabs for **Audio**, **Bands**, **Marks** (bookmarks), **Users**, **Chat** and **Div** (receive diversity), the **⏻ Disconnect** button with the sleep timer, and on a station with several receivers a second row of receiver buttons in its top bar. On a slow mobile connection, add `?diag=1` to the address to see the delay and the state of the buffer.

### Keyboard and screen readers

The page works with NVDA, JAWS, Narrator, VoiceOver, TalkBack, Orca and ChromeVox; every control has a spoken name and pop-up windows take and return the focus. Shortcuts that work anywhere: **Alt + Shift + F** says the frequency, mode and bandwidth; **Alt + Shift + S** the signal strength, SNR and peak; **Alt + Shift + R** reads the decoders' text aloud; **Alt + Shift + C** reads new chat messages; **Alt + Ctrl** opens the number pad; **Alt + Shift + D** opens Disconnect and the sleep timer; **Alt + Shift + H** says the shortcuts. The keys **l**, **u**, **a**, **q** and **f** change the mode.

**All the tuning keys.** The arrow keys tune from anywhere on the page:

| Keys | Up / Down | Left / Right |
|---|---|---|
| arrow alone | ±10 Hz | ±100 Hz |
| **Shift** + arrow | ±1 kHz | ±10 kHz |
| **Ctrl** (or **Cmd**) + arrow | ±100 kHz | ±500 kHz |
| **Shift + Ctrl** + arrow | ±1 MHz | ±10 MHz |

**Right Ctrl** drops the fraction, tuning to the whole kHz at or below the frequency. In the chat box, and whenever a slider, a list or a text field has the focus, the arrows work on that control instead. On the frequency display, hover a digit and scroll, or left-click to raise and right-click to lower it, by that digit's own place value. The mouse wheel over the waterfall zooms; with **Ctrl** or **Shift** it tunes, and with **Shift + Ctrl** it snaps to the nearest whole kHz. **Escape** closes the open pop-up window, the top one first.

**The number pad.** A click in the black frequency box, away from the digits and the analog meter, opens it. Type the frequency on its keys or on the keyboard (`.` or `,` for the decimal point) and press **kHz** or **MHz**; on the keyboard, Enter means kHz and `M` means MHz. So `7100` + kHz tunes to 7.100 MHz and `14.2` + MHz to 14.200 MHz. **C** clears, **⌫** deletes the last digit, and Escape closes the pad without tuning.

**What the screen reader says by itself.** The two reading switches (decoders and chat) stay off until you turn them on, and the browser remembers them. After tuning with the arrow keys or changing the mode, the new frequency and mode are said once the keys stop. Said once, by themselves: a callsign the RADE decoder reads, the RADE V2 hint that a **Tune up / Tune down 62 Hz** button has appeared, and the inactivity warning (press any key to stay connected). In QUAM the mode button says when the stereo pilot is found, in SAM when it is locked. With NVDA or JAWS the single-letter mode keys need focus mode (NVDA + Space). On a Mac, Alt is the **Option** key. On a phone, use `/mobile`: its controls say their names and which one is selected, and new chat messages are read while the Chat tab is open.

### The noise controls in detail

**NR**, **NB**, **NS** and **AN** are separate switches, each for another kind of noise, and they can be combined freely. None of them reaches the decoders, so set them purely by ear.

- **NR** estimates the noise in each part of the audio spectrum and turns those parts down, leaving what stands above the noise. Steady tones such as a CW note or a carrier are recognised as signal and kept. Typically the noise between words drops by 10 to 12 dB, while strong speech loses well under 1 dB.
- **NB** watches the audio envelope and silences only the samples that spike far above it, about a millisecond per crash, faded in and out so that the blanking does not click itself. The 50 Hz and 60 Hz mains hum notches follow this button.
- **NS** measures the band's own noise floor over several seconds and applies a fixed cut to whatever sits at that floor, deeper at high audio frequencies than at low ones. Where NR reacts moment by moment, NS is slow and steady: it lowers the hiss without the "underwater" sound of strong noise reduction. It works in USB, LSB and AM only, and measures again after every retune or mode change.
- **AN** finds and removes steady tones by itself, several at once, and keeps a drifting one notched. It is bypassed in CW, where the wanted signal is itself a steady tone.

NR and NS add about 40 ms of delay each (about 80 ms together); NB and AN add none.

**SQL** has three settings: **Off** (always playing), **Auto** (sets the threshold itself) and manual, with the slider. In FM it switches on by itself 2 dB above the channel's noise; if a station is already on the frequency, it stays open until the channel goes quiet and only then sets the threshold, so nothing you are hearing is cut. Another mode switches it off again, unless you pressed SQ or moved its slider in the meantime. While SQ is off, its threshold figure is shown in grey.

**AI** uses RNNoise, a small neural network trained on voice, entirely in your browser: nothing is sent anywhere, and the receiver does no extra work. The first click loads the module (about 1.3 MB) and the button pulses while it loads. The slider sets how strongly it works while someone is talking (50 % by default); between words it works harder on its own. The AI label under the frequency lights cyan while it works and is half-dimmed in modes where it does not act (CW, FM, the data modes and C-QUAM). On weak stations, below about +6 dB SNR, it smooths its decisions so that speech does not sound "watery"; if a very weak signal still sounds processed, lower the slider.

### Buffer and delay

Audio reaches the browser in small packets, about 35 ms each, and the browser keeps a little in hand so that a late packet does not leave a gap. That reserve is the **buffer**, and it is most of the delay between the receiver and your loudspeaker. The button with the network sign moves the buffer one step up per click and turns green above the lowest step; the slider beside it picks a step from 1 to 6. The lowest step suits a wired connection; phones start on step 2, and on home Wi-Fi the delay is typically about 100 to 150 ms. To see how your connection behaves, open the page with `?diag=1` added to its address: `/mobile` then shows the delay, the irregularity of the connection and the state of the buffer, and the desktop page writes the same line to the browser console (F12) every ten seconds.

### The modes in detail

- **SAM.** A second press on **AM** gives synchronous AM; the label turns yellow. A line such as `SAM +3.2 Hz · 97%` shows how far the station's carrier is from the dial and how well the detector is locked: yellow from 85 %, grey below 60 %. A station on its nominal frequency reads within a few tenths of a hertz; a larger figure is the station's own offset. A third press returns to plain AM.
- **QUAM.** Stereo starts about two seconds after you tune in, once the station's 25 Hz pilot is present and clean. Two decoders run side by side, one for the best separation while the carrier is steady and a more robust one while it fades, and the receiver moves between them by itself; the pilot is filtered out of the sound. The sound gets a gentle treble lift of about 2 dB from 2 kHz up, and above about 3.7 kHz the treble plays in mono, because there a medium-wave station's stereo difference is mostly noise. In AM and QUAM the volume slider stops getting louder at about 60 %: broadcast sound is already compressed and reaches full level there. C-QUAM is the only mode carried with Opus (stereo, 320 kbit/s, set up for music); every other mode comes as lossless FLAC.
- **FM** opens 10 kHz wide below 30 MHz and on the 12.5 kHz channel above it; a receiver that sends 12 kHz audio demodulates 11.96 kHz of that channel, which holds a whole 12.5 kHz FM signal.
- **CW** opens 250 Hz wide. The **IF Filters** window has **100 Hz** and **250 Hz** buttons; at 100 Hz the signal has to be tuned within about ±50 Hz. **CW-L** takes the tone from below the carrier; the desktop page has no button for it, but `/mobile` has, and a link can name it. Links written for KiwiSDR or UberSDR work too: `modulation=CWU` opens in CW and `modulation=CWL` in CW-L.

### IQ: recording and demodulators

**IQ** sends 12 kHz of the band centred on the dial, I on the left and Q on the right, as a KiwiSDR plays it. It sounds like hiss, because it is the signal before any demodulation. It is always sent lossless (FLAC), since Opus would destroy the phase between the two channels. The level follows the band: noise stays at about −45 dBFS and a strong station is brought to about −20 dBFS. NR, NB, NS, AN, AI and the squelch do not act, and choosing IQ switches off any running decoder. **Audio** under *Recording Options* records it; **Download IQ** then saves a WAV file (16-bit stereo) named for example `PhantomSDR_20261026_031500Z_6030000Hz_IQ.wav`, which HDSDR, SDR#, SDRuno and SDR++ open already tuned.

Where the station offers it, **Width** also has **24 kHz** and **48 kHz**: 24 kHz takes in DRM's wide modes or a station with both neighbours, 48 kHz a group of broadcast stations or a whole CW sub-band. A wider IQ costs the station more upload (about 0.7 Mbit/s at 24 kHz and 1.4 Mbit/s at 48 kHz, against 0.35 Mbit/s at 12 kHz), so the station decides how many listeners may have it at once; when every place is taken you stay at 12 kHz and the page asks again every 30 seconds.

The **IQ Demodulators** panel runs up to six receivers on the I/Q in your browser, without retuning the receiver. Each row has its mode (USB, LSB, CW, AM, DSB, FM), its frequency with 100 Hz and 10 Hz buttons, a level bar, **M** to mute and a button to remove it; the selected row also has **Width**, **Volume** and **Pan**. **DSB** follows the carrier by itself, so suppressed-carrier DSB and AM stay clean and steady. An example: a DX station working split, with one LSB demodulator on the DX panned left and one on the callers a few kHz up panned right.

### Waterfall tools in detail

- **Zoom** has 20 steps; each narrows the view around the dial by the same factor, down to a few kHz. **To Band** and the band buttons move the slider too, so the next move zooms on from the band's view.
- **Auto Adj.** turns the noise floor across the visible span into an even dark background, even where the noise differs from one part of the span to another, and stretches everything above it. While it is on, the Min and Max sliders are locked and show the measured floor and peak, and the spectrum's dB scale is hidden, because its heights are then adjusted levels. SERVICES, HF FAX and NAVTEX switch it on while they run.
- **3D.** A click on an older row tunes to that row's frequency, and the frequency under the mouse then also gives the row's age (for example `7.074.000 · −6 s`). The marks on the left show how many seconds back a row is, those on the right how many dB above Min a peak reaches. **⚙** sets **Angle** and **Depth**, **Reset** returns to the defaults. The view needs WebGL2; a video recording made while it is open records the 3D view.
- **Activity markers** appear at a span of 3.5 MHz or less. Signals under about 10 dB SNR (weak SSB apart), anything wider than one channel and a carrier that never breaks for 10 minutes are left out, and wide digital modes such as RADE can show as SSB. The sysop can switch them off, or choose the bands, per receiver under **Receivers → ✎ CHANGE SETTINGS**.

### The audio analyser in detail

The analyser's frequency axis follows the mode: 0–4.5 kHz in SSB, 0–2 kHz in CW, 0–5.5 kHz in AM and FM, reversed in LSB so that it reads in the same direction as the waterfall. A cyan line marks the dial (in CW the 600 Hz note), and under the mouse it shows both the audio frequency and the frequency on the air. In AM and FM it shows the station as it is on the waterfall, carrier in the middle. The line under the spectrum gives the occupied width (the −26 dB method) with a verdict: green within the norm, amber wide, red for likely splatter. While the analyser is open the page keeps a second, hidden waterfall connection centred on the station, so every measurement works at any zoom; it costs about 12–14 KB/s, some 45 MB an hour, so close the analyser on a metered connection. The **Mute** button in its header silences the receiver while the analysis goes on, useful for checking your own transmission. In the SSB report, **Store A** keeps the average voice shape as a dashed curve to compare after the other station changes something, and **Generate a listening report** downloads an HTML file with the verdicts, a picture of the spectrum and the last 20 seconds of audio. The measurements are indicative: fading, the filter and the AGC affect them, so prefer Slow AGC.

### Chat and bookmarks in detail

In the chat, **↪ Reply** next to a message's time answers it: a line above the input box shows what you are answering (Esc cancels), and the answer appears indented under the message, with a short quote. The server keeps the last 20 messages. A frequency in a message is a link that tunes there in the mode given with it and frames the band as **To Band** does.

A **bookmark** has a name and an optional short label. On the waterfall it appears as a thin cyan frame with yellow text, on top of the station's markers, and its click takes priority: it tunes and sets the mode, exactly like a marker. The pencil edits a bookmark, the bin deletes it, **Export** saves the list as a JSON file and **Import** reads one, so a list can be shared or taken to any other PhantomSDR-Plus receiver.

### The propagation page

**Propagation**, under **Open Additional Info**, grades every band from 160 m to 6 m as Good, Fair, Poor or Closed for five distances: up to 300 km, 300–1000 km, 1000–2000 km, 2000–3000 km and DX beyond 3000 km. The grades come from the nearest ionosondes (foF2 and MUF), the position of the sun, and the solar and geomagnetic data (solar flux, Kp, X-rays, solar wind). The map is a globe centred on the station: drag to spin it, right-drag or Ctrl+drag to tilt it, and **2D / 3D** switches to a flat map. For every open band a dashed ring shows where its skip zone ends and a solid ring its farthest reach; a click on a band shows its own open area. The globe also shows the MUF and foF2 contours, day and night with the greyline, and every reporting ionosonde. It needs WebGL2 and refreshes every 10 minutes. It is an estimate for paths from this receiver, not a record of what is being heard.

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

### Decoder ID in detail

**Decoder ID** is off by default and costs nothing while it is off. Press **On** and leave the signal tuned: for about half a minute it shows *Listening…* with a progress bar, because its timing measurements need two complete FT8 cycles, and then it names the mode with a confidence figure, green above 75 %, amber above 50 %, orange below. Treat an orange answer as a hint. Beside it stands what was measured: occupied bandwidth, tone spacing, symbol rate, burst length, the UTC grid it fits, and the signal-to-noise ratio. **Use** starts the decoder and sets the receiver up for it; for the modes of the FLDIGI and SERVICES windows it also picks the right variant (RTTY, PSK31 or Olivia; Weather RTTY; DSC). Runners-up follow after **or**; a click tries one instead. A small mark means the tuned frequency is a known calling frequency for that mode, which counted in the ranking. Decoder ID never switches the decoder by itself, and it switches itself off once a decoder starts.

### The QRSS grabber in detail

The grabber has its own **QRSS** section beside the Spectrogram. **Show** opens it; pick a window in **Band** and press **Tune**, which tunes there, switches the receiver to CW and sets a passband just wide enough for the slice you watch, so the dial reads the true QRSS frequency. **Speed** matches the beacon's dot length; **Centre** (100–3000 Hz) and **Span** (20, 50, 100 or 200 Hz, opening at 100 Hz) choose the slice; **Gain** (−10 to +40 dB) brightens faint traces; **Color** offers Rainbow, Green and Grayscale; **Clear** wipes the picture. The status line under it gives the resolution in use (for example `0.183 Hz/bin · 5.5 s window`) and the column rate.

How to read it: a steady carrier draws a straight line; slow Morse draws it as short and long dashes, read from left to right; curved or drifting traces are a beacon's oscillator warming up or cooling down, often the way regular watchers recognise a station; vertical streaks across the whole slice are static crashes or local noise. Be patient: at QRSS 30 one column takes 5.5 seconds, so a callsign can take ten minutes or more to cross the screen. A wide span at a slow speed is the heaviest combination for your computer; on a modest one prefer 50 Hz.

### HF FAX in detail

Most fax stations use the defaults marked ★: **LPM** 120 (lines per minute), **IOC** 576 (index of cooperation) and **Shift** 800 Hz; change them only for a station known to use others. Two lamps under the picture show the start and stop tones: **300 Hz phasing** lights cyan at the start of a chart, **450 Hz stop** red at its end, and **[PHASING]** in the header means the decoder has locked onto a new chart. The picture scrolls upward, so the newest line is always at the bottom.

### Good habits with the decoders

- FT8, FT4, FT2, JS8 and WSPR depend on your computer's clock, not the station's: keep it synchronised with internet time (NTP). A clock a couple of seconds off is enough to stop decoding.
- The decoders keep running while the page is muted or squelched, and the noise controls never reach them. The one display that follows what you hear is the audio analyser, which is meant to show the filtered sound.
- Only one decoder runs at a time, but the QRSS grabber can run beside it.
- A running decoder holds its mode and passband while you retune; when you switch it off, the mode and passband return to the band plan's default for the frequency.
- When many listeners decode at the same time, nothing slows down on the station: the decoders work in each listener's browser (DRM and RADE on the server).

### Reading the decoders' output

**FT8, FT4 and FT2.** Each cycle brings a batch of messages. A typical one, `CQ DX AA1BB FN31`, is a CQ call from AA1BB in grid square FN31, asking for distant stations. A long message ends in "…": a click on its row opens it in full, another click closes it. The **Farthest** field shows the greatest distance decoded in this session, in kilometres.

**JS8** has two lists. *Messages still arriving* stand at the top in green with a blinking cursor: a JS8 message can take four cycles, a full minute at Normal speed, so a sentence builds up there. *Completed messages* fill the main list with the audio frequency, the SNR (in a 2500 Hz reference bandwidth) and the text, callsigns in green. `SV1BTL KM17: HB` is a heartbeat, a station saying it is on the air; `KN4CRD: K0OG SNR -05` is a directed message, KN4CRD telling K0OG it hears them at −5 dB. A message shown dimmed and in italics timed out before its last part arrived: the text is real but may be cut short. JS8 has five speeds (Slow 30 s, Normal 15 s, Fast 10 s, Turbo 6 s, Ultra 4 s); almost all activity is at Normal, and JS8 is much quieter than FT8, so give it five or ten minutes on 7.078 or 14.078 MHz before deciding something is wrong. Leave **Sync offset** on **Auto**.

**WSPR.** Each spot shows the UTC even minute, the callsign, the transmitter's grid square, its power in dBm, the exact audio frequency within the WSPR passband and the SNR. The first slot starts at the next even UTC minute, so a short wait after switching on is normal, and the computer's clock must be within about a second of UTC.

**CW.** The panel's header gives the signal's tone in Hz and the estimated speed, for example `≈ 700 Hz · 22 WPM`, or *scanning…* while no signal is found. On an empty channel nothing prints, because plain noise gives no clear difference between key-down and key-up. Speeds from about 8 to 40 WPM are copied, Farnsworth sending included, and a signal that fades and comes back keeps being read. The **Pitch** slider sets the note from 500 to 800 Hz (600 Hz until you change it), **Save** writes the text to a file. The decoder prefers one clean signal; strong signals close by can confuse it. The **CW Browser** holds the receiver on USB with a 200–3000 Hz filter while it runs and gives your own mode and filter back when you switch it off.

**NAVTEX.** Each message is framed by `ZCZC` and `NNNN`. The four characters after `ZCZC` give the station letter, the subject (`A` is navigational warnings) and a serial number, so `ZCZC MA12` is message 12 of station M, a navigational warning. The schedule table shows each station's letter, its next broadcast and a countdown, amber within 2 minutes and red within 30 seconds. On 518 and 490 kHz the range is typically 200 to 400 nautical miles; the HF channels reach much farther.

**SSTV.** The status line tells you what the decoder is doing:

| Status | Meaning |
|---|---|
| `Waiting for VIS / AUTO lock` | listening; nothing identified yet |
| `Martin M1? verifying sync…` | a candidate is being checked against the next lines |
| `Martin M1 lock (VIS)` | locked from the picture's header |
| `Martin M1 lock (AUTO)` | locked from the timing of the sync pulses |
| `Martin M1 lock (MANUAL)` | started with **⏺ Force** |
| `Candidate rejected (no sync)` | the candidate failed; normal on noise |
| `— sync lost, resetting` | the signal disappeared in the middle of a picture |
| `Frame complete` | the whole picture was received |

A correctly tuned picture has its sync pulses at 1200 Hz and its content between 1500 Hz (black) and 2300 Hz (white). If you see a picture on the waterfall but the decoder does not lock (an unusual mode, a weak signal, a missed header), choose the mode by hand and press **⏺ Force**: the frame starts at your click and still snaps to a real sync pulse if it finds one. Changing the sideband by hand clears the frame and starts fresh.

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

### Choosing a digital voice mode

| Mode | Width on USB | Decoded | Found off tune | Best for |
|---|---|---|---|---|
| **RADE V1** | about 1500 Hz (filter 700–2200 Hz) | on the server | locks within about 1.5 s | the FreeDV stations of most operators |
| **RADE V2** | about 800 Hz (filter 1040–1930 Hz) | on the server | about ±30 Hz; one carrier off, the panel gives a 62 Hz hint | weak signals, down to about −6 dB SNR |
| **NORA V2** | about 800 Hz (1100–1900 Hz) | in the browser | about ±150 Hz | narrow, robust speech |
| **Mondrian** | 2.3 kHz (350–2650 Hz) | in the browser | about ±200 Hz | the best sound, when there is room and a good signal |
| **PACE V1** | 600 Hz (1200–1800 Hz) | in the browser | about ±50 Hz | the weakest signals, most words still at −8 dB |

All are received on the upper sideband; only a RADE V1 station that still transmits on LSB needs **RADE1** pressed a second time. When you do not know the mode, **AUTO** finds it from the station lists.

### Lossless audio for every voice decoder

Digital voice decoders need the signal exactly as it was received. Every one of them is fed lossless FLAC audio, never Opus: while a voice decoder runs (RADE V1, RADE V2, NORA V2, Mondrian or PACE V1), the page tells the server that it takes no Opus, and the server keeps that listener on FLAC, also on a station whose `audio_compression` is set to `"opus"`, and C-QUAM cannot switch it to Opus meanwhile. When the decoder stops, the listener returns to the station's own setting. The sysop has nothing to set.

### The decoders of 1 January 2027

The author of PACE and Mondrian, Pieter Ibelings (N4IP), improved both receivers on 1 January 2027, and this station uses the new versions. The signal, the weights and the way the page uses them are unchanged, so old and new stations work together, and browsers fetch the new decoders by themselves.

- **PACE V1 1.0.4** has fewer dropouts after lost audio (a sound card or a busy computer that drops or adds a few milliseconds), in strong echoes, and when a receive filter cuts into the signal. The author asks for a filter that keeps at least 1100 to 1900 Hz; the **PACE** button sets exactly that passband, so if you narrow it by hand, do not go inside it.
- **Mondrian** now finds steady carriers on top of the signal (a broadcast station, someone tuning up) and takes out up to four at a time, and it limits static crashes. In a test with two strong carriers on a Mondrian signal, the old receiver locked only a fifth to a third of the time and read no callsign; the new one kept the whole speech and the callsign.

### The RADE panel and the callsigns

| Lamp | Meaning |
|---|---|
| red, *Connecting to sidecar…* | the station's RADE helper cannot be reached (port 9012) or is not running |
| yellow, *Searching for signal…* | the helper is connected, but no RADE frame is found yet |
| yellow, *V2 signal ~62 Hz off — tune up / down* | RADE V2 only: the station is one carrier off; the **▲ / ▼ 62 Hz** button retunes |
| green, *Synced · SNR x.x dB* | decoding: the speech plays |

FreeDV sends the operator's callsign with every over: RADE V1 at the end of the over, RADE V2 every few seconds during it. A callsign is shown only when it decodes without error, so on a weak or fading signal some overs bring none. With RADE V2 each over starts 2 to 3 seconds late, because V2 keeps the signal while it locks and then plays the start of the over. Below about −2 dB SNR V2's audio is muted, unless the last two seconds look like real V2; then it plays down to about −6 dB. This keeps garbled sound away on busy LSB voice frequencies heard on USB. When you switch a voice decoder off, the mode and passband return to the band plan's default.

### When digital voice stays silent

1. Check that someone is transmitting: **FreeDV Reporter** and **NORA Map** show who is on the air now, and **AUTO** goes there by itself.
2. Check the sideband: every mode here is USB; only an old RADE V1 station may need RADE1 on LSB.
3. Tune closely enough: PACE within about 50 Hz, RADE V2 within about 30 Hz (or press the 62 Hz button it offers), NORA V2 within about 150 Hz.
4. Give it time: RADE V1 takes up to 1.5 seconds to lock, RADE V2 2 to 3 seconds, and the browser decoders need their files on the first use (about 7 MB for NORA V2 and PACE, 3.2 MB for Mondrian).
5. Mondrian needs its whole 2.3 kHz and a good signal; on a weak one try PACE or RADE V2 if the station offers them.
6. A red RADE lamp is a matter for the sysop: System Health shows whether RADE V1 and V2 are ready, and starting the receiver again also starts the RADE helper.

### DRM

**DRM** (Digital Radio Mondiale) is digital broadcasting on shortwave and medium wave. It is decoded on the station's server, so it plays in every browser, xHE-AAC included.

1. Press **DRM**. The mode reads DRM and the passband covers the whole 10 kHz channel.
2. Pick a broadcast in the selector and click **⇒ Tune**, or tune to the centre of a DRM channel yourself.
3. Watch the lamps: once **Audio** is green, sound comes out.

The selector lists the DRM Reception Project schedule, refreshed every hour, with the broadcasts beamed towards this station first. The panel shows the sync lamps (Signal, Time, Frame, FAC, SDC, Audio), **WMER** (from about 10 dB the audio decodes), MER, SNR, the robustness mode, bandwidth, QAM, protection and codec, and the station's name, language and text message. While DRM is on, the receiver's own audio is muted. The sysop builds the decoder with `./setup-drm.sh` and sets on the Dashboard how many DRM listeners may decode at once (1–20).

| Lamp or figure | Meaning |
|---|---|
| **Signal, Time, Frame, FAC, SDC, Audio** | the sync lamps: green OK, amber data error, red CRC error, grey not present; sound comes out when **Audio** is green |
| **WMER** | the figure that predicts decoding: from about 10 dB the audio decodes |
| **MER, SNR** | modulation error ratio and signal-to-noise ratio, in dB |
| **Mode, BW, QAM, Prot** | robustness mode (A–E), channel bandwidth, constellation and protection levels |
| **Codec** | AAC, AAC+SBR or xHE-AAC, as the station signals it |

On a weak or fading signal a damaged frame fades into a short reverb and silence instead of a burst of noise, and the decoder locks again by itself when the signal returns. "No decoder on the server for …" means this station cannot decode that codec. For sysops: `./setup-drm.sh` builds the decoder (the installers run it and `update.sh` offers it), the helper starts and stops with the receiver, and `DRM_ENABLED=0` in front of the start script switches it off.

Full chapter: [Decoders — DRM](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/DECODERS.md#13-drm)

## 12. Receive diversity, KiwiSDR software, rig control

### Receive diversity

Combine your receiver with a second receiver somewhere else and listen to whichever of the two has the better signal at the moment. When one site drops into a fade, the other usually has not. It is selection, with a short crossfade at each switch, and the voice loudness is matched so a switch does not jump.

1. Open the **Receive Diversity** panel below the decoder windows.
2. Choose the second receiver's type: **PhantomSDR+** (`host:9000`), **KiwiSDR** (`host:8073`), **UberSDR** (its normal web port) or **WebSDR** (`host:8901`).
3. Type its address, or pick one you saved, and press **Start**.
4. Tune your own receiver as usual; the second one follows frequency, mode and passband.

Everything runs in the listener's browser; only a WebSDR as partner needs the station's WebSDR relay. You listen one to three seconds behind real time, and the decoders keep using the local receiver. What you gain is continuity on a fluttery path, and often less local noise, not a stronger signal.

**Reading the panel.** Beside the title one word says where you stand: `off` (grey), `Please wait…` (amber: connecting, or connected and still aligning), `Ready` (green: linked, locked and following the better site), or the other receiver's own error in red, which means it has failed and will not recover by itself. Amber means keep waiting, red means read the message. A coloured dot shows which site you hear: green for your own receiver, cyan for the other. The small table under it gives:

| Row | Meaning |
|---|---|
| **link** | the connection to the second receiver; `ready` is what you want, a failure shows the other server's error text |
| **aligned** | the measured delay between the two streams once they are locked together, or `searching` |
| **corr** | how strongly the two streams agree, meaningful once aligned |
| **remote audio** | audio arriving from the second receiver; `none` in amber means nothing is decoded |
| **SNR local / remote** | the two signal-to-noise figures being compared |
| **switches** | how many times it has changed site |

Alignment takes about 15 seconds and is normal: the two streams are matched by their audio envelopes, and a second measurement must agree with the first before the result is trusted. It needs a signal at both ends; under about 10 dB SNR at one site it stays at `searching`, and a band with only noise never aligns.

**Remote SNR trim.** This slider biases the choice between the two sites; it changes nothing else. Tune both to a steady signal, wait for `aligned`, and watch the two SNR figures for half a minute. **+15** forces the remote site and **−15** your own: listen to each, because this is the only way to hear one site alone. If the remote reads, say, 5 dB lower but sounds just as good, set **+5**. Constant switching means the trim is too close to a tie. Start at 0 for another PhantomSDR-Plus and a little above 0 for a KiwiSDR or UberSDR; if you need more than about ±8 dB, one receiver really is worse for that path.

**Saved receivers.** Every address you use is remembered in your own browser, in a list for each receiver type; the **☰** button opens it. Entries can be named, reordered and removed; **export** and **import** save the lists as a file, and **QR** shows them as a code that a phone's camera can carry to the **Div** tab of `/mobile`.

**When it does not work.** If `link` never leaves *connecting*, the address or port is wrong (an UberSDR uses its normal web port). Text after an error comes from the other receiver: a full server, a refused session, or one that accepts no outside clients; some KiwiSDRs need a password. If audio arrives but never aligns, the two receivers are not hearing the same thing: try a strong broadcast station. Diversity is not coherent (no phasing or nulling), works with two receivers only, and in a stereo mode such as C-QUAM the sound passes through untouched.

Full chapter: [Receive Diversity](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RECEIVE_DIVERSITY.md)

### KiwiSDR software

With `[kiwi_emulation] enabled = true` in the receiver's configuration, software written for KiwiSDR — AetherSDR, kiwiclient, kiwirecorder and others — connects directly to the station, on the same port, with real retuning, waterfall, S-meter and IQ. It is off until you switch it on.

Point the client at the same address and port the listeners use, with no path. For example, with kiwirecorder:

```bash
python3 kiwirecorder.py -s your.receiver.example -p 9000 -f 7100 -m lsb --tlimit=30
python3 kiwirecorder.py -s your.receiver.example -p 9000 -f 6030 -m iq --tlimit=30
```

A Kiwi client sounds thinner than the web page, because the page rebuilds the sound in the browser (bass, presence, compressor and the volume slider). `audio_gain = 55.0` under `[kiwi_emulation]` closes the gap for Kiwi clients only; start at 55 to 60 dB and choose by ear. The Kiwi S-meter reproduces the page's own meter stage by stage, so a client and the page show the same signal at the same strength.

Full chapter: [KiwiSDR Client Emulation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/Aether_config.md)

### Rig control

Keep your own transceiver and a receiver on the same frequency, mode and filter width: turn the rig's dial and the waterfall follows; click a signal and the rig tunes there; the receiver can mute while you transmit. It moves only your own listening session. Three ways:

- **Desktop PhantomSDR+**, the desktop application for Linux and Windows, with its **Rig** menu: built-in support for Icom, Yaesu, Kenwood, Elecraft, FlexRadio and QRP Labs rigs, more than 300 rigs through Hamlib, rigctld or flrig, and Icom LAN/WiFi. Version 7.0 also controls 24 older Icom, Kenwood and Yaesu rigs through a CI-V or CAT cable, and shows the rig's own waterfall and S-meter where the rig sends them.
- The **TCI-CAT** button on the receiver page: **TCI** for ExpertSDR, AetherSDR, Thetis or any Hamlib rig through the included bridge, or **Direct USB** straight to the rig over its USB cable (Chrome, Edge, Opera or Firefox 151+, on an https:// page), with **CAT Sync**, **Split** and **Mute on TX**.
- The **CATsync Tool**, a separate Windows program that syncs frequency and mode.

On the receiver page, **Direct USB** can also switch the rig on and off, and with an Icom that sends its scope (the IC-7300 and others) a **Rig scope** switch shows that scope as a waterfall strip under the receiver's, on the same frequencies. **Split** leaves the rig where it is while you tune the page, and **Mute on TX** silences the page while you transmit. Filter width and mute on transmit work on KiwiSDR, WebSDR and UberSDR receivers too, and on any PhantomSDR-Plus receiver from version 4.1.0; on an older PhantomSDR-Plus frequency and mode still follow, the filter does not.

### Direct USB in detail

**Direct USB** talks to the transceiver over its USB cable through the browser's Web Serial; nothing else runs on your computer. It needs Chrome, Edge, Opera or Firefox 151 or newer on a desktop computer (Safari and phone browsers have no Web Serial), and an `https://` page, or `http://localhost` on the station computer; on a plain `http://` address the button is greyed out with the reason. On Linux your user must be in the `dialout` group.

1. Open **TCI-CAT** and choose **Connection: Direct USB**.
2. Choose the **Rig** (54 models by maker, or *Other CI-V rig* / *Other Kenwood-compatible rig*). Its usual **Baud** and, on an Icom, its **CI-V** address (`94` for the IC-7300) are filled in; match them to the rig's own menu.
3. Click **Choose port…** and pick the rig's port; the browser remembers it for this receiver.
4. Switch **CAT Sync** on: the port opens and the page goes to the rig's frequency, mode and filter.

| What | How it follows |
|---|---|
| Rig → page: frequency | only the dial moves; zoom and brightness stay, and the waterfall scrolls only when the frequency is off screen |
| Rig → page: mode and filter | USB, LSB, CW, AM, FM (data modes as USB or LSB); the passband takes the rig's filter width. A running decoder keeps its own |
| Page → rig | typing a frequency, a bookmark, a click on the waterfall, a passband drag and every mode change move the rig; on an Icom the nearest of FIL1/FIL2/FIL3 is selected, the rig's own widths are never changed |
| Not handled | VFO B, RIT/XIT and transverter offsets; **Split** only stops the page moving the rig |

**DTR** and **RTS** stay off: on many CAT cables they key the transmitter or reset the rig. The port opens by itself only while CAT Sync is on, so opening the window never takes the rig away from WSJT-X or a logger; **Disconnect** frees it for them. Pulling the cable shows *Link lost*, and plugging it back reconnects. With an IC-705 or IC-905 choose *Serial Port A (CI-V)*, with an IC-7610 or IC-9700 the *Enhanced* port; if the chosen port does not answer, the page tries the other one. On Windows the page does not open an IC-705, because Icom's driver freezes the browser; use TCI with the Hamlib bridge or Desktop PhantomSDR+ there. Yaesu rigs and Icoms that send no scope show a **Rig S-meter** bar instead of the scope strip.

| Message | What to do |
|---|---|
| *Could not open the port* | close the other program that holds it; on Linux `sudo usermod -aG dialout $USER`, then log out and in |
| *The rig did not answer at any usual speed* | the rig is off, or **CI-V** or the rig type is wrong; **⏻ Power on** if it is off |
| *The rig answers only at 19200 baud* | set the rig's CI-V USB Baud Rate to 115200, so that its scope runs at full speed |
| The dial jumps back and forth | another program (Desktop PhantomSDR+, a logger) also syncs the rig; use one at a time |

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

**What a refused listener sees.** A dropped audio connection ends the session; nothing reconnects by itself, by design. A listener refused by a limit (close code 4003) sees *This receiver refused the connection*, the reason, and the note that everyone sharing an internet connection counts as one address. A kick (close code 4001) simply ends the session without a message: it is the sysop ending a session, not a punishment, and a reload brings the listener back. A **ban** is the same kick with an 8, 16 or 24-hour refusal attached.

**Seeing it work.** `grep Refused spectrumserver.log` lists the refused addresses, at most one line per address every five seconds, so a flood cannot fill the disk. `sudo ./setup-firewall.sh --status` shows the kernel layer's rules, and each rule's `counter packets` is the number it has actually dropped; all zeros means nothing was blocked.

**Choosing the numbers.** Remember that a club, a school, an office or a mobile network appears as one address, and everyone behind it shares one allowance. If a listener reports being unable to connect, check `grep Refused` first.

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

**How it decides.** The guard trusts only real CPU sensors (`coretemp` on Intel, `k10temp` or `zenpower` on AMD, `cpu_thermal` on a Raspberry Pi). Each threshold is set below the critical temperature your own CPU publishes:

| Your CPU reports | warn (−12 °C) | throttle (−8 °C) | stop (−5 °C) | resume (−25 °C) |
|---|---|---|---|---|
| Intel, critical 100 °C | 88 | 92 | 95 | 75 |
| AMD Ryzen, critical 95 °C | 83 | 87 | 90 | 70 |
| Raspberry Pi, critical 85 °C | 73 | 77 | 80 | 60 |

Nothing happens on a single hot reading: warn and throttle must hold for 30 seconds, stop for 60 seconds, and a restart waits for 5 minutes below the resume temperature.

**Testing it.** Do not wait for a heatwave to learn whether your stop script works. In **Settings → THERMAL GUARD → TEST TEMPERATURE**, enter a value above your stop threshold (for example 97 on an Intel), save, and watch the Dashboard's thermal card and the CRASH tab. In `log` mode this shows the whole ladder with nothing at risk; in `stop+restart` mode the server really stops and comes back about five minutes after you clear the field, so do it when nobody is listening. **Clear the field afterwards**, or the guard keeps reading your number instead of the sensor.

**Finding out afterwards.** The guard acts without asking, which is the point on an unattended station. Every action is written to `crash.log` (the CRASH tab); the Dashboard card shows the temperature, stage and stops in the last hour, the Graphs page the shape of the event, and an alert can tell you at once. `grep THERMAL crash.log` when you log in: empty means there is nothing to know.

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

### More for listeners

| Problem | Try |
|---|---|
| **AI** pulses and nothing changes | It is loading its module (about 1.3 MB) the first time; wait a few seconds. |
| Speech sounds "watery" with AI | Lower the AI slider; on very weak stations a lower strength keeps the speech natural. |
| The start of words is cut in FM | Lower the SQ threshold, or switch SQ off while you listen to a weak station. |
| The **3D** button or the propagation globe is missing | Your browser has no WebGL2; update it, or switch on hardware acceleration. |
| There is no **IQ** button | The station has switched IQ off for listeners. |
| IQ stays at 12 kHz | Every place for the wider IQ is taken; the page asks again every 30 seconds. |
| The **QUAM** label does not turn green | The station is plain AM, or the signal is fading or shared with another station; stereo starts about 2 seconds after tuning in. |
| RTTY text is garbled | Try **Invert mark / space**; amateur RTTY and Maritime FSK leave it unchecked, Weather and Naval RTTY need it checked. |
| No activity markers | Switch them on in the spectrum's corner and zoom to 3.5 MHz or less; an older station has no markers. |
| Digital voice is silent | See *When digital voice stays silent* in chapter 11. |
| FT8, FT4 or WSPR decode nothing | Synchronise your computer's clock with internet time. |

### More for sysops

| Problem | Check |
|---|---|
| Fedora or openSUSE: the panel or proxy does not start at boot | SELinux forbids systemd to open logs in your home folder: `./setup_admin.sh --selinux`, then restart both services. |
| Fedora or openSUSE: nobody outside can connect | firewalld drops the public port: `./setup_admin.sh --firewall`. |
| The panel stays *activating*, the log says *address already in use* | A copy started by hand holds the port: `./manage_admin.sh stop`, then `sudo systemctl restart phantomsdr-admin phantomsdr-proxy`. |
| The waterfall is blank through the proxy | `sdr_host` in `admin_config.json` must be `127.0.0.1`; restart the panel after changing it. |
| **Kick** says *no connections* | `sudo setcap cap_net_admin+ep $(which ss)` |
| The status always shows OFFLINE | Settings → SDR Process Name must match the name `ps` shows. |
| Spot reporting does not start | Read `autorun.log`: usually the missing `autorun/node_modules` link (`ln -sfn ../frontend/node_modules autorun/node_modules`) or a missing `taskset` (package util-linux). |
| Spot reporting runs but decodes nothing (`504`, `tap closed 1006`) | The audio tap cannot reach the receiver; pin it in `autorun.json` with `"server": { "host": "127.0.0.1", "port": <your port> }`, then Stop and Start. |
| Telegram test: *Forbidden* | Open your bot and press **Start** first; use your own Id from @userinfobot, not the bot's. |
| E-mail test: *Sender address rejected* | Put a full address in **FROM**, or make **USER** a full address. |
| No alert when a receiver stopped | It takes about a minute (two checks), an alert repeats at most every 5 minutes, and the event's box must be ticked. |
| RADE lamp red for every listener | `ps aux | grep rade_helper`; start the receiver again with its start script, which also starts the helper; System Health shows whether V1 and V2 are ready. |
| `lpcnet_demo: No such file or directory` | The RADE V1 build did not finish: run `./install_rade.sh` again. |
| A new theme does not show in the panel | Restart the panel, then reload the page with **Ctrl+F5**. |
| The Visitors page is empty | It reads `logs/users_*.jsonl`; check that those files exist for the chosen days. |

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
