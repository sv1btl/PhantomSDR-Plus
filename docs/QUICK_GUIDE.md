# PhantomSDR-Plus — Quick Guide

This guide keeps the most important information in one short document: how to install and run a station, how to use the admin panel, and how to listen with the receiver page. Every topic ends with a link to its full chapter on GitHub, where all the details are.

The examples use the ports that `install.sh` suggests: **9000** for the public page, **9001** for the main receiver, **9010** for the admin panel. Your station may use others.

## 1. What PhantomSDR-Plus is

PhantomSDR-Plus turns a computer with an SDR receiver into a public **WebSDR**: many listeners, each in their own browser, tune the same receiver independently, with a live waterfall, audio in every common mode and more than twenty decoders running in the page.

### Supported receivers

| Receiver | Typical use |
|---|---|
| RX-888 MkII | HF 0–30 MHz, the whole band at once |
| RTL-SDR (also Blog V4) | VHF/UHF, for example 2 m or the FM band |
| SDRplay RSP1A | HF or VHF |
| Airspy HF+ | HF and parts of VHF |
| HackRF One | wideband |
| RigExpert Fobos | HF or VHF |

One computer can run several receivers, each with a button in the page header, and two computers can share one public address.

### What you need

- A 64-bit Linux computer: Ubuntu 22.04 / 24.04 / 26.04, Debian 12 / 13, Fedora, Arch or openSUSE Tumbleweed.
- At least a dual-core CPU and 4 GB of RAM; a quad-core or better, 8 GB and a graphics card with OpenCL are recommended. HF 0–30 MHz with an RX-888 is the heaviest case.
- A good internet connection: every listener receives a continuous stream of audio and waterfall.
- For https://, a DNS name (a free dynamic-DNS name is fine).

Full chapter: [Installation Guide — System Requirements](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/INSTALLATION.md#system-requirements)

## 2. Installing

### Run the installer

```bash
cd ~
git clone https://github.com/sv1btl/PhantomSDR-Plus
cd PhantomSDR-Plus
bash install.sh
```

Use the script that matches your system; they do the same work:

| System | Script |
|---|---|
| Ubuntu, Debian | `install.sh` |
| Fedora | `install_fedora.sh` |
| Arch | `install_arch.sh` |
| openSUSE Tumbleweed | `install_opensuse.sh` |

The installer first asks a few questions, then asks for the sudo password once, and then works on its own: about twenty minutes to over an hour, depending on the computer and on whether RADE is installed. At the end it starts the receiver and shows the address listeners use. Every run writes a report, `install.txt`, with the result of each step.

> **Already running PhantomSDR-Plus?** Do not install it again — update it (chapter 6).

### The station questions

| # | Asked |
|---|---|
| 1 | Which receiver — the one plugged in is recognised and suggested |
| 2 | What to receive — ready choices, or your own centre frequency and sample rate |
| 3 | Your station — callsign, name, e-mail, locator, city, antenna |
| 4 | Internet — your public address or DNS name, directory listings, https |
| 5 | Ports and extras — admin panel, FreeDV RADE, DRM, statistics, WebSDR relay, start at boot |

The answers are saved in `station.conf`. To change them later, run the same questions again; ENTER keeps each answer:

```bash
bash configure-station.sh          # ask again
bash configure-station.sh --show   # print the current answers
```

### One port on the router

Everything listeners use goes through one public port, so only that one is forwarded on your router:

| Port | What | Open on the router |
|---|---|---|
| 9000 | the receiver page (`proxy.py`), with `/admin`, `/rade`, `/drm`, `/stats`, `/relay` | **yes, only this one** |
| 9001 | the receiver (spectrumserver) | no |
| 9010 | admin panel | no |
| 9011 | statistics | no |
| 9012 | FreeDV RADE decoder | no |
| 9013 | WebSDR diversity relay | no |
| 9015 | DRM decoder | no |

For https:// you also forward ports 443 and 80 (chapter 5).

### Extras the installer offers

- **FreeDV RADE** digital voice decoding (`install_rade.sh`, also runnable later).
- **DRM** shortwave digital radio decoding.
- **Autorun spot reporter**: FT8/FT4/WSPR decoding in the background, reporting to PSK Reporter and WSPRnet.
- **Statistics server** and **WebSDR relay** (for receive diversity with WebSDRs).
- **Start at boot.**

Full chapter: [Installation Guide](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/INSTALLATION.md)

## 3. Running the station

### Start and stop

Each receiver has a start script, named after the receiver:

```bash
./start-rx888mk2.sh     # or start-rtl.sh, start-rsp1a.sh, start-airspyhf.sh, …
./stop-websdr.sh        # stops any receiver
```

The start script runs the receiver in the background under a watchdog that restarts it if it stops, so **Ctrl+C does not stop it** — use `./stop-websdr.sh`. Progress is written to `logwebsdr.txt`:

```bash
tail -f logwebsdr.txt
```

Look for `Server started normally`. Then open `http://localhost:9000` on the station, or `http://YOUR_SERVER_IP:9000` from another device of your network.

### Start at boot

```bash
bash setup-autostart.sh            # the start script from station.conf
bash setup-autostart.sh --remove   # stop starting at boot
```

The receiver then starts at boot without anyone logged in, and stops cleanly at shutdown.

### Rebuilding

After changing the source or the page, rebuild with:

```bash
./recompile.sh --both       # or --backend / --frontend
```

Full chapter: [Installation Guide — Testing and Verification](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/INSTALLATION.md#testing-and-verification)

## 4. The admin panel

### Opening it

The installer sets the panel up when you answer yes; otherwise run `./setup_admin.sh`. Open:

```
http://YOUR_SERVER_IP:9000/admin
```

The first password is **`admin`**. On the first login a one-step wizard asks for a new password — change it at once. The panel and the proxy run as the systemd services `phantomsdr-admin` and `phantomsdr-proxy`:

```bash
sudo systemctl restart phantomsdr-admin
```

### The pages

| Page | What it does |
|---|---|
| **Dashboard** | Server status, CPU and memory, recent log, a terminal; **System Health** (every receiver on air or off, disk space, last crash); **UPDATES** (update PhantomSDR-Plus and RADE, or go back to the previous version); the DRM and receive-diversity cards |
| **Users** | Every listener: name or callsign, location, address, frequency, mode, decoder, time connected, map. **⚡ Kick** disconnects; **⛔ Ban ▾** for 8, 16 or 24 hours, or a whole network (AS number or provider name); **Time Limiter** |
| **Receivers** | Every receiver, what it covers, its gain and whether it is on air; change settings, start, stop, rename, delete, add a new one |
| **Markers** | Your own frequency markers, the HFCC and EiBi broadcast lists, a blacklist |
| **Chat** | The chat log; delete single messages or clear it |
| **Waterfall Message** | A text for one receiver or all: a banner, a ticker, or written into the waterfall |
| **Spot Reporting** | The autorun FT8/FT4/JS8/WSPR decoder: bands, modes, hours, reporting |
| **Graphs** | CPU frequency, load, temperature and listeners over up to 24 hours |
| **Visitors** | Private visitor statistics for 1 to 31 days |
| **Settings** | Password, folders, ports, start/stop buttons, the **HTTPS** card, **Thermal Guard**, **Alerts** (e-mail and/or Telegram when a receiver goes off air or restarts, the CPU overheats, or a crash is logged) and **Backup & restore** of the station settings |
| **Site Info**, **Config**, **Logs** | The station's name, location and description; edit the configuration files; read any log |

A **THEME** button in the top bar changes the look. The panel works on a phone too.

### Time Limiter

On the **Users** page, the **TIME LIMITER** card disconnects listeners who have stopped using the page: **Off** (default), 15, 30, 60 or 120 minutes. Using the page means a click, a key, a touch, the wheel or a CAT knob; listening alone or a decoder running on its own does not count. The listener is warned a minute before (*"Are you still there?"* with **I'm here**), and afterwards can press **Connect again** — nobody is banned. Listeners on the station computer or its local network are never disconnected.

Full chapter: [Admin Panel Setup](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/ADMIN_PANEL_SETUP.md)

## 5. More receivers, two computers, https

### A second receiver on the same computer

```bash
./add-receiver.sh
```

It asks which receiver and what it should cover, installs its driver, writes its settings, adds it to `receivers.toml` and starts it. The admin panel's **Receivers** page has the same as **➕ ADD NEW RECEIVER**. Listeners then see a button per receiver in the page header; switching happens without reloading the page, and **Show All** shows the other receivers' waterfalls under one's own.

Full chapter: [Several Receivers](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/MULTI_RECEIVER.md)

### Two computers behind one address

A receiver on a second computer of the same network can share the public address: the public computer's `proxy.py` passes each listener to the receiver they chose. In short:

- On the second computer, in its receiver's `config-….toml` under `[server]`, set `port=9001`, `host="0.0.0.0"` and `trusted_proxy="<public computer's local address>"`.
- On the public computer, add a block with `host = "<second computer's address>"` to `receivers.toml`, then `sudo systemctl restart phantomsdr-proxy`.
- Forward only the public computer's port on the router.

With `trusted_proxy` the second receiver sees each visitor's own address and location, and the public computer's admin panel lists, kicks, bans and time-limits the listeners of both. Install the same PhantomSDR-Plus version on both computers.

Full chapter: [Two Computers, One Address](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/TWO_COMPUTERS.md)

### https://

With https:// the browser shows the padlock and gives the page its better audio path. You need a DNS name and ports 443 and 80 forwarded to the station, besides 9000. Choose https among the station questions, or on a running station:

```bash
bash setup-https.sh
bash setup-https.sh --status
```

It installs Caddy, which gets a free Let's Encrypt certificate and renews it by itself. The http address keeps working.

Full chapter: [Secure Access (HTTPS)](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/HTTPS.md)

## 6. Keeping the station up to date

### From the admin panel

The Dashboard's **UPDATES** card shows whether GitHub has a newer version and updates with one button; it shows the log and can go back to the previous version. The RADE V2 decoder is updated there too.

### From the command line

```bash
cd ~/PhantomSDR-Plus
bash update.sh
```

It shows what would change and asks **Update these files now?** (ENTER means no). Answer `y` and it stops the station's services, keeps a copy of every file it replaces in `update-backups/`, writes the new files, rebuilds what changed and starts everything again.

- **Your own files are never touched**: `station.conf`, the receivers' `config-….toml`, markers, `admin_config.json`, the site information, the frequency list, the chat history, the logs.
- A file you edited yourself (a start script, for example) is asked about: keep yours, take the new one, or keep both.
- **Undo** the last update: `./update.sh --restore LAST`.
- An old installation without `update.sh` fetches it once:

```bash
curl -fLO https://raw.githubusercontent.com/sv1btl/PhantomSDR-Plus/main/update.sh
```

The RADE decoders are updated with `./install_rade.sh` (or `./update_rade.sh` for V2 only).

Full chapter: [Installation Guide — Updating PhantomSDR-Plus](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/INSTALLATION.md#updating-phantomsdr-plus)

## 7. Listening — the receiver page

### First steps

Open the station's address in a browser, press the start button, and **click a signal** on the waterfall: the receiver tunes there and the audio starts. Type a frequency in the frequency box, or use the band buttons.

### Tuning

- **Click** on the waterfall to tune; **drag** to move the view.
- **Mouse wheel** over the waterfall zooms; with **Ctrl** or **Shift** it tunes instead.
- **Arrow keys** tune from anywhere: Up/Down ±10 Hz, Left/Right ±100 Hz; with **Shift** ±1 kHz / ±10 kHz, with **Ctrl** ±100 kHz / ±500 kHz.
- On the frequency display, scroll or click on a digit to change it.
- **Escape** closes the open pop-up window.

### Modes

| Mode | For |
|---|---|
| **AM**, **QUAM** | broadcast AM; QUAM plays C-QUAM AM stereo |
| **USB**, **LSB** | amateur voice (USB above 10 MHz, LSB below) and digital modes (USB) |
| **CW**, **CW-L** | Morse code |
| **FM**, **WBFM** | narrow FM (VHF voice); wideband FM broadcast |
| **IQ** | the raw signal, for decoding software |
| **RADE**, **DRM** | FreeDV digital voice; Digital Radio Mondiale (chapter 9) |

The passband can be changed by dragging its edges on the waterfall or with the **IF Filters** window.

### Audio controls

- **AGC** — **Auto** (default), **Fast**, **Medium** or **Slow**: how fast the level comes back after a signal gets weaker.
- **Noise controls** — **NR** (noise reduction), **NB** (noise blanker, for clicks and pulses), **NS** (background noise suppression), **AN** (auto notch, for carriers), **SQL** (auto squelch) and **AI** (AI noise reduction). They can be combined, and they never affect the decoders.
- **Buffer** — if the audio breaks up, move the buffer one step higher; on a good connection keep it low for less delay.
- **Mute** and the **volume** slider.

### The display

- **S-meter**, analog or digital, with **Peak** hold.
- **Waterfall** with **Auto Adj.** for the colours, a 3D spectrum view, band-plan overlay, frequency markers (click a marker to tune and, for digital modes, to start its decoder) and activity markers.
- **Signal strength plot** and an audio analyser.

### More on the page

- **Your name or callsign** — shown to other listeners and in the chat.
- **Chat** with the other listeners.
- **Bookmarks** — save frequencies with a name, and share them.
- **Users** — who is listening and where.
- **EiBi schedule** and **Band propagation** — what is on air and which bands are open.
- **Recording** of audio or audio with the waterfall.
- **Light theme** — the sun/moon button switches between a light and a dark page.
- **Receivers** — on a station with several receivers, a button for each.

### On a phone

- **`/mobile`** — a simplified page without a waterfall, about half the data: frequency entry, modes, S-meter, bands, bookmarks, users, chat.
- **The extended view** — the full page in a phone layout, with the waterfall; the tuned frequency stays in the middle.

### Screen readers

The page can be used with a screen reader: shortcuts with **Alt+Shift**, and decoder text and chat are read out.

Full chapter: [User Guide](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/USER_GUIDE.md)

## 8. Decoders

Every decoder runs in the listener's own browser, so each listener can decode a different signal. Start one with its button in the **Decoders** row, or switch **Decoder** to **ON** and choose from the list. Its panel opens below the controls; the button again, or **— Select decoder —**, stops it. Clicking a frequency marker of a digital mode starts its decoder too, and **Decoder ID** can recognise the mode of an unknown signal.

| Decoder | What it decodes | Usual mode |
|---|---|---|
| **FT8**, **FT4**, **FT2** | weak-signal amateur digital modes | USB |
| **JS8** | JS8Call keyboard messages | USB |
| **WSPR** | weak-signal propagation beacons | USB |
| **CW** | Morse code, with a **CW Browser** that decodes every signal at once | CW |
| **QRSS** | very slow CW beacons, as a picture | USB |
| **FLDIGI** | RTTY, PSK31/63/125, Olivia, Contestia, MFSK, DominoEX, THOR, THROB, Hellschreiber, MT63, FST4W, MSK144, ALE 2G, Packet and APRS | USB (Packet 1200 Bd: FM) |
| **SSTV** | slow-scan television pictures | USB |
| **HF FAX** | weather fax charts | USB |
| **NAVTEX** | maritime safety messages | USB |
| **SERVICES** | HFDL aircraft messages, maritime and weather RTTY, DSC, time signals, selcall, utility modes | USB |
| **DRM** | digital broadcasting (decoded on the server) | DRM |
| **RADE** | FreeDV digital voice (decoded on the server) | USB |

Tips:

- Tune to the dial frequency the decoder panel suggests, in the mode shown; most digital modes use USB.
- While a decoder is open the AGC is held on Slow, and the noise controls do not reach it, so set them by ear freely.
- FT8, FT4, JS8 and WSPR spots can be reported to PSK Reporter and WSPRnet with the station's own callsign by the autorun spot reporter (chapter 4, Spot Reporting).

Full chapter: [Decoders](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/DECODERS.md)

## 9. RADE and DRM

### FreeDV RADE

**RADE** is FreeDV's digital voice mode: clear speech from weak HF signals in about 1.5 kHz. Both versions are decoded on the station's server by a small helper, installed with `install_rade.sh` (the installer offers it):

- **RADE-v2U** — RADE V2, the mode of FreeDV 3.0 and later, always USB.
- **RADE-v1U** / **RADE-v1L** — RADE V1, on USB or LSB.

Press the button, tune to the station on its USB dial frequency, and the panel shows when the decoder is in sync and the signal-to-noise ratio. For V2, a **Tune up / Tune down** hint appears when the dial is off by about 62 Hz. Clicking a station in the **FreeDV Reporter** list tunes there and chooses the right RADE version by itself. Update the decoders with `./install_rade.sh`, or from the admin Dashboard.

Full chapter: [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RADE_README.md)

### DRM

**DRM** (Digital Radio Mondiale) is digital broadcasting on shortwave and medium wave. Press **DRM**, pick a broadcast and click **⇒ Tune**, or tune to the centre of a DRM channel; once **Audio** is green, sound comes out. DRM is decoded on the server; the sysop sets how many DRM listeners at once on the admin Dashboard.

Full chapter: [Decoders — DRM](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/DECODERS.md#13-drm)

## 10. Receive diversity, KiwiSDR software, rig control

### Receive diversity

Combine the receiver with a second receiver somewhere else — another PhantomSDR-Plus, a KiwiSDR, an UberSDR or a WebSDR — and always hear the site with the better signal. When one fades, the other usually has not. Everything runs in the listener's browser; only a WebSDR partner needs the WebSDR relay on the station.

Full chapter: [Receive Diversity](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RECEIVE_DIVERSITY.md)

### KiwiSDR software

With `[kiwi_emulation]` enabled in the receiver's config, software written for a KiwiSDR — AetherSDR, kiwiclient and others — connects to the station directly, on the same port. It is off until you enable it.

Full chapter: [KiwiSDR Client Emulation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/Aether_config.md)

### Rig control

Keep your own transceiver and a receiver on the same frequency, mode and filter: turn the rig's dial and the waterfall follows, click a signal and the rig tunes to it, and the receiver can go quiet while you transmit. It only ever moves your own listening session. Three ways:

- **Desktop PhantomSDR+**, the desktop application, with its **Rig** menu (Linux and Windows).
- The **TCI-CAT** button on the receiver page, for ExpertSDR, AetherSDR, Thetis, or any Hamlib rig through a small bridge.
- The **CATsync Tool**, a separate Windows program.

Full chapter: [Rig Control](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RIG_CONTROL.md)

## 11. Protecting the station

### Connection limits

A public receiver can be flooded by one address opening many sessions. The receiver's config has per-address limits under `[limits]`: `per_ip` (listeners per address), `per_ip_sockets` and `per_ip_rate`. A refused listener sees why, and the page does not retry by itself. The admin panel's bans and network bans add to them.

Full chapter: [Connection Limits](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/CONNECTION_LIMITS.md)

### Thermal guard

A WebSDR keeps the CPU busy all day. The thermal guard stops the server if the CPU overheats and starts it again once it has cooled down, with limits taken from your own CPU. It ships in log-only mode: nothing is protected until you choose a mode — admin panel → **Settings** → **THERMAL GUARD** → **MODE** → `stop+restart`.

Full chapter: [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/THERMAL_GUARD.md)

### Statistics

The optional statistics server collects listener statistics for the public **Statistics** page; the admin panel's **Visitors** page keeps private statistics for the sysop.

Full chapter: [Statistics Server](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/README.md)

## 12. Troubleshooting

### For listeners

| Problem | Try |
|---|---|
| No sound | Press the start button; check that the browser tab and the computer are not muted; click a strong signal; try another mode; reload the page (F5). |
| Distorted sound | Lower the volume, use the right mode (AM signal in AM), narrow the filter. |
| Sound breaks up or lags | Move the buffer one step higher; prefer Wi-Fi or cable to mobile data; close other tabs. |
| Waterfall stops | Check the connection, close other tabs, reload the page. |
| *Disconnected … without activity* | The station's Time Limiter; press **Connect again**. |

### For sysops

| Problem | Check |
|---|---|
| The installer failed | Read `install.txt`: it shows which step failed and why. Re-run the installer after fixing it. |
| The receiver does not start | `tail -f logwebsdr.txt`; is the receiver plugged in? Run `./stop-websdr.sh`, then the start script again. |
| The device is not found | Unplug and plug it in again; log out and back in after the installation (group rights). For an RTL-SDR, the DVB-T kernel driver must not hold it. |
| No page from other computers | The firewall, and the forwarding of the public port (9000) on the router. |
| Port already in use | Another program, or a second copy of the receiver: `./stop-websdr.sh`, then start again. |
| The admin panel does not open | `sudo systemctl status phantomsdr-admin phantomsdr-proxy`; restart them. |
| https does not work | `bash setup-https.sh --status`; ports 443 and 80 forwarded, the DNS name pointing at your address. |
| After an update something is wrong | `./update.sh --restore LAST`, or **back to previous** on the Dashboard. |

Full chapters: [Installation Guide — Troubleshooting](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/INSTALLATION.md#troubleshooting), [User Guide — Troubleshooting](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/USER_GUIDE.md#troubleshooting)

## 13. Where to read more

The complete documentation is on GitHub, in seven languages: <https://github.com/sv1btl/PhantomSDR-Plus/tree/main/docs>

| Chapter | About |
|---|---|
| [Installation Guide](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/INSTALLATION.md) | requirements, installers, configuration, receivers, updating, troubleshooting |
| [Admin Panel Setup](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/ADMIN_PANEL_SETUP.md) | every page of the admin panel |
| [User Guide](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/USER_GUIDE.md) | every control of the receiver page |
| [Decoders](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/DECODERS.md) | each decoder, its frequencies and settings |
| [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RADE_README.md) | FreeDV RADE V1 and V2 |
| [Several Receivers](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/MULTI_RECEIVER.md), [Two Computers](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/TWO_COMPUTERS.md), [HTTPS](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/HTTPS.md) | larger stations and secure access |
| [Receive Diversity](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RECEIVE_DIVERSITY.md), [Rig Control](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/RIG_CONTROL.md), [KiwiSDR Client Emulation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/Aether_config.md) | listening with two receivers, with your own rig, with KiwiSDR software |
| [Connection Limits](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/CONNECTION_LIMITS.md), [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/THERMAL_GUARD.md), [Statistics Server](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/README.md) | protecting and watching the station |
| [Appendix](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/Appendix.md) | every command in one table |
