# PhantomSDR-Plus — Handbuch

Dieses Handbuch fasst in einem druckbaren Dokument zusammen, was ein Sysop und ein Hörer am meisten brauchen: wie man eine Station installiert, einrichtet und betreibt, wie man das Admin-Panel benutzt, wie man mit der Empfängerseite und ihren Decodern hört und was zu tun ist, wenn etwas nicht klappt. Jedes Thema endet mit einem Link auf das vollständige Kapitel auf GitHub, in dem alle Einzelheiten stehen.

Die Beispiele verwenden die Ports, die `install.sh` vorschlägt: **9000** für die öffentliche Seite, **9001** für den Hauptempfänger, **9002** und höher für weitere Empfänger, **9010** für das Admin-Panel. Ihre Station kann andere verwenden.

## 1. Was PhantomSDR-Plus ist

PhantomSDR-Plus macht aus einem Rechner mit SDR-Empfänger einen öffentlichen **WebSDR**: Viele Hörer, jeder in seinem eigenen Browser, stimmen denselben Empfänger unabhängig voneinander ab, mit live laufendem Wasserfall, Ton in allen üblichen Betriebsarten und mehr als dreißig Decodern direkt in der Seite. Beim Hörer muss nichts installiert werden; ein Browser auf Rechner, Tablet oder Handy genügt.

Die Station läuft unter Linux. Das Empfängerprogramm (`spectrumserver`) nimmt die Abtastwerte vom SDR, berechnet den Wasserfall für alle und demoduliert den Ton für jeden Hörer getrennt. Darum herum liegen ein kleiner Web-Proxy (`proxy.py`), der der ganzen Station einen einzigen öffentlichen Port gibt, ein Admin-Panel für die Fernverwaltung und optionale Helfer für FreeDV RADE, DRM, Statistiken und Spot-Reporting.

### Unterstützte Empfänger

| Empfänger | Typischer Einsatz | Hinweise |
|---|---|---|
| RX-888 MkII | KW 0–30 MHz, das ganze Band auf einmal | Direktabtastung; die schwerste Last für die CPU |
| RTL-SDR (auch Blog V4) | VHF/UHF, zum Beispiel 2 m oder das UKW-Band | etwa 2–3 MHz breit |
| SDRplay RSP1A | KW oder VHF | über SoapySDR |
| Airspy HF+ | KW und Teile von VHF | über SoapySDR |
| HackRF One | breitbandig | |
| RigExpert Fobos | KW (Direktabtastung) oder VHF/UHF | über SoapySDR |

Ein Rechner kann mehrere Empfänger betreiben, jeder mit einer eigenen Schaltfläche im Seitenkopf, und zwei Rechner können sich eine öffentliche Adresse teilen (Kapitel 7).

### Was Sie brauchen

| | Minimum | Empfohlen |
|---|---|---|
| Betriebssystem | 64-Bit Ubuntu 22.04 / 24.04 / 26.04, Debian 12 / 13, Fedora, Arch oder openSUSE Tumbleweed | Ubuntu 24.04 LTS |
| CPU | Zweikern, 2 GHz oder mehr | Vierkern oder besser (Ryzen 5 2600, Intel i5-6500T oder besser) |
| Arbeitsspeicher | 4 GB | 8 GB oder mehr |
| Festplatte | 10 GB frei | 20 GB oder mehr auf einer SSD |
| Grafik | — | AMD- oder NVIDIA-Karte mit OpenCL, die der CPU die FFT abnimmt |
| Netzwerk | 100 Mbit/s | 1 Gbit/s |

Jeder Hörer erhält einen fortlaufenden Strom aus Ton und Wasserfall; die Upload-Geschwindigkeit Ihres Internetanschlusses bestimmt also, wie viele Hörer die Station tragen kann. Für https:// brauchen Sie außerdem einen DNS-Namen; ein kostenloser Dynamic-DNS-Name genügt.

Vollständiges Kapitel: [Installationsanleitung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/INSTALLATION.md)

## 2. Installation

### Den Installer starten

```bash
cd ~
git clone https://github.com/sv1btl/PhantomSDR-Plus
cd PhantomSDR-Plus
bash install.sh
```

Nehmen Sie das Skript für Ihr System; alle erledigen dieselbe Arbeit und sehen gleich aus:

| System | Skript |
|---|---|
| Ubuntu, Debian | `install.sh` |
| Fedora | `install_fedora.sh` |
| Arch | `install_arch.sh` |
| openSUSE Tumbleweed | `install_opensuse.sh` |

Von Hand muss nichts vorbereitet werden: keine Abhängigkeitsliste, kein Node.js, keine OpenCL-Pakete. Der Installer stellt zuerst seine Fragen, fragt dann einmal nach dem sudo-Passwort und arbeitet allein weiter: von etwa zwanzig Minuten bis weit über eine Stunde, je nach Rechner und je nachdem, ob RADE installiert wird (dessen Download ist der lange Teil). Am Ende startet er den Empfänger und zeigt die Adresse, die Hörer verwenden. Jeder Lauf schreibt einen Bericht, `install.txt`, mit dem Ergebnis jedes Schritts.

> **Läuft PhantomSDR-Plus schon?** Nicht neu installieren — aktualisieren (Kapitel 8). Starten Sie den Installer trotzdem, bietet er zuerst an, die laufende Station anzuhalten.

### Die Stationsfragen

Der Installer beginnt mit `configure-station.sh`, das fünf Gruppen von Fragen stellt. ENTER übernimmt den Wert in eckigen Klammern.

| # | Gefragt | Hinweise |
|---|---|---|
| 1 | Welcher Empfänger | Der angeschlossene wird erkannt und vorgeschlagen. Bei einem RTL-SDR wird auch gefragt, ob es ein Blog V4 ist. |
| 2 | Was empfangen werden soll | Fertige Vorgaben je Empfänger (zum Beispiel *HF 0–30 MHz* für den RX888, *2 m* für einen RTL-SDR) oder eigene Mittenfrequenz und Abtastrate. |
| 3 | Ihre Station | Rufzeichen, Name, E-Mail, QTH-Locator, Ort und Land, Antenne, Rechner, ITU-Region (aus dem Locator vorgeschlagen). |
| 4 | Internet | Ihre öffentliche Adresse (IP oder DNS-Name), ob der Empfänger auf sdr-list.xyz und auf der Karte von websdr.org erscheinen soll und ob er auch über https:// erreichbar sein soll. Hier einen Namen oder eine IP eingeben, keinen Port. |
| 5 | Ports und Extras | Admin-Panel, FreeDV RADE, DRM, Statistik, WebSDR-Relay, Start beim Hochfahren — und der öffentliche Port. |

Die Antworten werden in `station.conf` gespeichert, und daraus schreibt der Assistent alles, was zusammenpassen muss: die `config-<empfänger>.toml` des Empfängers, `frontend/site_information.json` und die Einstellungen des Relays. Die Startskripte lesen Frequenz und Abtastrate selbst aus `station.conf` und müssen nie bearbeitet werden. Um später etwas zu ändern, dieselben Fragen erneut stellen lassen; ENTER behält jede Antwort, und auf einer installierten Station wird die Änderung überall dorthin getragen, wo sie gebraucht wird:

```bash
bash configure-station.sh          # erneut fragen
bash configure-station.sh --show   # die aktuellen Antworten anzeigen
```

### Was der Installer macht

| Schritt | Was passiert |
|---|---|
| 1 | Bietet an, bereits laufende PhantomSDR-Plus-Dienste anzuhalten (nur auf einem Rechner, der sie hat) |
| 2 | Erkennt die Distribution, stellt die Stationsfragen und fragt einmal nach dem sudo-Passwort |
| 3–6 | Installiert alle Build-Abhängigkeiten, mit Node.js 22 über nvm, wenn das des Systems fehlt oder zu alt ist |
| 7 | Baut das Empfängerprogramm (Backend) |
| 8 | Baut den Treiber Ihres Empfängers mit seiner udev-Regel, damit der Server für das Gerät nie sudo braucht |
| 9 | Schreibt die `.toml` des Empfängers und `site_information.json` aus Ihren Antworten |
| 10–11 | Baut die Desktop-Seite und die Seite `/mobile` |
| 12 | Installiert OpenCL für die gefundene Grafikhardware |
| 13 | Installiert das Admin-Panel (oder, ohne es, nur den Proxy auf dem öffentlichen Port) |
| 14–16 | Installiert WebSDR-Relay, FreeDV RADE, DRM und den Statistikserver, wenn gewählt |
| 17–19 | Fügt die KiwiSDR-Client-Emulation hinzu und baut das Backend neu |
| 20 | Wählt den FFT-Beschleuniger — OpenCL nur, wenn ein Gerät wirklich antwortet, sonst die CPU — und richtet Start beim Hochfahren und https:// ein, wenn gewählt |
| 21–22 | Startet den Empfänger und zeigt die Zusammenfassung: die Adresse, den weiterzuleitenden Port und jeden Schritt mit seinem Ergebnis |

### Ein Port am Router

Alles, was Hörer benutzen, läuft über einen öffentlichen Port; nur dieser wird am Router weitergeleitet:

| Port | Was | Am Router öffnen |
|---|---|---|
| 9000 | die Empfängerseite (`proxy.py`), die auch `/admin`, `/rade`, `/drm`, `/stats` und `/relay` trägt | **ja, nur diesen** |
| 9001 | der Hauptempfänger (spectrumserver) | nein |
| 9002+ | weitere Empfänger auf demselben Rechner | nein |
| 9010 | Admin-Panel | nein |
| 9011 | Statistikserver | nein |
| 9012 | FreeDV-RADE-Decoder | nein |
| 9013 | WebSDR-Diversity-Relay | nein |
| 9014 | wo Caddy die https-Besucher an `proxy.py` übergibt | nein |
| 9015 | DRM-Decoder | nein |

Ein schon belegter Port wird für den nächsten freien übersprungen. Der öffentliche Port muss 1024 oder höher sein. Für https:// zusätzlich die Ports 443 und 80 weiterleiten (Kapitel 7).

### Extras, die der Installer anbietet

- **FreeDV RADE** Digitalsprach-Decodierung, V1 und V2 (`install_rade.sh`, auch später ausführbar).
- **DRM** digitaler Kurzwellenrundfunk, auf dem Server decodiert (`setup-drm.sh`).
- **Autorun-Spot-Reporter**: FT8/FT4/JS8/WSPR-Decodierung im Hintergrund mit Meldungen an PSK Reporter und WSPRnet (Kapitel 6).
- **Statistikserver** für die öffentliche Statistikseite und das **WebSDR-Relay** für Receive Diversity mit WebSDRs.
- **Start beim Hochfahren** und **https://** mit kostenlosem Zertifikat.

### Was der Rechner braucht

| | Minimum | Empfohlen | Für ein RX888 auf 0–30 MHz mit vielen Hörern |
|---|---|---|---|
| CPU | zwei Kerne, 2 GHz | vier Kerne (Ryzen 5 2600, Intel i5-6500T oder besser) | sechs Kerne oder mehr |
| Speicher | 4 GB | 8 GB | 16 GB |
| Festplatte | 10 GB frei | 20 GB auf einer SSD | eine NVMe-SSD |
| Grafik | — | AMD oder NVIDIA mit OpenCL | eine eigene GPU mit OpenCL oder CUDA |
| Netzwerk | 100 Mbit/s | 1 Gbit/s | 1 Gbit/s oder besser |

Ubuntu 24.04 LTS ist das empfohlene System; Ubuntu 22.04 und 26.04, Debian 12 und 13, das aktuelle Fedora, Arch und openSUSE Tumbleweed (nicht Leap) werden ebenfalls unterstützt. Der Upload Ihres Internetanschlusses zählt mehr als der Download: jeder Hörer bekommt einen Strom aus Ton und Wasserfall.

### Hinweise zu jedem Empfänger

Der Installer richtet den Treiber für den gewählten Empfänger ein. Auf einer bereits installierten Station erledigt das eigene Einrichtungsskript des Empfängers dieselbe Arbeit allein; jedes installiert den Treiber, fügt eine udev-Regel und die Gruppe `plugdev` hinzu, sodass der Empfänger nie `sudo` braucht. **Melden Sie sich danach einmal ab und wieder an**, damit die Gruppe wirkt. Die Skripte lassen sich jederzeit erneut ausführen, um den Treiber zu aktualisieren.

| Empfänger | Einrichtungsskript | Startskript | Prüfen, ob er gesehen wird |
|---|---|---|---|
| RX888 MkII | vom Installer gebaut; `./setup-rx888-udev.sh` für die Regeln | `start-rx888mk2.sh` | das Log zeigt `rx888_stream running` |
| RTL-SDR (`RTL_V4=y` für einen Blog V4) | `./setup-rtlsdr.sh` | `start-rtl.sh` | `rtl_test` |
| SDRplay RSP1A | `./setup-rsp1a.sh` | `start-rsp1a.sh` | `SoapySDRUtil --find="driver=soapyMiri"` |
| RigExpert Fobos SDR | `./setup-fobos.sh` | `start-fobos-hf.sh` (KW) oder `start-fobos.sh` (RF) | `SoapySDRUtil --find="driver=fobos"` |
| Airspy HF+ | `./setup-airspyhf.sh` | `start-airspyhf.sh` | `SoapySDRUtil --find="driver=airspyhf"` |
| HackRF One | `./setup-hackrf.sh` | `start-hackrf.sh` | `hackrf_info` |

- **RX888 MkII.** Nach dem Installieren der Regeln stecken Sie das Gerät einmal neu ein. Es tastet 0–30 MHz direkt mit 60 MSPS ab, der schwerste Fall für den Rechner: eine Grafikkarte mit OpenCL wird dringend empfohlen.
- **RTL-SDR.** Wird er nicht gefunden, hält ihn vielleicht der DVB-T-Treiber des Kernels (`lsusb | grep Realtek` zeigt, ob er eingesteckt ist); das Einrichtungsskript setzt diesen Treiber auf die Sperrliste.
- **SDRplay RSP1A.** Das Einrichtungsskript installiert den Open-Source-Treiber und setzt die Kernel-Treiber `msi2500` und `msi001` auf die Sperrliste, die das Gerät sonst belegen würden. Eine Station, die schon mit der eigenen API von SDRplay eingerichtet ist, behält sie: `start-rsp1a.sh` wählt selbst, und `grep "RSP1A driver" logwebsdr.txt` zeigt, welchen es genommen hat.
- **RigExpert Fobos.** Er streamt immer nur einen Pfad: `start-fobos-hf.sh` für die KW-Eingänge, 0–25 MHz durch Direktabtastung, und `start-fobos.sh` für 25–6000 MHz; der Start des einen hält den anderen an. Der KW-Pfad ist so schwer wie das RX888, und seine Konfiguration nutzt OpenCL; auf einem Rechner ohne setzen Sie `accelerator = "none"`.
- **Airspy HF+** streamt 912 kHz IQ.
- **HackRF One** streamt immer ein Fenster: Mitte und Abtastrate in der Zeile `RX_ARGS` von `start-hackrf.sh` müssen zu `frequency` und `sps` in `config-hackrf.toml` passen, und die Konfiguration braucht `format = "s8"`.

Weitere Empfänger am selben Rechner (zum Beispiel ein RX888 für KW und ein RTL-SDR für 2 m) werden mit `add-receiver.sh` hinzugefügt (Kapitel 7).

### Wenn der Installer stoppt

Der Installer zeigt jeden Schritt mit seinem Ergebnis und schreibt den Bericht nach `install.txt`. Scheitert ein Schritt, lesen Sie die Zeilen über seinem Ergebnis: ein fehlendes Paket oder ein abgebrochener Download ist die übliche Ursache; beheben Sie es und führen Sie den Installer erneut aus. Die Antworten auf die Stationsfragen werden in `station.conf` gespeichert, und die `.toml` des Empfängers und die Stationsinformationen werden daraus geschrieben, eine Änderung daran gehört also in `bash configure-station.sh`.

Vollständiges Kapitel: [Installationsanleitung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/INSTALLATION.md)

## 3. Konfiguration

Auf einer Station, die mit den Stationsfragen installiert wurde, ist alles in diesem Kapitel bereits aus Ihren Antworten geschrieben. Ändern Sie es wo möglich mit `bash configure-station.sh`; bearbeiten Sie die folgenden Dateien nur für das, was der Assistent nicht abdeckt.

### Die Konfigurationsdatei des Empfängers

Jeder Empfänger hat eine `config-<empfänger>.toml` (zum Beispiel `config-rx888mk2.toml` oder `config-rtl.toml`). Die Einstellungen, die Sie am ehesten anfassen:

| Abschnitt und Schlüssel | Bedeutung |
|---|---|
| `[server] port` | der eigene Port des Empfängers (9001 hinter dem Proxy) |
| `[server] otherusers` | 1 zeigt die anderen Hörer im Wasserfall, 0 verbirgt sie |
| `[server] iq` | `true` bietet den Hörern die Betriebsart IQ an |
| `[server] threads` | Server-Threads |
| `[websdr] register_online` | Empfänger auf sdr-list.xyz eintragen |
| `[websdr] name`, `antenna`, `grid_locator`, `hostname` | was der Verzeichniseintrag zeigt |
| `[input] sps` | Abtastrate: bestimmt, wie breit der Empfänger ist |
| `[input] frequency` | die Basis-(Mitten-)Frequenz in Hz |
| `[input] fft_size` | FFT-Größe; größer ergibt feinere Wasserfallauflösung |
| `[input] accelerator` | `"opencl"`, `"cuda"` oder `"none"` |
| `[input] audio_compression` | `"opus"` oder `"flac"` |
| `[input] analog_smeter_offset` | die einzige S-Meter-Kalibrierung, für beide Instrumente |
| `[input.defaults] frequency`, `modulation` | wo ein neuer Hörer beginnt und in welcher Betriebsart |
| `[input.defaults] volume` | die Stellung des Lautstärkereglers (0–100) bei einem neuen Hörer |
| `[limits]` | Verbindungsgrenzen pro Adresse (Kapitel 13) |
| `[activity]` | die Aktivitätsmarker: `enabled = false` oder die zu beobachtenden Bänder |
| `[kiwi_emulation] enabled` | `true` lässt KiwiSDR-Software verbinden (Kapitel 12) |

Abtastrate und FFT-Größe gehören zusammen:

| Abdeckung | `sps` | `fft_size` |
|---|---|---|
| 2 MHz | 2048000 | 131072 |
| 3.2 MHz | 3200000 | 131072 |
| 10 MHz | 10000000 | 1048576 |
| 30 MHz | 30000000 | 2097152 |
| 60 MHz | 60000000 | 4194304 |

Eine geänderte `.toml` wirkt, wenn der Empfänger neu gestartet wird.

### Zwei Beispiele

Ein RTL-SDR auf dem 2-m-Band:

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

Ein RX-888 MkII auf KW, 0–30 MHz durch Direktabtastung:

```toml
[input]
sps = 60000000            # 0-30 MHz
fft_size = 4194304
frequency = 0             # der RX-888 tastet ab 0 Hz ab
signal = "real"           # Direktabtastung liefert einen reellen Strom, kein IQ
accelerator = "opencl"    # "none", wenn es kein OpenCL-Gerät gibt
audio_compression = "flac"

[input.driver]
name = "stdin"
format = "s16"

[input.defaults]
frequency = 7120000
modulation = "LSB"
```

Lassen Sie `fft_size` bei 60 MSPS auf 4194304 oder höher: Eine kleinere FFT macht die RADE-Decodierung kaputt. 8388608 verdoppelt die Wasserfallauflösung und damit auch CPU- und Speicherbedarf.

### Empfängertreiber

Der Installer installiert den Treiber des gewählten Empfängers. Um auf einer bereits installierten Station einen hinzuzufügen oder neu zu installieren, das passende Skript als normaler Benutzer ausführen (es ruft sudo selbst auf):

| Empfänger | Treiberskript | Startskript | Konfiguration |
|---|---|---|---|
| RX-888 MkII | `./setup-rx888-udev.sh` (der Installer baut `rx888_stream`) | `start-rx888mk2.sh` | `config-rx888mk2.toml` |
| RTL-SDR | `./setup-rtlsdr.sh` (`RTL_V4=y` für einen Blog V4) | `start-rtl.sh` | `config-rtl.toml` |
| SDRplay RSP1A | `./setup-rsp1a.sh` | `start-rsp1a.sh` | `config-rsp1a.toml` |
| Airspy HF+ | `./setup-airspyhf.sh` | `start-airspyhf.sh` | `config-airspyhf.toml` |
| RigExpert Fobos | `./setup-fobos.sh` | `start-fobos-hf.sh` (KW, 0–25 MHz) / `start-fobos.sh` (25–6000 MHz) | `config-fobos-hf.toml` / `config-fobos.toml` |
| HackRF One | `./setup-hackrf.sh` | `start-hackrf.sh` | `config-hackrf.toml` |

Jedes Skript installiert eine udev-Regel und fügt Sie der Gruppe `plugdev` hinzu, damit der Empfänger nie sudo braucht: **einmal ab- und wieder anmelden** und das Gerät neu einstecken. Ob es erkannt wird, prüfen Sie mit `rtl_test` (RTL-SDR), `hackrf_info` (HackRF) oder `SoapySDRUtil --find="driver=soapyMiri"` (RSP1A; `driver=fobos`, `driver=airspyhf` für die anderen).

- Der RSP1A verwendet den Open-Source-Treiber libmirisdr-5 und braucht keinen Hintergrunddienst; die API von SDRplay funktioniert weiterhin, und `start-rsp1a.sh` nimmt, was installiert ist.
- Der Fobos liefert immer nur einen Pfad; der Start eines seiner beiden Startskripte hält das andere an. Seine KW-Konfiguration erwartet OpenCL; ohne OpenCL-Gerät dort `accelerator="none"` setzen.
- Der HackRF liefert vorzeichenbehaftete Abtastwerte; seine Konfiguration braucht `format="s8"`.
- Bei abstimmbaren Empfängern (RTL-SDR, Fobos RF, HackRF) müssen Frequenz und Abtastrate im Startskript zu `frequency=` und `sps=` der Konfiguration passen; die Stationsfragen halten sie gleich.

### Stationsinformationen

`frontend/site_information.json` enthält, was die Seite über die Station zeigt: `siteSysop` (Name und Rufzeichen), `siteSysopEmailAddress`, `siteGridSquare`, `siteCity`, `siteHardware`, `siteReceiver`, `siteAntenna`, `siteNote`, `siteIP` (die öffentliche Adresse mit Port), `siteSDRBaseFrequency` und `siteSDRBandwidth`, `siteRegion` (die IARU-Region: 1 Europa, Afrika, Naher Osten und Nordasien; 2 Amerika; 3 Asien-Pazifik) und `siteChatEnabled`. Das Admin-Panel bearbeitet sie auf seiner Seite **Site Info**; nach einer Änderung wird die Seite mit `./recompile.sh --frontend` neu gebaut.

### Frequenzmarker

`markers.json` enthält Ihre eigenen Beschriftungen im Wasserfall: Relais, Baken, Lieblingssender. Am einfachsten bearbeiten Sie sie auf der Seite **Markers** des Admin-Panels, die jedem Marker auch eine Farbe gibt. Ein Marker mit einer digitalen Betriebsart wie `FT8`, `NAVTEX` oder `DRM` startet beim Anklicken deren Decoder. Die Rundfunklisten HFCC und EiBi werden von selbst hinzugefügt und aktuell gehalten; unerwünschte Sendernamen kommen auf eine Sperrliste.

### Der Bandplan

`frontend/src/bands-config.js` definiert die Bandtasten: die Grenzen jedes Bandes, seine Standardfrequenz und -betriebsart, Helligkeit (Min) und Kontrast (Max) des Wasserfalls sowie die Betriebsart jedes Segments, damit das Abstimmen in ein CW- oder LSB-Segment die Betriebsart von selbst umstellt. Nach einer Änderung die Seite mit `./recompile.sh --frontend` neu bauen.

### Das Startskript

Jeder Empfängertyp hat ein Startskript (`start-rx888mk2.sh`, `start-rtl.sh`, `start-rsp1a.sh`, `start-airspyhf.sh`, `start-fobos.sh`, …). Es ist Starter und Watchdog in einem. Auf einer mit den Stationsfragen eingerichteten Station nimmt es Frequenz und Abtastrate aus `station.conf`; sonst wird nur der Block **RECEIVER CONFIGURATION** am Anfang bearbeitet (zum Beispiel `RX_ARGS="-f 145000000 -s 2048000 -"` für einen RTL-SDR). Die Parameter des Empfängers lassen sich auch beim Start übergeben, `RX_ARGS="…" ./start-rtl.sh` (`RX888_ARGS` beim RX888), und die Seite **Receivers** des Admin-Panels hält die Verstärkung in `main.env`, das jedes Startskript zuletzt liest.

Vollständiges Kapitel: [Installationsanleitung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/INSTALLATION.md)

## 4. Betrieb der Station

### Starten und Anhalten

```bash
./start-rx888mk2.sh     # oder start-rtl.sh, start-rsp1a.sh, start-airspyhf.sh, …
./stop-websdr.sh        # hält die Empfänger an
```

Das Startskript lässt den Empfänger im Hintergrund unter einem Watchdog laufen, der ihn neu startet, wenn er stehen bleibt; deshalb **hält Strg+C ihn nicht an** — verwenden Sie `./stop-websdr.sh`. Auf einer Station mit mehreren Empfängern startet `start-all.sh` alle, und `./stop-websdr.sh <name>` hält einen an.

### Prüfen, ob es läuft

1. Das Log verfolgen und auf `Server started normally` warten:

```bash
tail -f logwebsdr.txt
```

2. `http://localhost:9000` auf der Station öffnen, dann `http://YOUR_SERVER_IP:9000` von einem anderen Gerät im Netz, dann die öffentliche Adresse von außen (ein Handy im Mobilfunknetz ist ein guter Test der Weiterleitung am Router).
3. Auf ein starkes Signal klicken: Der Ton sollte starten und der Wasserfall laufen.
4. Eine Weile die CPU-Last mit `htop` oder im Dashboard des Admin-Panels beobachten; ein RX888 auf 0–30 MHz ohne OpenCL ist der schwerste Fall.

### Start beim Hochfahren

```bash
bash setup-autostart.sh            # das Startskript aus station.conf
bash setup-autostart.sh --remove   # nicht mehr beim Hochfahren starten
```

Der Empfänger startet dann mit dem Rechner, ohne dass jemand angemeldet ist, und hält beim Herunterfahren sauber an.

### Neu bauen

Nach einer Änderung am Quellcode, am Bandplan oder an den Stationsinformationen neu bauen mit:

```bash
./recompile.sh --both       # oder --backend / --frontend
```

### Logs

| Datei | Inhalt |
|---|---|
| `logwebsdr.txt` | das Log des Hauptempfängers (`logwebsdr-<name>.txt` für die anderen) |
| `crash.log` | Abstürze und was der Thermal Guard getan hat |
| `install.txt` | der Bericht des letzten Installerlaufs |
| `logs/` | Admin-Panel, Proxy, RADE, Autorun und andere Helfer |

Alle lassen sich auf der Seite **Logs** des Admin-Panels lesen, verfolgen und leeren.

### Was bei einem Start geschieht

Das Startskript startet den Empfänger unter seinem Watchdog, dann die Helfer, die zu ihm gehören: den RADE-Helfer für die RADE-Decoder und, wo er installiert ist, den DRM-Helfer. Es versucht das SDR bis zu dreimal, bevor es aufgibt, und das Log sagt, welcher Treiber mit welchen Einstellungen lief. Einen Empfänger, der stoppt, startet der Watchdog neu, ein Absturz kostet die Hörer also ein Neuladen. `./stop-websdr.sh` hält auch den Watchdog an, sodass nichts von selbst zurückkommt; auf einer Station mit mehreren Empfängern hält `./stop-websdr.sh <name>` nur diesen an. Im Admin-Panel hat **Settings** die Tasten **▶ START** und **■ STOP** für das Standard-Startskript, und die Seite **Receivers** stoppt oder startet jeden Empfänger; **System Health** im Dashboard zeigt jeden Empfänger auf Sendung oder aus, mit seiner Laufzeit.

Ein Testempfänger, der die laufende Station nicht stören darf, braucht einen eigenen Instanznamen (`PHANTOMSDR_INSTANCE=<name>` vor dem Befehl), damit sein Chat und seine Helfer von denen des Live-Empfängers getrennt bleiben.

### Wenn er nicht startet

- Lesen Sie zuerst `logwebsdr.txt`: die letzten Zeilen nennen fast immer die Ursache.
- OpenCL-Fehler: setzen Sie `accelerator = "none"` in der `.toml` des Empfängers, um den Rest der Station zu prüfen, und installieren Sie dann den OpenCL-Treiber für Ihre Grafikkarte.
- Das SDR wird nicht gefunden: ziehen Sie es ab und stecken Sie es wieder ein, und schließen Sie ein USB-3-Gerät an einen USB-3-Port an.
- Die Seite öffnet auf der Station, aber nicht von außen: prüfen Sie die Weiterleitung von Port 9000 im Router und die Firewall des Rechners; `./setup_admin.sh --firewall` öffnet ihn unter Fedora und openSUSE.

Vollständiges Kapitel: [Installationsanleitung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/INSTALLATION.md)

## 5. Das Admin-Panel

### Öffnen

Der Installer richtet das Panel ein, wenn Sie mit Ja antworten; sonst `./setup_admin.sh` ausführen. Öffnen:

```
http://YOUR_SERVER_IP:9000/admin
```

Das erste Passwort ist **`admin`**. Bei der ersten Anmeldung verlangt ein einstufiger Assistent ein neues Passwort — ändern Sie es sofort. Panel und Proxy laufen als systemd-Dienste `phantomsdr-admin` und `phantomsdr-proxy`; sie starten beim Hochfahren und kommen nach einem Absturz zurück:

```bash
sudo systemctl restart phantomsdr-admin
sudo systemctl status phantomsdr-admin phantomsdr-proxy
```

Vor dem ersten Update aus dem Panel einmal in einem Terminal, als Ihr eigener Benutzer, `./setup_admin.sh --sudoers` ausführen: Es erlaubt dem Panel, die Dienste der Station anzuhalten und zu starten, und sonst nichts.

### Die Seiten

| Seite | Was sie macht |
|---|---|
| **Dashboard** | Serverstatus, CPU und Speicher, Top-Prozesse, aktuelles Log, ein Terminal; **System Health**; **UPDATES**; die Karten **DRM** und **Receive Diversity** |
| **Receivers** | Jeder Empfänger, was er abdeckt, seine Verstärkung und ob er sendet; Einstellungen ändern, starten, anhalten, umbenennen, löschen, neuen hinzufügen |
| **Config** | Die `.toml`-, `.sh`- und `.json`-Dateien der Station ansehen und bearbeiten |
| **Site Info** | Name, Standort und Beschreibung der Station |
| **Markers** | Eigene Frequenzmarker mit Farben, Status von HFCC und EiBi, sofortiges Update, die Sperrliste |
| **Spot Reporting** | Der Autorun-Decoder für FT8/FT4/JS8/WSPR (Kapitel 6) |
| **Logs** | Jedes Log lesen und verfolgen; **Clear Logs** leert sie |
| **Chat** | Das Chat-Log; einzelne Nachrichten löschen oder alles leeren, ohne Neustart |
| **Graphs** | CPU-Takt, Last, Temperatur und Hörer über 15 Minuten bis 24 Stunden |
| **Users** | Jeder Hörer; Kick, Ban, Netzsperren, der Time Limiter, eine Karte |
| **Visitors** | Private Besucherstatistik für 1 bis 31 Tage |
| **Waterfall Message** | Ein Text für einen oder alle Empfänger, als Banner, Laufschrift oder in den Wasserfall geschrieben |
| **Settings** | Passwort, Ordner, Ports, Start/Stopp-Tasten, **HTTPS**, **Thermal Guard**, **Alerts**, **Backup & restore**, Aussehen |

Ein **THEME**-Wähler in der oberen Leiste wählt Phosphor green, Amber display, Metal panel, Modern dark, Light oder Auto (hell am Tag, dunkel in der Nacht). Unter 768 Pixeln wechselt das Panel in eine Handy-Ansicht mit unterer Leiste (**DASH**, **RX**, **USERS**, **GRAPHS**, **LOGS**, **☰ MENU**).

### Users: Kick, Ban und Time Limiter

Die Seite **Users** listet jeden Hörer: Name oder Rufzeichen, Standort, Adresse, Frequenz, Betriebsart, Decoder, Verbindungszeit und wie lange er untätig ist, mit einer Karte. **Kick** trennt einen Hörer; **Ban ▾** sperrt seine Adresse für 8, 16 oder 24 Stunden. Auch ein ganzes Netz lässt sich sperren, über seine AS-Nummer oder den Providernamen, gegen eine Flut von vielen Adressen; eine solche Sperre bleibt, bis Sie sie entfernen.

Die Karte **TIME LIMITER** trennt Hörer, die die Seite nicht mehr benutzen: **Off** (Standard), 15, 30, 60 oder 120 Minuten. Benutzung heißt ein Klick, eine Taste, eine Berührung, das Mausrad oder ein CAT-Knopf; bloßes Zuhören, ein allein laufender Decoder oder eine nur bewegte Maus zählen nicht. Der Hörer wird eine Minute vorher gewarnt (*„Are you still there?"* mit **I'm here**) und kann danach **Connect again** drücken — niemand wird gesperrt. Hörer auf dem Stationsrechner oder in seinem lokalen Netz werden nie getrennt.

### Receivers

Jeder Empfänger hat **✎ CHANGE SETTINGS**, **■ STOP** / **▶ START** und, bei einem zusätzlichen Empfänger, **DELETE**. Bei einem zusätzlichen abstimmbaren Empfänger ändert das Formular Mittenfrequenz und Bandbreite und startet nur diesen Empfänger neu. Bei jedem Empfänger setzt es Startfrequenz und -betriebsart, die Verstärkung (VGA, Dämpfung und PGA beim RX888; RF-Gain oder auto beim RTL-SDR), die Lautstärke für neue Hörer, die IQ-Einstellungen, die Aktivitätsmarker und den Namen auf seiner Schaltfläche. Alte Dateien gehen zuerst nach `admin-backups/`. **ADD NEW RECEIVER** stellt die Fragen von `add-receiver.sh` und liefert den einen Befehl für das Terminal.

### Settings

- **PORTS** listet jeden Port der Station, mit grünem ● für die belegten, und welche am Router weitergeleitet werden müssen.
- **▶ START** und **■ STOP** führen die gespeicherten Start- und Stoppskripte aus (beide trennen alle Hörer).
- **HTTPS** prüft die https-Einrichtung oder führt Sie durch das Einschalten.
- **THERMAL GUARD** legt den Modus des Thermal Guard fest (Kapitel 13).
- **Alerts** schicken eine E-Mail und/oder eine Telegram-Nachricht, wenn ein Empfänger ausfällt, zurückkommt oder neu gestartet wird, wenn der Thermal Guard die Stufe wechselt oder `crash.log` einen neuen Eintrag bekommt. Für Telegram einen Bot mit @BotFather anlegen, darin Start drücken, die eigene Chat-ID von @userinfobot holen, beides einfügen und **✉ SEND TEST** drücken.
- **Backup & restore** lädt ein Zip mit den eigenen Einstellungen der Station herunter (die `.toml`-Dateien, `station.conf`, Stationsinformationen, Bandplan, Marker, Spot-Reporting, Sperren und die Dateien der zusätzlichen Empfänger) und stellt es später wieder her, wobei jede ersetzte Datei zuerst in `admin-backups/` gesichert wird. Das Admin-Passwort und die Geheimnisse der Alerts sind nie darin.

### Markers, Wasserfall-Nachricht, Graphen und Besucher

- **Markers** — **YOUR MARKERS** ist eine Tabelle aus Frequenz (kHz), Name, Betriebsart und Farbe; eine Decoder-Betriebsart wie `FT8` lässt den Marker diesen Decoder starten. **SAVE** prüft zuerst jede Zeile. **STATUS** zeigt die Ausgaben von HFCC und EiBi und wie viele Marker im Wasserfall sind; **UPDATE NOW** holt sie sofort (sonst alle 30 Minuten, EiBi einmal am Tag). **BLACKLIST** enthält HFCC-Sendernamen, die Sie nicht wollen, und **PREVIEW** zeigt vor dem Speichern, was entfernt würde. Ein zusätzlicher Empfänger hat eigene Marker, wählbar in einer Liste neben dem Suchfeld.
- **Waterfall Message** — Empfänger wählen (oder **All receivers**), bis zu 200 Zeichen eingeben, Farbe und **DISPLAY** wählen: Banner über dem Wasserfall, Laufschrift quer darüber, in das Wasserfallbild geschriebener Text (jede Minute erneut) oder ein Banner zusammen mit einer der beiden anderen. **BROADCAST** zeigt sie binnen 5 Sekunden; **CLEAR** entfernt sie. Sie bleibt nach einem Neustart, bis Sie sie löschen; /mobile zeigt sie auch, und Screenreader sagen sie an.
- **Graphs** — CPU-Takt, CPU-Last, CPU-Temperatur (mit Hilfslinien bei 70 und 80 °C) und Hörer auf einer Zeitachse, für 15 Minuten bis 24 Stunden; mit der Maus darüberfahren, um alle vier zu einem Zeitpunkt abzulesen.
- **Visitors** — für heute, 7, 14 oder 31 Tage: Besucher, Sitzungen, Hörstunden, höchste Gleichzeitigkeit, je Tag, die belebtesten UTC-Stunden, Länder, Decoder und die Adressen mit den meisten gleichzeitigen Sitzungen, jede mit **BAN ▾**.

### System Health und UPDATES

Im Dashboard zeigt **System Health** jeden Empfänger auf Sendung oder nicht, mit seiner Laufzeit, ob RADE V1 und V2 bereit sind, den freien Plattenplatz und die Loggrößen, die letzten Alerts und den letzten Eintrag in `crash.log`. Einmal am Tag fragt das Panel bei GitHub, ob es ein neueres PhantomSDR-Plus oder einen neueren RADE-V2-Decoder gibt. **⬆ SOFTWARE UPDATE…** öffnet das Fenster Software Update:

| Taste | Was sie macht |
|---|---|
| **Update Now…** | zeigt, was sich ändern würde, dann aktualisiert **Install Update** die Station (`./update.sh --apply --yes`) mit Fortschrittsbalken; die Hörer werden für einige Minuten getrennt |
| **Update…** (RADE-V2-Decoder) | holt und baut den neuesten RADE-V2-Decoder von FreeDV; die Empfänger laufen weiter |
| **Go Back…** (zu einer früheren Version zurück) | listet die Wiederherstellungspunkte mit Version und Datum; die Station kehrt zum Stand vor dem gewählten Update zurück |
| **Go Back…** (vorheriger RADE-V2-Decoder) | setzt den RADE-V2-Decoder zurück, den das letzte RADE-Update ersetzt hat |

Das Log des Auftrags bleibt auf der Seite, die sich während des Neustarts des Panels selbst wieder verbindet.

### Alarme im Detail

Eine Überwachung im Admin-Panel prüft die Station alle 30 Sekunden. Jedes Ereignis hat sein eigenes Kästchen:

| Ereignis | Wann es gesendet wird |
|---|---|
| **off the air** | ein Empfänger hat etwa eine Minute lang nicht geantwortet (zwei Prüfungen hintereinander) |
| **back on air** | er antwortet wieder |
| **restarted** | er antwortet als neuer Prozess: neu gestartet vom Watchdog, einem Startskript oder dem Thermoschutz |
| **thermal guard** | der Thermoschutz wechselt die Stufe (normal, warn, throttle, stopped) |
| **crash.log** | das `crash.log` eines Empfängers bekommt einen neuen Eintrag; die Nachricht enthält seine letzten Zeilen |

Derselbe Alarm wird höchstens einmal alle 5 Minuten gesendet. Die erste Prüfung nach dem Start des Panels lernt nur den aktuellen Zustand, ein Neustart des Panels sendet also nichts. Für **E-Mail** tragen Sie den SMTP-Server Ihres Anbieters ein, Port und Sicherheit (SSL auf Port 465, STARTTLS auf 587), Benutzer, Passwort und **TO**; **FROM** kann eine volle Adresse sein, `Name <Adresse>` oder nur ein Name, dann muss **USER** eine volle Adresse sein. **✉ SEND TEST** speichert zuerst das Formular und sagt dann für jeden Kanal, ob die Nachricht hinausging oder was noch fehlt. Die Einstellungen liegen in `admin_config.json`, der privaten Datei des Panels, die nie Teil einer Sicherung oder eines Updates ist; ein gespeichertes Passwort oder Token wird als `********` angezeigt und bleibt, wie es ist, solange Sie kein neues eintippen.

### Sicherung und Wiederherstellung im Detail

**DOWNLOAD BACKUP** liefert eine Zip-Datei namens `phantomsdr-settings-<call>-<date>.zip`. Sie enthält jede `*.toml` der Installation (die Konfigurationen der Empfänger und `receivers.toml`), `station.conf`, `frontend/site_information.json`, `frontend/src/bands-config.js`, `markers.json`, `autorun.json` (Spot-Meldung), `websdr_relay.json`, `drm.json`, die beiden Sperrlisten und für jeden weiteren Empfänger dessen `config.toml`, `instance.env` und `markers.json`, mit einer `BACKUP-INFO.json`, die Datum, Rechner und Dateien auflistet. Das Admin-Passwort, die Geheimnisse der Alarme, die Logs und das Programm selbst sind nie darin.

**RESTORE** schreibt nur Dateien derselben Liste zurück; alles andere in der Zip wird übersprungen und genannt. Bevor eine Datei ersetzt wird, wird die aktuelle nach `admin-backups/restore-<date-time>/` kopiert, sodass sich eine falsche Wiederherstellung von Hand rückgängig machen lässt. Die Antwort sagt, was danach zu tun ist: die Empfänger neu starten nach einer `.toml`, `instance.env` oder `station.conf`; die Seite mit `./recompile.sh --frontend` neu bauen nach den Stationsinformationen oder den Bandeinstellungen; `phantomsdr-websdr-relay` neu starten nach den Relay-Einstellungen.

Vollständiges Kapitel: [Admin-Panel](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/ADMIN_PANEL_SETUP.md)

## 6. Spot-Reporting

Die Station kann FT8, FT4, JS8 und WSPR selbst decodieren, rund um die Uhr, ob jemand zuhört oder nicht, und das Gehörte unter Ihrem Rufzeichen melden: FT8, FT4 und JS8 an **PSK Reporter**, WSPR an **WSPRnet**. Das ist der Autorun-Dienst, gesteuert über die Seite **Spot Reporting** des Admin-Panels.

1. **Identity** — Ihr Rufzeichen und Locator (4 oder 6 Zeichen), aus den Stationsinformationen vorausgefüllt.
2. **Bänder und Betriebsarten** — die zu decodierenden Kombinationen aus Band und Betriebsart ankreuzen. WSPR deckt auch 2200 m, 630 m und einen zusätzlichen 80-m-Kanal ab.
3. **Destinations** — PSK Reporter und/oder WSPRnet einschalten. **Das Melden ist standardmäßig aus**: Der Dienst kann zuerst decodieren und protokollieren, damit Sie prüfen können, bevor etwas veröffentlicht wird.
4. **Max slots** — wie viele Band/Betriebsart-Slots gleichzeitig laufen dürfen; jeder Slot braucht CPU und einen Hörerplatz am Empfänger.
5. **Start** / **Stop** und **Start automatically after a reboot or crash**.

Die Karte **SCHEDULE** gibt jedem angekreuzten Band und jeder Betriebsart 24 Kästchen, eines je UTC-Stunde, sodass zum Beispiel 10, 12 und 15 m tagsüber und 160 und 80 m nachts decodiert werden und sich dieselbe CPU teilen. **Day** und **Night** füllen die Stunden nach der örtlichen Sonnenzeit an Ihrem Locator aus. Eine gespeicherte Änderung erreicht den laufenden Dienst binnen 5 Sekunden, ohne Neustart; nur ein neues Rufzeichen oder ein neuer Locator braucht Stop und Start.

„0 sent" in den ersten Minuten ist normal: PSK Reporter lädt alle 5 Minuten hoch, WSPRnet alle 2 Minuten. Ein Abzeichen **REPORTING** erscheint im Wasserfall, solange gemeldet wird. Schalten Sie nur Bänder ein, die Ihr Empfänger wirklich hört, und prüfen Sie den Locator.

### Der Zeitplan im Detail

Unter **BANDS & MODES** hat die Karte **SCHEDULE** eine Zeile für jedes angehakte Band und jede Betriebsart, mit 24 Kästchen für die Stunden 00 bis 23 UTC. Ein angehaktes Kästchen bedeutet, dass dieser Platz in dieser Stunde decodiert und meldet; in den anderen Stunden schläft er mit geschlossener Verbindung zum Empfänger, kostet also keine CPU und belegt keine Hörerplätze des Empfängers. Ein Platz mit allen Stunden läuft den ganzen Tag, und so beginnt jede bestehende Konfiguration.

- Ein Klick auf ein Kästchen hakt es an oder ab, oder ziehen Sie über mehrere. **24h** hakt alle Stunden an, **Clear** keine.
- **Day** und **Night** bedeuten 06–18 und 18–06 Uhr örtliche *Sonnenzeit* an Ihrem Locator (für KM17 ist Day etwa 04–15 UTC). Sonnenzeit passt für jede Station und verschiebt sich nicht mit der Sommerzeit.
- Die Bandtaste einer Zeile (zum Beispiel **→ 20m**) gibt den anderen angehakten Betriebsarten dieses Bandes dieselben Stunden.
- **show local time** beschriftet die Spalten in der Zeit Ihres Browsers; der Zeitplan selbst bleibt immer in UTC.
- Die Zeile **AT ONCE** zählt die Plätze, die in jeder Stunde laufen. Eine rote Zahl liegt über **MAX SLOTS**, und **SAVE CONFIG** verweigert, bis Sie es korrigieren. MAX SLOTS begrenzt die gleichzeitig laufenden Plätze, nicht die über den Tag, ein Zeitplan lässt also mehr Bänder denselben Rechner teilen.
- Der Punkt vor jeder Zeile ist grün, solange der Platz decodiert, bernsteinfarben, während er für seine nächste Stunde öffnet oder schließt, und grau, solange er schläft oder der Daemon angehalten ist.

Ein Platz öffnet kurz vor seiner ersten Stunde, etwa 25 Sekunden für FT8 und JS8 und gut 2 Minuten für WSPR, damit der erste Zyklus der Stunde decodiert wird; er schließt ein paar Sekunden nach seiner letzten Stunde. Eine Verbindung, die abbricht, etwa weil der Empfänger neu gestartet wurde, wird nach 30 Sekunden wieder geöffnet.

### Selbststart, Zähler und Grenzen

Mit angehaktem und gespeichertem **Start automatically after a reboot or crash** startet das Admin-Panel den Daemon etwa eine Minute nach seinem eigenen Start und prüft dann jede Minute, dass er noch läuft. **STOP gewinnt immer**: nach STOP bleibt der Daemon aus, auch über Neustarts hinweg, bis Sie START drücken, und die Statuskarte zeigt `ON, held by STOP`. Ein Daemon, der fünfmal in 15 Minuten abstürzt, wird 30 Minuten in Ruhe gelassen.

Die Kacheln unter **SPOTS UPLOADED PER DECODER** zählen die seit dem letzten Start des Daemons hochgeladenen Spots. Die Zahl neben jedem Kästchen ist die Gesamtsumme dieses Bandes und dieser Betriebsart; bernsteinfarben mit vorangestelltem Punkt (`·123`) heißt decodiert, aber noch nicht hochgeladen, was zwischen den Uploads normal ist. **FREE ALL SLOTS** hakt alles ab, schaltet beide Ziele aus, hält den Daemon an und löscht die Gesamtzähler; das lässt sich nicht rückgängig machen.

Der Daemon ist leicht, aber die eigentliche Grenze ist der Empfänger: ein RX888 auf 30 MHz braucht OpenCL. WSPR kostet am meisten, etwa 30 Sekunden eines Kerns pro Band und Platz, halten Sie sich auf einem Rechner mit vier Kernen also an etwa sechs FT8/FT4-Plätze und drei WSPR-Plätze gleichzeitig und beobachten Sie die Seite Graphs.

Vollständiges Kapitel: [Admin-Panel](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/ADMIN_PANEL_SETUP.md)

## 7. Weitere Empfänger, zwei Rechner, https

### Ein zweiter Empfänger auf demselben Rechner

```bash
./add-receiver.sh
```

Es fragt, welcher Empfänger und was er abdecken soll, installiert seinen Treiber, wählt einen freien internen Port (9002 und höher), schreibt seinen eigenen Ordner `instances/<name>/` mit seiner Konfiguration, trägt ihn in `receivers.toml` ein und startet ihn. Die Seite **Receivers** des Admin-Panels bietet dasselbe als **ADD NEW RECEIVER**. Jeder Empfänger ist ein vollständiger eigener Server, mit eigenem Wasserfall, Chat, Markern und Hörern; `proxy.py` liest `receivers.toml` und schickt jeden Besucher zu dem gewählten Empfänger.

Die Hörer sehen dann eine Zeile *Receivers:* im Seitenkopf mit einer Schaltfläche je Empfänger. Der Wechsel geschieht in derselben Seite ohne Neuladen, eine Frequenz, die nur ein anderer Empfänger abdeckt, öffnet diesen von selbst, und **Show All** legt die Wasserfälle der anderen Empfänger unter den eigenen.

Die Liste der Empfänger ist `receivers.toml`:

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

| Schlüssel | Bedeutung |
|---|---|
| `id` | Kurzname in der Adresse, `?rx=vhf` |
| `name` | der Text auf der Schaltfläche des Empfängers |
| `port` | der eigene Port des Empfängers |
| `host` | wo er läuft, wenn nicht auf diesem Rechner (siehe unten) |
| `default` | der Empfänger für Besucher, die keinen nennen; höchstens einer |
| `launcher` | sein Startskript, für `start-all.sh` |
| `instance` | sein Ordner unter `instances/`; beim Hauptempfänger weglassen |

Ein zusätzlicher Empfänger wird allein mit `INSTANCE=vhf ./start-rtl.sh` gestartet und mit `./stop-websdr.sh vhf` angehalten. Der Proxy liest `receivers.toml` neu, wenn es sich ändert, und offene Seiten lesen die Liste alle 15 Sekunden neu.

**Wie der Proxy den Empfänger wählt.** Jeder Empfänger ist ein vollständiger eigener Server, mit eigenem SDR, eigener Konfiguration und eigenem internem Port; `proxy.py` liest `receivers.toml` und schickt jede Anfrage an einen davon. Es entscheidet zuerst nach `?rx=<id>` in der Adresse (die Seite hängt es an alles, was sie öffnet, sodass ein Tab auf seinem Empfänger bleibt), dann nach dem Cookie `rx`, dann nach dem Hostnamen, wenn ein Empfänger ihn unter `hostnames` führt, und sonst nimmt es den Standardempfänger.

**Sie starten.** `./start-all.sh` startet jeden Empfänger, der einen `launcher` hat; stellen Sie das **Default start script** des Admin-Panels auf `start-all.sh`, damit sein Restart und der Thermoschutz jeden Empfänger zurückbringen und nicht nur den Hauptempfänger. Solange ein Empfänger angehalten ist, verschwindet seine Taste von der Seite und kommt zurück, wenn er wieder läuft; bleibt nur ein Empfänger, verschwindet die Zeile *Receivers:*. Der RADE-Helfer gehört nur zum Hauptempfänger.

**Was Hörer auf jedem Empfänger sehen.** Eine Seite auf einem zweiten Empfänger lädt dessen eigene `site_information.json`, sodass seine Bandtasten, Startfrequenz, Benutzerliste und Stationsangaben seine eigenen sind, und die Fenster *Connected Users* und *User Statistics* zeigen den Empfänger der Seite, auf der sie stehen. Über 30 MHz zeigen die S-Meter VHF-S-Stufen (S9 bei −93 dBm, der IARU-Region-1-Standard); der dBm-Wert wird nie geändert. Für einen RTL-SDR schreibt `add-receiver.sh` eine Startkalibrierung bei fester Verstärkung, prüfen Sie sie also mit einem bekannten Signal und kalibrieren Sie neu, wenn Sie die Verstärkung ändern.

**Wie viele passen.** Die Software setzt keine Grenze; die Hardware schon. Ein RTL-SDR braucht etwa 5–10 % eines Kerns und etwa 38 Mbit/s USB. Alle USB-2-Geräte teilen sich einen Bus mit 480 Mbit/s, drei oder vier RTL-SDR pro Bus sind also eine sichere Zahl; fügen Sie sie einzeln hinzu und nehmen Sie ab zwei einen Hub mit Netzteil. Ein zweiter Breitbandempfänger konkurriert mit dem ersten um USB 3, CPU und GPU. Hörer kosten mehr als Empfänger: jeder braucht CPU und Upload auf dem Empfänger, den er nutzt.

**Fallen.** Zwei RTL-SDR-Blog-V4-Sticks melden dieselbe Seriennummer: geben Sie jedem eine eigene mit `rtl_eeprom -s <serial>`, mit je einem eingesteckten Stick, und nennen Sie sie in `instance.env`, sonst können sie nach einem Neustart die Empfänger tauschen. Ein KiwiSDR-Client landet immer beim Standardempfänger, lassen Sie `[kiwi_emulation]` auf den anderen also aus. Geben Sie jedem Empfänger einen eigenen Namen in `[websdr]`, und hinter dem Proxy setzen Sie `[websdr] public_port` auf den Port, den die Hörer nutzen, sonst zeigt der Verzeichniseintrag den internen.

Vollständiges Kapitel: [Mehrere Empfänger](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/MULTI_RECEIVER.md)

### Zwei Rechner hinter einer Adresse

Ein Empfänger auf einem zweiten Rechner im selben Netz kann die öffentliche Adresse mitbenutzen, über http oder https. Kurz:

1. Auf dem zweiten Rechner in der `config-….toml` seines Empfängers unter `[server]` `port=9001`, `host="0.0.0.0"` und `trusted_proxy="<lokale Adresse des öffentlichen Rechners>"` setzen und diesen Empfänger neu starten.
2. Auf dem öffentlichen Rechner einen Block mit `host = "<Adresse des zweiten Rechners>"` und seinem Port in `receivers.toml` eintragen, dann `sudo systemctl restart phantomsdr-proxy`.

```toml
[[receiver]]
id = "second"
name = "VHF"
host = "192.168.1.20"
port = 9001
```

`launcher` bleibt in diesem Block weg, da dieser Rechner jenen Empfänger nicht startet.

3. Am Router nur den Port des öffentlichen Rechners weiterleiten.

Mit `trusted_proxy` sieht der zweite Empfänger die eigene Adresse und den Standort jedes Besuchers, sodass seine Grenzen pro Adresse und der Time Limiter funktionieren, und das Admin-Panel des öffentlichen Rechners listet, trennt, sperrt und begrenzt die Hörer beider Rechner. Auf beiden Rechnern dieselbe PhantomSDR-Plus-Version installieren; ein zweiter Rechner, der das Panel abweist, wird auf der Seite Users mit dem Hinweis genannt, was zu tun ist.

**Gut zu wissen.** Jeder Rechner behält sein eigenes Admin-Panel; starten, stoppen und aktualisieren Sie den zweiten Empfänger über seines. Die Seite **Users** des öffentlichen Rechners listet die Hörer beider Rechner, und ihre Spalte **RX** sagt, welchen Empfänger jeder nutzt. RADE, DRM und die Statistik kommen für beide Empfänger vom öffentlichen Rechner, und Kiwi-Programme erreichen immer den Hauptempfänger. Schalten Sie die eigenen Verzeichniseinträge des zweiten Empfängers in seiner Konfiguration ab (`register_online=false` unter `[websdr]`, `enabled=false` unter `[websdr.org]`).

| Symptom | Was zu prüfen ist |
|---|---|
| Die Taste des zweiten Empfängers fehlt | der Proxy listet nur Empfänger, die er erreicht: der zweite Empfänger ist angehalten, ist an `127.0.0.1` gebunden, oder eine Firewall sperrt seinen Port |
| Jeder Hörer des zweiten Empfängers erscheint als Local, oder der vierte wird abgewiesen | `trusted_proxy` fehlt dort oder ist nicht die lokale Adresse des öffentlichen Rechners |
| Die Einstellungen waren weg, nachdem `configure-station.sh` auf dem zweiten Rechner lief | es schreibt `siteIP` neu: tragen Sie die öffentliche Adresse wieder ein |

Vollständiges Kapitel: [Zwei Rechner, eine Adresse](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/TWO_COMPUTERS.md)

### https://

Mit https:// zeigt der Browser das Schloss, und die Seite bekommt ihren besseren Tonweg (das AudioWorklet des Browsers braucht eine sichere Seite). Sie brauchen einen DNS-Namen und die Ports 443 und 80 zur Station weitergeleitet, zusätzlich zu 9000. Wählen Sie https in den Stationsfragen, oder auf einer laufenden Station:

```bash
bash setup-https.sh
bash setup-https.sh --status
```

Es installiert Caddy, das ein kostenloses Let's-Encrypt-Zertifikat holt und selbst erneuert, und übergibt die Besucher an `proxy.py` auf Port 9014. Die http-Adresse funktioniert weiter für websdr.org, Kiwi-Clients und Partner, die nur http können. Eine Station mit eigenem Reverse Proxy (nginx, Nginx Proxy Manager, Apache, Traefik) bekommt stattdessen mit `bash configure-station.sh --proxy-guide` eine Anleitung: die ganze Seite an `http://<dieser Rechner>:9014/` weiterleiten.

**Was sich für Hörer mit https ändert.** Beide Adressen funktionieren weiter: Verzeichnisse und die websdr.org-Karte führen weiter die http-Adresse, und der Rückruf von websdr.org und Kiwi-Clients nutzen http. Über https gibt der Browser der Seite das AudioWorklet, einen stabileren Tonweg. Diversity-Partner, die nur einfaches http anbieten (die meisten PhantomSDR+-Stationen und jedes KiwiSDR), lassen sich von einer sicheren Seite nicht direkt öffnen, daher erreicht die Seite sie über das eigene Relay der Station; lassen Sie das Relay an und prüfen Sie es mit `https://<Ihr Name>/relay/status`. Über das Relay sieht der Partner die Adresse Ihrer Station, ein Partner mit einem Limit pro Adresse zählt also alle Ihre weitergeleiteten Hörer zusammen. Für die Rig-Steuerung fragen Chrome und Edge einmal um Erlaubnis, Geräte auf dem eigenen Rechner des Hörers zu erreichen; eine Ablehnung deaktiviert nur TCI-CAT.

**Nur im Haus.** Ohne DNS-Namen lässt `bash setup-https.sh --lan` Caddy ein eigenes Zertifikat für die lokale Adresse des Rechners ausstellen. Browser warnen beim ersten Mal: akzeptieren Sie es, oder führen Sie `sudo caddy trust` auf dem Empfängerrechner aus und importieren Sie auf den anderen das Stammzertifikat von Caddy.

Vollständiges Kapitel: [Sicherer Zugang (HTTPS)](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/HTTPS.md)

## 8. Die Station aktuell halten

### Aus dem Admin-Panel

Die Karte **UPDATES** im Dashboard meldet, wenn GitHub eine neuere Version hat, aktualisiert in einem eigenen Fenster mit Fortschrittsbalken (**⬆ SOFTWARE UPDATE…**), zeigt das Log und kann zur vorherigen Version zurückgehen (Kapitel 5).

### Von der Kommandozeile

```bash
cd ~/PhantomSDR-Plus
bash update.sh
```

Es lädt die veröffentlichte Version herunter, vergleicht sie mit Ihrer und zeigt einen Bericht, dann fragt es **Update these files now?** — ENTER heißt nein, und es wird nichts geschrieben. Antworten Sie `y`, dann:

1. hält es Empfänger, Admin-Panel, Proxy und Relay dieser Installation an,
2. sichert jede Datei, die es ersetzen wird, in einem datierten Archiv in `update-backups/`,
3. schreibt die neuen Dateien,
4. startet es Admin-Panel, Proxy und Relay wieder, damit das Update-Fenster des Panels den Rest verfolgen kann,
5. baut nur neu, was sich geändert hat — den Server, die Webseite oder beides,
6. startet genau das wieder, was es angehalten hat, jeden Empfänger als sich selbst.

Drei Arten von Dateien werden verschieden behandelt:

| Dateien | Was passiert |
|---|---|
| `station.conf`, die `config-….toml` der Empfänger, `markers.json`, `admin_config.json`, `autorun.json`, `frontend/site_information.json`, `frequencylist/`, der Chat-Verlauf, die Logs | **nie angefasst** |
| die Startskripte, `stop-websdr.sh`, die Installer, `recompile.sh`, `proxy.py`, `admin_server.py`, `frontend/src/bands-config.js` und andere Dateien, die ein Sysop bearbeiten kann | aktualisiert, wenn Sie sie nie bearbeitet haben; **nachgefragt**, wenn doch |
| alles andere | aktualisiert |

Bei einer bearbeiteten Datei wählen Sie **[K]eep mine** (Ihre behalten), **[u]pstream** (die neue; Ihre geht ins Backup) oder **[b]oth** (die neue wird neben Ihre als `.new` geschrieben). Eine Datei, die einer früheren veröffentlichten Version entspricht, ist einfach älter und wird ohne Frage aktualisiert. Es wird nie etwas gelöscht.

### Ein Update rückgängig machen und weitere Optionen

```bash
./update.sh --restore LAST        # zurück zur Version vor dem letzten Update
./update.sh --check               # nur Bericht — für cron (Exit 10 = Update wartet)
./update.sh --apply --yes         # fragt nie; jede bearbeitete Datei bleibt
./update.sh --from FILE|DIR       # aus einem heruntergeladenen .zip/.tar.gz oder Ordner, ohne Netz
./update.sh --ref v6.6.0          # ein Tag, Branch oder Commit statt der aktuellen Version
```

Eine alte Installation ohne `update.sh` holt es einmal:

```bash
curl -fLO https://raw.githubusercontent.com/sv1btl/PhantomSDR-Plus/main/update.sh
```

Bricht der Neubau einer sehr alten Installation mit einem Compiler- oder meson-Fehler ab, braucht sie neuere Systembibliotheken: `./install.sh` erneut ausführen; Ihre Konfiguration bleibt erhalten. Die RADE-Decoder werden mit `./install_rade.sh` aktualisiert (oder `./update_rade.sh` nur für V2).

Vollständiges Kapitel: [Installationsanleitung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/INSTALLATION.md)

## 9. Hören — die Empfängerseite

### Erste Schritte

Öffnen Sie die Adresse der Station im Browser, drücken Sie die Starttaste und **klicken Sie auf ein Signal** im Wasserfall: Der Empfänger stimmt dorthin ab und der Ton beginnt. Geben Sie eine Frequenz ein oder benutzen Sie die Bandtasten. Der Wasserfall zeigt die Frequenz waagerecht und die Zeit nach unten; Dunkelblau ist das Rauschen, Grün und Gelb sind schwache bis mittlere Signale, Orange, Rot und Weiß starke.

### Die Seite

Unter dem Kopf (Name und Links der Station, Frequenzsuchen, **Open Additional Info**) liegen Spektrum und Wasserfall, unten der Bandplan. Darunter drei Felder: **Audio & Buffer** (Lautstärke, Squelch, AGC, Rauschfilter, Betriebsarten, Bänder) links; Frequenzanzeige, S-Meter, Feinabstimmung, IF-Filter, Abstimmschritte und **Decoders** in der Mitte; **Waterfall Controls** (Min/Max, Zoom, Farbskala, Auto Adj., 3D, Lesezeichen) rechts. In einem Fenster von 640 bis 1379 Pixeln Breite wird die ganze Desktopseite passend verkleinert; schmalere Fenster stapeln die Felder.

### Abstimmen

| Wie | Was es tut |
|---|---|
| **Klick** in den Wasserfall | stimmt dorthin ab; **Ziehen** verschiebt die Ansicht |
| **Mausrad** über dem Wasserfall | zoomt; mit **Strg** oder **Umschalt** stimmt es stattdessen ab |
| **Frequenz eingeben** | auf das schwarze Frequenzfeld klicken: Ein Ziffernblock öffnet sich; eingeben und **kHz** oder **MHz** drücken (auf der Tastatur heißt Enter kHz, `M` MHz) |
| **Ziffern** der Frequenzanzeige | Maus über eine Ziffer, dann Rad oder Linksklick erhöht, Rechtsklick senkt sie, um ihren eigenen Stellenwert |
| **Pfeiltasten** | Auf/Ab ±10 Hz, Links/Rechts ±100 Hz; mit **Umschalt** ±1 kHz / ±10 kHz, mit **Strg** ±100 kHz / ±500 kHz |
| **Bandtasten** | zeigen das ganze Band mit eigener Helligkeit und eigenem Kontrast und kehren zur zuletzt dort benutzten Frequenz zurück; ein zweiter Klick geht zum Standard des Bandes |

Eine eingegebene Frequenz holt ihr Band wie seine Bandtaste, und die Betriebsart folgt dem Bandplan. Eine Frequenz, die nur ein anderer Empfänger der Station abdeckt, öffnet diesen, schon abgestimmt. **Escape** schließt jedes offene Fenster.

### Der Scanner

In der Zeile **Fine Tuning** scannen **◀ ▶** abwärts oder aufwärts und halten beim ersten Kanal an, der eine gewählte Anzahl dB über das Rauschen des Bandes steigt; **■** hält an; **⊘** sperrt einen Kanal (ein Birdie oder ein Dauerträger). Seine Einstellungen: **Range** (das Band oder genau das, was der Wasserfall zeigt), **Scan** (jeden Kanal oder leere überspringen, aus dem Spektrum gelesen), **Stop at** (dB über dem Rauschen; der Live-Wert auf der Taste hilft beim Wählen), **Resume after** und **Max stay**. Der Schritt folgt der Betriebsart — 1 kHz in SSB, 0,1 kHz in CW, 5 kHz in AM, 9 oder 10 kHz auf Mittelwelle.

Der Text vor den Pfeilen zeigt, was der Scanner tut: `Scanner` im Ruhezustand, die erreichte Frequenz beim Scannen, `◉ 3s`, während er bis zum Weiterlaufen herunterzählt, `◉ 30·22s`, solange der Kanal noch belegt ist, und `◉ hold`, wenn er stehen bleibt. Die Schwellentaste (zum Beispiel `30 dB · 4 ▾`) zeigt neben der Schwelle den gerade gemessenen Pegel und öffnet die Einstellungen:

| Einstellung | Was sie tut |
|---|---|
| **Range** | *Scan Band* durchläuft das Band, in dem der Scan beginnt; *Scan Visible* genau das, was der Wasserfall zeigt, und folgt ihm beim Zoomen oder Ziehen |
| **Scan** | *Every channel* stimmt jeden Kanal der Reihe nach ab und hört hinein; *Skip empty* liest das Spektrum und springt direkt zu den Signalen |
| **Stop at** | wie weit über dem Grundrauschen des Bandes ein Kanal liegen muss, damit der Scan hält, in dB; das Grundrauschen wird laufend verfolgt, eine Einstellung passt also Tag und Nacht |
| **Resume after** | wie lange ein Kanal still bleiben muss, bevor der Scan weiterläuft; Sprechpausen starten ihn nicht neu; *Hold* bleibt stehen, bis Sie eine Taste drücken |
| **Max stay** | läuft nach dieser Zeit weiter, auch wenn das Signal noch da ist, damit ein Dauerträger den Scan nicht ewig festhält |

Ein leerer Kanal zeigt nicht 0 dB: beobachten Sie kurz den Live-Wert und setzen Sie die Schwelle darüber. Der Schritt folgt der Betriebsart, 1 kHz in SSB, 0,1 kHz in CW, 5 kHz in AM, 9 oder 10 kHz auf Mittelwelle und 9 kHz auf Langwelle, und die Halte liegen auf dem Kanalraster. Am Rand seines Bereichs springt der Scan herum und läuft weiter. Die Einstellungen und die gesperrten Kanäle merkt sich Ihr Browser.

### Betriebsarten

| Betriebsart | Für |
|---|---|
| **AM** | AM-Rundfunk, Flugfunk; ein zweiter Druck auf AM gibt **SAM**, Synchron-AM auf den Träger gerastet |
| **QUAM** | C-QUAM AM-Stereo; die Beschriftung wird grün, wenn der Stereopilot gefunden ist |
| **USB**, **LSB** | Amateurfunk-Sprache (USB über 10 MHz, LSB darunter) und die Digitalbetriebsarten (USB) |
| **CW**, **CW-L** | Morsetelegrafie, auf der oberen oder unteren Seite |
| **FM** | Schmalband-FM: VHF-Relais und Sprache, 12,5-kHz-Kanäle über 30 MHz |
| **WBFM** | UKW-Rundfunk |
| **IQ** | das Rohsignal (12 kHz, oder 24/48 kHz, wo die Station es erlaubt), für Aufnahme oder andere Software, mit optionalen Demodulatoren |
| **AUTO**, **PACE**, **NORA**, **MOND**, **RADE2**, **RADE1** | Digital Voice: PACE V1, NORA V2, Mondrian und FreeDV RADE (Kapitel 11) |

Die Bandbreite ändern Sie, indem Sie die Ränder des Durchlassbereichs im Wasserfall ziehen, oder im Fenster **IF Filters**. Die Wahl einer Digitalbetriebsart setzt Seitenband und Durchlassbereich zugleich.

### Toneinstellungen

- **AGC** — **Auto** (Standard), **Fast** (ohne Haltezeit, erholt sich in etwa 0,3 s), **Medium** (hält 0,25 s, erholt sich in etwa 1,2 s) oder **Slow** (hält 1 s, erholt sich in etwa 3 s). Alle liefern dieselbe Lautstärke; sie unterscheiden sich darin, wie schnell die Verstärkung zurückkommt, wenn ein Signal schwächer wird. In AM folgt die AGC dem Träger, in FM ist die Verstärkung fest. Solange ein Decoder offen ist, bleibt die AGC auf Slow.
- **NR** — Rauschminderung für gleichmäßiges Rauschen, etwa 10–12 dB weniger Rauschen zwischen den Worten; CW-Töne sind geschützt.
- **NB** — Störaustaster für Klicks, Krachen, Zünd- und Netzstörungen; die 50/60-Hz-Brummfilter hängen daran.
- **NS** — langsame, gleichmäßige Unterdrückung des Bandrauschens in USB, LSB und AM.
- **AN** — Auto-Notch: entfernt Pfeiftöne und Träger, mehrere zugleich, auch wandernde.
- **SQL** — Squelch. In FM schaltet er sich selbst ein, 2 dB über dem Rauschen des Kanals.
- **CTCSS** — Tonsquelch für FM, mit *Any tone* und den 49 Normtönen; die Zeile *Heard:* zeigt den Ton auf dem Kanal.
- **AI** — RNNoise-Sprachentrauschung im eigenen Browser für Sprache in USB, LSB, AM und SAM, mit Stärkeregler: etwa 10 dB weniger Rauschen bei 50 %, bis etwa 20 dB bei 100 %.

Die Filter lassen sich frei kombinieren und erreichen nie die Decoder. NR und NS fügen je etwa 40 ms Verzögerung hinzu, AI etwa 50 ms.

- **Buffer** — wenn der Ton aussetzt, den Puffer eine Stufe höher stellen (1 bis 6); bei guter Kabelverbindung niedrig lassen für weniger Verzögerung.
- **Lautstärke** — der Regler wird gemerkt; **Mute** schaltet die Seite stumm.

### Das S-Meter

Das analoge oder digitale Instrument zeigt S-Stufen und dBm, mit SNR und Rauschpegel (NF). Ein Klick auf das analoge Instrument wechselt sein Gesicht (dunkles Metall, hellgrau oder Vintage-Bernstein). Das Fenster **Peak** zeigt den stärksten Pegel des letzten Augenblicks; auf dem analogen Instrument hält eine hellblaue zweite Nadel jede Spitze eine Sekunde, auf dem digitalen bleibt das Segment der Spitze erleuchtet, weiß bis S9 und rot darüber. Peak Hold ist standardmäßig an; ein Klick auf **Peak** schaltet es aus. Über 30 MHz folgt das Instrument der VHF-Skala der IARU Region 1 (S9 = −93 dBm statt −73 dBm).

### Der Wasserfall

- **Zoom** — ein Regler von ×1 (der ganze Empfänger) bis ×20 (wenige kHz); **In**, **Out**, **Max**, **Min**. **To Band** zeigt das ganze Band, in dem Sie sind, mit 5 kHz Rand.
- **Min** und **Max** — Helligkeit und Kontrast; **Auto Adj.** setzt sie für Sie aus dem Rauschen über die ganze Ansicht, damit schwache Signale hervortreten.
- **3D** — das Spektrum als Relief der letzten Sekunden; klicken zum Abstimmen, ziehen und zoomen wie gewohnt; **⚙** stellt Winkel und Tiefe ein.
- **Aktivitätsmarker** — ein Schiebeschalter in der Ecke des Spektrums markiert SSB- (grün), CW- (gelb) und Digitalsignale (magenta) in den Amateurfunkbändern; ein Klick stimmt darauf ab.
- **Marker** — die Beschriftungen der Station (gelb oder in den Farben des Sysops) und der HFCC-Rundfunkplan; ein Klick stimmt ab und startet bei einer Digitalbetriebsart ihren Decoder.
- **Cursorlinie** — eine gestrichelte gelbe Linie folgt der Maus über Spektrum und Wasserfall, mit der Frequenz in MHz.

### Der Audio-Analysator und die Berichte

**Show** öffnet einen Analysator des gehörten Tons, mit dB-Raster, Spitzenwertanzeige, der Abstimmfrequenz in Cyan und Markern für die empfohlenen Bandbreiten (SSB 300–2700 Hz, ESSB 50–4000 Hz, CW, AM). Darunter beurteilt in USB und LSB ein **SSB-Audiobericht** eine sprechende Station über 20 Sekunden: Klangbalance gegenüber einer gewählten Referenz, Kompression, Netzbrumm, Restträger, Gegenseitenband und belegte Bandbreite, jeweils mit grünem, gelbem oder rotem Punkt. In AM, C-QUAM und FM beurteilt ein Bericht Modulationsgrad, Seitenbandbalance, Hub, Ablage und belegte Bandbreite im HF-Spektrum.

### Mehr auf der Seite

- **Ihr Name oder Rufzeichen** — bis zu 10 Zeichen, neben **Open Additional Info**; den anderen Hörern, in Ihren Chatzeilen und auf Ihrer Wasserfallmarke gezeigt. Leer lassen, um anonym zu bleiben. Die IP-Adresse eines Hörers wird anderen nie gezeigt.
- **Users** — wer hört, von wo, auf welcher Frequenz, in welcher Betriebsart und mit welchem Decoder; **Tune** bringt Sie auf das, was er hört. Auch Digital Voice (PACE, NORA, Mondrian, RADE) wird übernommen.
- **Chat** — mit den anderen Hörern; **↪ Reply** antwortet auf eine Nachricht, und eine Frequenz in einer Nachricht ist ein Link, der dorthin abstimmt.
- **Bookmarks** — Frequenzen mit Namen und einer im Wasserfall gezeigten Beschriftung speichern; als Datei exportieren und importieren, um sie zu teilen.
- **EiBi** — durchsucht den weltweiten EiBi-Rundfunkplan nach Sender, Sprache, Zielgebiet, Band, Frequenz und Zeit; ein Klick auf eine Zeile stimmt ab, Digitalbetriebsarten starten ihren Decoder.
- **Propagation** — Bandbedingungen von 160 m bis 6 m für den Standort dieses Empfängers, aus Live-Daten von Ionosonden und Sonnendaten, auf einem Globus.
- **Aufnahme** — **Audio** oder **Video** mit Spektrum und Wasserfall; **Plotter** zeichnet die Signalstärke als laufende Kurve und speichert sie als Bild.
- **Helles Design** — die Sonne/Mond-Taste wechselt zwischen heller und dunkler Seite.
- **Trennen** — die Taste ⏻ nach der Sonne/Mond-Taste (auf `/mobile` in der Kopfzeile) trennt Sie sofort und gibt Ihren Platz frei, oder stellt einen Schlaf-Timer von 15, 30, 60 oder 90 Minuten; **Connect again** bringt Sie zurück.
- **Receivers** — auf einer Station mit mehreren Empfängern je eine Taste, und **Show All** für ihre Live-Streifen.

### Auf dem Handy

- **`/mobile`** — eine vereinfachte Seite ohne Wasserfall, mit etwa der Hälfte der Daten: Frequenzeingabe, Schritte, Betriebsarten, S-Meter, Bänder, Lesezeichen, Benutzer und Chat.
- **Die erweiterte Ansicht** — die volle Seite in Handy-Anordnung, mit Wasserfall; die abgestimmte Frequenz bleibt in der Mitte, und Ziehen mit dem Finger im Wasserfall dreht die Frequenz wie einen Knopf.

Frequenz und Betriebsart wandern zwischen den beiden Ansichten und in der Adresszeile mit, sodass Neuladen oder ein geteilter Link zum selben Signal zurückführt.

Gewechselt wird mit den Tasten unten auf `/mobile` (**Mobile extended view**, **Full desktop view**) und der Taste **Simplified mobile** im erweiterten Layout. In der erweiterten Ansicht verschieben ein Tippen, eingetippte Ziffern, eine Bandtaste oder ein Link die Ansicht so, dass die neue Frequenz in der Mitte steht, beim gewählten Zoom. Die Adresszeile folgt Ihrer Abstimmung, sodass Neuladen, ein Lesezeichen oder ein weitergeschickter Link genau auf diese Frequenz zurückführen; eine Frequenz außerhalb des Empfangsbereichs wird an den nächsten Rand gezogen, sodass ein alter Link Sie nie außerhalb des Bandes lässt.

Die Betriebsart folgt auf beiden Seiten dem Bandplan: stimmen Sie in einen als AM, LSB, USB oder CW markierten Abschnitt ab, und der Empfänger wechselt in diese Betriebsart. Eine von Hand gewählte Betriebsart bleibt, solange Sie sich im selben Abschnitt bewegen, und außerhalb der definierten Bänder bleibt Ihre Betriebsart unberührt. Ein laufender Digitalsprach-Decoder behält den Empfänger, Abstimmen unterbricht ihn also nicht. Hat die Ansicht, zu der Sie wechseln, keine Entsprechung für Ihre Betriebsart, wählt der Bandplan sie; SAM auf der vereinfachten Seite wird in der erweiterten Ansicht zu AM mit dem Synchrondetektor und umgekehrt.

`/mobile` hat die Reiter **Audio**, **Bands**, **Marks** (Lesezeichen), **Users**, **Chat** und **Div** (Receive Diversity), die Taste **⏻ Disconnect** mit dem Sleep-Timer und auf einer Station mit mehreren Empfängern eine zweite Reihe Empfängertasten in der oberen Leiste. Bei einer langsamen Mobilverbindung hängen Sie `?diag=1` an die Adresse, um die Verzögerung und den Zustand des Puffers zu sehen.

### Tastatur und Screenreader

Die Seite arbeitet mit NVDA, JAWS, Narrator, VoiceOver, TalkBack, Orca und ChromeVox; jedes Bedienelement hat einen gesprochenen Namen, und Fenster nehmen und geben den Fokus zurück. Kürzel, die überall gehen: **Alt + Umschalt + F** sagt Frequenz, Betriebsart und Bandbreite; **Alt + Umschalt + S** Signalstärke, SNR und Spitze; **Alt + Umschalt + R** liest den Text der Decoder vor; **Alt + Umschalt + C** liest neue Chatnachrichten; **Alt + Strg** öffnet den Ziffernblock; **Alt + Umschalt + D** öffnet Trennen und den Schlaf-Timer; **Alt + Umschalt + H** sagt die Kürzel. Die Tasten **l**, **u**, **a**, **q** und **f** wechseln die Betriebsart.

**Alle Abstimmtasten.** Die Pfeiltasten stimmen von überall auf der Seite ab:

| Tasten | Auf / Ab | Links / Rechts |
|---|---|---|
| Pfeil allein | ±10 Hz | ±100 Hz |
| **Shift** + Pfeil | ±1 kHz | ±10 kHz |
| **Strg** (oder **Cmd**) + Pfeil | ±100 kHz | ±500 kHz |
| **Shift + Strg** + Pfeil | ±1 MHz | ±10 MHz |

**Rechte Strg** lässt die Nachkommastellen fallen und stimmt auf das ganze kHz auf oder unter der Frequenz ab. Im Chatfeld, und wann immer ein Regler, eine Liste oder ein Textfeld den Fokus hat, wirken die Pfeile stattdessen auf dieses Element. In der Frequenzanzeige zeigen Sie auf eine Ziffer und scrollen, oder klicken links zum Erhöhen und rechts zum Verringern, jeweils um den Stellenwert der Ziffer. Das Mausrad über dem Wasserfall zoomt; mit **Strg** oder **Shift** stimmt es ab, und mit **Shift + Strg** rastet es auf das nächste ganze kHz ein. **Escape** schließt das offene Popup-Fenster, das oberste zuerst.

**Der Ziffernblock.** Ein Klick in das schwarze Frequenzfeld, abseits der Ziffern und des Analoginstruments, öffnet ihn. Tippen Sie die Frequenz auf seinen Tasten oder auf der Tastatur (`.` oder `,` als Dezimalzeichen) und drücken Sie **kHz** oder **MHz**; auf der Tastatur bedeutet Enter kHz und `M` MHz. So stimmt `7100` + kHz auf 7,100 MHz ab und `14.2` + MHz auf 14,200 MHz. **C** löscht, **⌫** entfernt die letzte Ziffer, und Escape schließt den Block ohne Abstimmen.

**Was der Bildschirmleser von selbst sagt.** Die beiden Leseschalter (Decoder und Chat) bleiben aus, bis Sie sie einschalten, und der Browser merkt sie sich. Nach dem Abstimmen mit den Pfeiltasten oder einem Betriebsartwechsel werden die neue Frequenz und Betriebsart gesagt, sobald die Tasten ruhen. Einmal und von selbst gesagt werden: ein Rufzeichen, das der RADE-Decoder liest, der RADE-V2-Hinweis, dass eine Taste **Tune up / Tune down 62 Hz** erschienen ist, und die Inaktivitätswarnung (eine beliebige Taste drücken, um verbunden zu bleiben). In QUAM sagt die Betriebsarttaste, wann der Stereopilot gefunden ist, in SAM, wann er eingerastet ist. Mit NVDA oder JAWS brauchen die Ein-Buchstaben-Tasten für die Betriebsart den Fokusmodus (NVDA + Leertaste). Am Mac ist Alt die Taste **Option**. Auf einem Telefon nutzen Sie `/mobile`: seine Bedienelemente sagen ihre Namen und welches gewählt ist, und neue Chatnachrichten werden vorgelesen, solange der Reiter Chat offen ist.

### Die Rauschregler im Detail

**NR**, **NB**, **NS** und **AN** sind getrennte Schalter, jeder für eine andere Art Rauschen, und lassen sich frei kombinieren. Keiner erreicht die Decoder, stellen Sie sie also rein nach Gehör ein.

- **NR** schätzt das Rauschen in jedem Teil des Tonspektrums und senkt diese Teile ab, während es stehen lässt, was über dem Rauschen liegt. Gleichmäßige Töne wie ein CW-Ton oder ein Träger werden als Signal erkannt und behalten. Typisch sinkt das Rauschen zwischen den Wörtern um 10 bis 12 dB, während kräftige Sprache deutlich weniger als 1 dB verliert.
- **NB** beobachtet die Hüllkurve des Tons und schaltet nur die Abtastwerte stumm, die weit über sie hinausschießen, etwa eine Millisekunde je Knack, weich ein- und ausgeblendet, damit das Austasten selbst nicht klickt. Die Netzbrummfilter für 50 Hz und 60 Hz folgen dieser Taste.
- **NS** misst das eigene Grundrauschen des Bandes über mehrere Sekunden und zieht von allem, was auf diesem Niveau liegt, einen festen Betrag ab, tiefer bei hohen Tonfrequenzen als bei tiefen. Wo NR von Augenblick zu Augenblick reagiert, ist NS langsam und gleichmäßig: Es senkt das Rauschen ohne den „Unterwasser"-Klang starker Rauschminderung. Es arbeitet nur in USB, LSB und AM und misst nach jedem Abstimmen oder Betriebsartwechsel neu.
- **AN** findet und entfernt gleichmäßige Töne von selbst, mehrere auf einmal, und hält auch einen wandernden Ton in der Kerbe. In CW ist es überbrückt, denn dort ist das gewünschte Signal selbst ein gleichmäßiger Ton.

NR und NS fügen je etwa 40 ms Verzögerung hinzu (zusammen etwa 80 ms); NB und AN fügen keine hinzu.

**SQL** hat drei Einstellungen: **Off** (spielt immer), **Auto** (setzt die Schwelle selbst) und manuell, mit dem Schieberegler. In FM schaltet es sich 2 dB über dem Rauschen des Kanals von selbst ein; ist schon eine Station auf der Frequenz, bleibt es offen, bis der Kanal still wird, und setzt erst dann die Schwelle, damit nichts abgeschnitten wird, was Sie gerade hören. Eine andere Betriebsart schaltet es wieder aus, es sei denn, Sie haben inzwischen SQ gedrückt oder seinen Regler bewegt. Solange SQ aus ist, erscheint sein Schwellenwert grau.

**AI** nutzt RNNoise, ein kleines, auf Sprache trainiertes neuronales Netz, vollständig in Ihrem Browser: nichts wird irgendwohin gesendet, und der Empfänger hat keine zusätzliche Arbeit. Der erste Klick lädt das Modul (etwa 1,3 MB), und die Taste pulsiert, solange es lädt. Der Regler bestimmt, wie stark es arbeitet, während jemand spricht (50 % als Vorgabe); zwischen den Wörtern arbeitet es von sich aus kräftiger. Die AI-Anzeige unter der Frequenz leuchtet cyan, solange es arbeitet, und ist halb abgedunkelt in Betriebsarten, in denen es nicht wirkt (CW, FM, die Datenbetriebsarten und C-QUAM). Bei schwachen Stationen, unter etwa +6 dB SNR, glättet es seine Entscheidungen, damit Sprache nicht „wässrig" klingt; klingt ein sehr schwaches Signal trotzdem bearbeitet, senken Sie den Regler.

### Puffer und Verzögerung

Der Ton erreicht den Browser in kleinen Paketen von je etwa 35 ms, und der Browser hält etwas vorrätig, damit ein verspätetes Paket keine Lücke hinterlässt. Dieser Vorrat ist der **Puffer**, und er ist der größte Teil der Verzögerung zwischen Empfänger und Lautsprecher. Die Taste mit dem Netzwerkzeichen erhöht den Puffer mit jedem Klick um eine Stufe und wird über der niedrigsten Stufe grün; der Regler daneben wählt eine Stufe von 1 bis 6. Die niedrigste Stufe passt zu einer Kabelverbindung; Telefone beginnen auf Stufe 2, und im heimischen WLAN liegt die Verzögerung typisch bei etwa 100 bis 150 ms. Um zu sehen, wie sich Ihre Verbindung verhält, öffnen Sie die Seite mit angehängtem `?diag=1`: `/mobile` zeigt dann die Verzögerung, die Unregelmäßigkeit der Verbindung und den Zustand des Puffers, und die Desktop-Seite schreibt dieselbe Zeile alle zehn Sekunden in die Browserkonsole (F12).

### Die Betriebsarten im Detail

- **SAM.** Ein zweiter Druck auf **AM** ergibt Synchron-AM; die Anzeige wird gelb. Eine Zeile wie `SAM +3.2 Hz · 97%` zeigt, wie weit der Träger der Station von der Skala entfernt ist und wie gut der Detektor eingerastet ist: gelb ab 85 %, grau unter 60 %. Eine Station auf ihrer Nennfrequenz liegt innerhalb weniger Zehntel Hertz; ein größerer Wert ist die eigene Ablage der Station. Ein dritter Druck kehrt zu normalem AM zurück.
- **QUAM.** Stereo beginnt etwa zwei Sekunden nach dem Abstimmen, sobald der 25-Hz-Pilot der Station vorhanden und sauber ist. Zwei Decoder laufen nebeneinander, einer für die beste Kanaltrennung bei stabilem Träger und ein robusterer bei Schwund, und der Empfänger wechselt selbst zwischen ihnen; der Pilot wird aus dem Ton gefiltert. Der Ton bekommt eine sanfte Höhenanhebung von etwa 2 dB ab 2 kHz, und oberhalb von etwa 3,7 kHz spielen die Höhen mono, weil dort die Stereodifferenz eines Mittelwellensenders überwiegend Rauschen ist. In AM und QUAM wird der Lautstärkeregler ab etwa 60 % nicht mehr lauter: Rundfunkton ist bereits komprimiert und erreicht dort volle Aussteuerung. C-QUAM ist die einzige Betriebsart, die mit Opus übertragen wird (Stereo, 320 kbit/s, für Musik eingestellt); jede andere kommt als verlustfreies FLAC.
- **FM** öffnet unter 30 MHz mit 10 kHz Breite und darüber auf dem 12,5-kHz-Kanal; ein Empfänger, der 12-kHz-Ton sendet, demoduliert 11,96 kHz dieses Kanals, was ein ganzes 12,5-kHz-FM-Signal fasst.
- **CW** öffnet 250 Hz breit. Das Fenster **IF Filters** hat Tasten **100 Hz** und **250 Hz**; bei 100 Hz muss das Signal auf etwa ±50 Hz genau abgestimmt sein. **CW-L** nimmt den Ton unterhalb des Trägers; die Desktop-Seite hat dafür keine Taste, `/mobile` aber schon, und ein Link kann es nennen. Links für KiwiSDR oder UberSDR funktionieren ebenfalls: `modulation=CWU` öffnet in CW und `modulation=CWL` in CW-L.

### IQ: Aufnahme und Demodulatoren

**IQ** sendet 12 kHz des Bandes um die Skala herum, I links und Q rechts, wie ein KiwiSDR es spielt. Es klingt wie Rauschen, denn es ist das Signal vor jeder Demodulation. Es wird immer verlustfrei (FLAC) gesendet, da Opus die Phase zwischen den beiden Kanälen zerstören würde. Der Pegel folgt dem Band: Rauschen bleibt bei etwa −45 dBFS, und eine starke Station wird auf etwa −20 dBFS gebracht. NR, NB, NS, AN, AI und die Rauschsperre wirken nicht, und die Wahl von IQ schaltet jeden laufenden Decoder aus. **Audio** unter *Recording Options* nimmt es auf; **Download IQ** speichert dann eine WAV-Datei (16 Bit Stereo) mit einem Namen wie `PhantomSDR_20261026_031500Z_6030000Hz_IQ.wav`, die HDSDR, SDR#, SDRuno und SDR++ bereits abgestimmt öffnen.

Wo die Station es anbietet, hat **Width** auch **24 kHz** und **48 kHz**: 24 kHz fassen die breiten DRM-Modi oder eine Station mit beiden Nachbarn, 48 kHz eine Gruppe von Rundfunksendern oder einen ganzen CW-Bereich. Ein breiteres IQ kostet die Station mehr Upload (etwa 0,7 Mbit/s bei 24 kHz und 1,4 Mbit/s bei 48 kHz gegenüber 0,35 Mbit/s bei 12 kHz), daher entscheidet die Station, wie viele Hörer es gleichzeitig haben dürfen; sind alle Plätze belegt, bleiben Sie bei 12 kHz, und die Seite fragt alle 30 Sekunden erneut.

Das Panel **IQ Demodulators** betreibt bis zu sechs Empfänger auf dem I/Q in Ihrem Browser, ohne den Empfänger umzustimmen. Jede Zeile hat ihre Betriebsart (USB, LSB, CW, AM, DSB, FM), ihre Frequenz mit 100-Hz- und 10-Hz-Tasten, einen Pegelbalken, **M** zum Stummschalten und eine Taste zum Entfernen; die gewählte Zeile hat außerdem **Width**, **Volume** und **Pan**. **DSB** folgt dem Träger von selbst, sodass DSB mit unterdrücktem Träger und AM sauber und stabil bleiben. Ein Beispiel: eine DX-Station im Split-Betrieb, mit einem LSB-Demodulator auf dem DX nach links und einem auf den Anrufern ein paar kHz höher nach rechts.

### Wasserfall-Werkzeuge im Detail

- **Zoom** hat 20 Stufen; jede verengt die Ansicht um die Skala um denselben Faktor, bis auf wenige kHz. **To Band** und die Bandtasten verschieben den Regler mit, sodass die nächste Bewegung von der Bandansicht aus weiterzoomt.
- **Auto Adj.** macht das Grundrauschen über die sichtbare Spanne zu einem gleichmäßig dunklen Hintergrund, auch wo das Rauschen von einem Teil der Spanne zum anderen verschieden ist, und streckt alles darüber. Solange es an ist, sind die Regler Min und Max gesperrt und zeigen das gemessene Grundrauschen und die Spitze, und die dB-Skala des Spektrums ist ausgeblendet, weil seine Höhen dann angepasste Pegel sind. SERVICES, HF FAX und NAVTEX schalten es ein, solange sie laufen.
- **3D.** Ein Klick auf eine ältere Zeile stimmt auf deren Frequenz ab, und die Frequenz unter der Maus nennt dann auch das Alter der Zeile (zum Beispiel `7.074.000 · −6 s`). Die Marken links zeigen, wie viele Sekunden eine Zeile zurückliegt, die rechts, wie viele dB über Min eine Spitze reicht. **⚙** stellt **Angle** und **Depth** ein, **Reset** kehrt zu den Vorgaben zurück. Die Ansicht braucht WebGL2; eine Videoaufnahme bei geöffneter Ansicht nimmt die 3D-Ansicht auf.
- **Aktivitätsmarken** erscheinen bei einer Spanne von 3,5 MHz oder weniger. Signale unter etwa 10 dB SNR (schwaches SSB ausgenommen), alles, was breiter als ein Kanal ist, und ein Träger, der 10 Minuten lang nie abreißt, werden weggelassen, und breite Digitalbetriebsarten wie RADE können als SSB erscheinen. Der Sysop kann sie pro Empfänger unter **Receivers → ✎ CHANGE SETTINGS** abschalten oder die Bänder wählen.

### Der Audio-Analysator im Detail

Die Frequenzachse des Analysators folgt der Betriebsart: 0–4,5 kHz in SSB, 0–2 kHz in CW, 0–5,5 kHz in AM und FM, in LSB umgekehrt, damit sie in derselben Richtung wie der Wasserfall liest. Eine cyanfarbene Linie markiert die Skala (in CW den 600-Hz-Ton), und unter der Maus zeigt sie sowohl die Tonfrequenz als auch die Frequenz auf dem Band. In AM und FM zeigt er die Station wie im Wasserfall, mit dem Träger in der Mitte. Die Zeile unter dem Spektrum gibt die belegte Bandbreite an (die −26-dB-Methode) mit einem Urteil: grün innerhalb der Norm, bernsteinfarben breit, rot für wahrscheinliche Splatter. Solange der Analysator offen ist, hält die Seite eine zweite, verborgene Wasserfallverbindung um die Station, damit jede Messung bei jedem Zoom funktioniert; sie kostet etwa 12–14 KB/s, rund 45 MB pro Stunde, schließen Sie den Analysator also bei einer Verbindung mit Volumenbegrenzung. Die Taste **Mute** in seinem Kopf schaltet den Empfänger stumm, während die Analyse weiterläuft, nützlich, um die eigene Aussendung zu prüfen. Im SSB-Bericht behält **Store A** die mittlere Stimmform als gestrichelte Kurve zum Vergleich, nachdem die Gegenstation etwas geändert hat, und **Generate a listening report** lädt eine HTML-Datei mit den Urteilen, einem Bild des Spektrums und den letzten 20 Sekunden Ton herunter. Die Messungen sind Richtwerte: Schwund, das Filter und die AGC beeinflussen sie, bevorzugen Sie also Slow AGC.

### Chat und Lesezeichen im Detail

Im Chat beantwortet **↪ Reply** neben der Uhrzeit einer Nachricht diese: eine Zeile über dem Eingabefeld zeigt, worauf Sie antworten (Esc bricht ab), und die Antwort erscheint eingerückt unter der Nachricht, mit einem kurzen Zitat. Der Server behält die letzten 20 Nachrichten. Eine Frequenz in einer Nachricht ist ein Link, der dort in der mitgegebenen Betriebsart abstimmt und das Band einrahmt wie **To Band**.

Ein **Lesezeichen** hat einen Namen und ein optionales kurzes Etikett. Im Wasserfall erscheint es als dünner cyanfarbener Rahmen mit gelbem Text, über den Marken der Station, und sein Klick hat Vorrang: Es stimmt ab und setzt die Betriebsart, genau wie eine Marke. Der Stift bearbeitet ein Lesezeichen, der Papierkorb löscht es, **Export** speichert die Liste als JSON-Datei und **Import** liest eine ein, sodass sich eine Liste teilen oder zu jedem anderen PhantomSDR-Plus-Empfänger mitnehmen lässt.

### Die Ausbreitungsseite

**Propagation**, unter **Open Additional Info**, bewertet jedes Band von 160 m bis 6 m als Good, Fair, Poor oder Closed für fünf Entfernungen: bis 300 km, 300–1000 km, 1000–2000 km, 2000–3000 km und DX über 3000 km. Die Bewertungen stammen von den nächstgelegenen Ionosonden (foF2 und MUF), dem Sonnenstand und den Sonnen- und geomagnetischen Daten (Solarflux, Kp, Röntgenstrahlung, Sonnenwind). Die Karte ist ein Globus mit der Station in der Mitte: Ziehen dreht ihn, Ziehen mit der rechten Maustaste oder mit Strg neigt ihn, und **2D / 3D** wechselt zu einer flachen Karte. Für jedes offene Band zeigt ein gestrichelter Ring, wo seine tote Zone endet, und ein durchgezogener seine größte Reichweite; ein Klick auf ein Band zeigt dessen eigenen offenen Bereich. Der Globus zeigt außerdem die MUF- und foF2-Linien, Tag und Nacht mit der Graylinie und jede meldende Ionosonde. Er braucht WebGL2 und aktualisiert sich alle 10 Minuten. Es ist eine Schätzung für Wege von diesem Empfänger aus, kein Protokoll dessen, was gehört wird.

Vollständiges Kapitel: [Benutzerhandbuch](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/USER_GUIDE.md)

## 10. Decoder

### Einen Decoder starten

Jeder Decoder läuft im Browser des Hörers (DRM und RADE auf dem Server), sodass jeder Hörer ein anderes Signal decodieren kann. Starten Sie einen mit seiner Taste in der Zeile **Decoders**, oder stellen Sie **Decoder** auf **ON** und wählen Sie aus der Liste. Sein Feld öffnet sich unter den Bedienelementen; seine Taste nochmals, oder **— Select decoder —**, beendet ihn. Es läuft immer nur ein Decoder; der QRSS-Grabber kann daneben laufen.

| Taste | Decodiert |
|---|---|
| **FT8**, **FT4**, **FT2** | die Digitalbetriebsarten für schwache Signale, Zyklen von 15 / 7,5 / 3,75 Sekunden |
| **JS8** | JS8Call-Tastaturnachrichten |
| **WSPR** | Ausbreitungsbaken für schwache Signale, 2-Minuten-Slots |
| **CW** | Morsetelegrafie, mit einem **CW Browser** für alle Signale zugleich |
| **FLDIGI** | ALE 2G HAM, RTTY, PSK31/63/125, QPSK, Olivia, Contestia, FST4W, MFSK16/32/64, MSK144, DominoEX, THOR, THROB, Hellschreiber, MT63, Packet und APRS |
| **SSTV** | Slow-Scan-Fernsehbilder |
| **FAX** | KW-Wetterfaxkarten |
| **NAVTEX** | Seefahrt-Sicherheitsmeldungen |
| **SERVICES** | HFDL-Flugzeugmeldungen, See- und Wetter-RTTY, DSC, Zeitzeichen, Selcall, ALE, Militärmodems |
| **DRM** | Digitalrundfunk (Kapitel 11) |

Ein laufender Decoder hält beim Umstimmen die Betriebsart und den Durchlassbereich, die er braucht. Ein Klick auf einen Frequenzmarker mit Digitalbetriebsart startet ebenfalls deren Decoder. **Decoder ID** über den Tasten hört etwa eine halbe Minute zu und nennt die Betriebsart eines unbekannten Signals mit einer Sicherheitsangabe und den zugrunde liegenden Messungen; **Use** startet den richtigen Decoder. Erkannt werden FT8, FT4, JS8, WSPR, CW, NAVTEX/SITOR-B, RTTY, Wetter-RTTY, PSK31, Olivia, KW-Fax, SSTV und DSC.

### FT8, FT4, FT2 und JS8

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

Frequenzen in MHz, USB-Anzeige. FT2 liegt einige kHz über FT4 (zum Beispiel 7.052–7.062 und 14.084 MHz). Jeder Zyklus bringt einen neuen Schwung Nachrichten; eine lange Nachricht öffnet sich vollständig per Klick auf ihre Zeile, und **Farthest** zeigt die größte decodierte Entfernung. Diese Betriebsarten sind eng getaktet: Halten Sie die Uhr Ihres Rechners synchron, sonst schlägt die Decodierung fehl.

### WSPR

Anzeigefrequenzen (USB): 1.8366, 3.5686, 7.0386, 10.1387, 14.0956, 18.1046 und 21.0946 MHz. Die Wahl von WSPR setzt USB und einen Durchlassbereich von 1350–1650 Hz. Ein Balken zeigt den 2-Minuten-Slot: cyan beim Sammeln, gelb beim Decodieren, leer beim Warten auf die nächste gerade Minute.

### CW und QRSS

CW liegt am unteren Ende jedes Amateurfunkbandes (7.000–7.040, 14.000–14.070, 21.000–21.080 MHz). Der Start des Decoders schaltet auf CW; der Schalter **Browser — all signals** decodiert jedes CW-Signal zwischen 200 und 3000 Hz zugleich, eines je Zeile. Der **QRSS**-Grabber zeigt sehr langsame CW-Baken als Bild über Minuten; seine Liste **Band** stimmt auf die bekannten Fenster ab, das belebteste ist 10.140 MHz auf 30 m.

| Band | Fenstermitte (kHz) |
|---|---|
| 2200 m | 137.70 |
| 630 m | 476.10 |
| 160 m | 1837.90 |
| 80 m | 3569.90 (Knights: 3500.85) |
| 60 m | 5288.55 |
| 40 m | 7039.90 (Knights: 7000.85) |
| 30 m | 10140.00 — das belebteste |
| 20 m | 14096.90 |
| 17 m | 18105.90 |
| 15 m | 21095.90 |
| 12 m | 24925.90 |
| 10 m | 28125.70 |
| 6 m | 50294.30 |

### FLDIGI

Ein Fenster für viele Tastaturbetriebsarten: **Variant** wählen (Amateur RTTY, PSK31·63·125, Olivia/Contestia, FST4W, MFSK, MSK144, DominoEX, THOR, THROB, Hellschreiber, MT63, ALE 2G HAM, Packet, APRS), dann **Mode** oder Geschwindigkeit, wo die Variante mehrere hat. Wo es Anruffrequenzen gibt, eine in **Known frequency** wählen und **Tune** drücken; sonst das Signal im Wasserfall suchen und **⟳ Auto-tune Center** benutzen. Amateur RTTY, PSK und Olivia haben **Browser**, die jedes Signal im Durchlassbereich zugleich decodieren. Packet mit 300 Bd ist USB unter 30 MHz; 1200 Bd ist FM darüber, und APRS zeigt die Stationen auf einer Live-Karte.

| Variante | Mitte | Geschwindigkeit | Hinweise |
|---|---|---|---|
| Amateur RTTY | 1000 Hz | 45,45 Bd, 170 Hz Shift | ITA2; **RTTY Browser** |
| PSK31·63·125 (BPSK/QPSK) | 1000 Hz | 31,25 / 62,5 / 125 Bd | Varicode; **PSK Browser** |
| Olivia / Contestia | 1000 Hz | je nach Modus (Töne / Bandbreite) | starke FEC; **Olivia Browser** |
| FST4W | 1500 Hz | T/R 120–1800 s | Baken für schwache Signale |
| MFSK16·32·64 | 1500 Hz | je nach Modus | **MFSK Browser** |
| MSK144 | 1500 Hz | T/R 15 / 30 s | Meteorscatter |
| DominoEX, THOR | 1500 Hz | je nach Modus | inkrementelles FSK |
| THROB | 1500 Hz | 1, 2 oder 4 Bd | Tonpaare |
| Hellschreiber | 1500 Hz | je nach Modus | als Bild gezeichnet |
| MT63 | 750, 1000 oder 1500 Hz | MT63-500, -1000 oder -2000, kurzes oder langes Interleave | robust; MT63-1000 long ist am meisten verbreitet |
| ALE 2G HAM | 1625 Hz | 125 Bd | HFLINK-Kanäle |
| Packet / APRS | Töne 1200/2200 Hz, oder 1700 Hz bei 300 Bd | 1200 oder 300 Bd | AX.25; APRS mit Karte |

Kommt RTTY-Text verstümmelt heraus, zuerst **Invert mark / space** probieren: Amateur-RTTY und Maritime FSK lassen es aus, Wetter-RTTY und Naval RTTY brauchen es an (ihre Vorgaben erledigen das).

### SSTV, KW-Fax und NAVTEX

- **SSTV** — Bilder auf 14.230 MHz (die Hauptanruffrequenz), 14.233, 21.340, 28.680 sowie 7.171 und 3.845 MHz in LSB. Das Seitenband wird für Sie gewählt (LSB unter 10 MHz, USB darüber); **Mode** auf **Auto** lassen für Martin, Scottie und Robot.

| Modus | Bild | Dauer |
|---|---|---|
| Martin M1 / M2 | 320×256 farbig | 114 s / 58 s |
| Scottie S1 / S2 | 320×256 farbig | 110 s / 71 s |
| Scottie DX | 320×256 farbig | 269 s |
| Robot 36 / 72 | 320×240 farbig | 36 s / 72 s |

- **HF FAX** — eine Station (mehr als 20 weltweit, etwa DDH3/DDK3 Deutschland, SVJ4 Griechenland, JMH Japan) und eine Frequenz wählen, **▶ Tune** drücken; eine Tabelle **Next Transmissions** zählt bis zu den nächsten Sendungen herunter, gelb innerhalb von 3 Minuten und rot innerhalb von 30 Sekunden.
- **NAVTEX** — 518 kHz (international, Englisch), 490 kHz (national) und fünf KW-Kanäle (4209.5, 6314, 8416.5, 12579, 16806.5 kHz); **⇒ Tune & Set IF** drücken.

### SERVICES

Ein Fenster für die Utility-Dienste, mit einer Liste **Service**:

- **HFDL** — Meldungen zwischen Flugzeugen und Bodenstationen: Positionen, ACARS-Text, Anmeldungen. Bodenstation und Frequenz wählen, **⇒ Tune & Set IF** drücken und die 32-Sekunden-Squitter abwarten. Jede Zeile verlinkt das Flugzeug zu FlightAware, und **Map** zeigt die Flugzeuge, die eine Position gemeldet haben. Aus Europa tagsüber gut zu hören: 17967 und 21955 kHz.
- **Maritime FSK / SITOR**, **Weather RTTY** (der Deutsche Wetterdienst, DWD, auf 4583, 7646 und 10100.8 kHz) und **Naval RTTY**.
- **DSC** (Schiffsrufe), **Time Signals** (DCF77, MSF, RWM, WWV, WWVH), **HF Selcall**, **ALE 2G**, **AQC-ALE**, die **FSK-Betriebsarten** SITOR-A, ARQ-E und ARQ-E3, **STANAG 4285**, **MIL-STD-188-110A** und **3G ALE**.

| Dienst | Was Sie bekommen |
|---|---|
| Maritime FSK / SITOR | Verkehr der Küstenfunkstellen und Sicherheitsmeldungen: 2174.5 kHz, NAVTEX 518/490 kHz und die KW-SITOR-Kanäle (4210 bis 26100.5 kHz) |
| Weather RTTY | DWD-Vorhersagen auf Englisch (4583, 7646, 10100.8 kHz) und Deutsch (11039, 14467.3, 147.3 kHz), mit den nächsten Sendungen |
| Naval RTTY (PBB CARB) | die Kanalverfügbarkeitsaussendung der Königlich Niederländischen Marine, 18 Frequenzen von 2474 bis 20098 kHz |
| DSC | digitale Selektivrufe von Schiffen: Not-, Dringlichkeits-, Sicherheits- und Routinerufe mit Positionen |
| Time Signals | Datum und Uhrzeit von DCF77 (77.5 kHz) und MSF (60 kHz), WWV/WWVH (2.5–25 MHz) mit DUT1, RWM (4996, 9996, 14996 kHz) nur Zeittakt; ein bis zwei Minuten bei gutem Signal |
| HF Selcall | Selektivrufe von Codan, Barrett und anderen Land- und Seefunknetzen (CCIR 493-4) |
| ALE 2G, AQC-ALE, 3G ALE | automatischer Verbindungsaufbau von KW-Netzen |
| SITOR-A, ARQ-E, ARQ-E3 | FSK-Betriebsarten von Utility-Diensten |
| STANAG 4285, MIL-STD-188-110A | militärische Serial-Tone-Modems; STANAG 4285 findet Rate und Interleaver selbst |

Jeder Dienst setzt seine eigene Betriebsart und sein Filter und hat eine eigene Liste bekannter Frequenzen mit **⇒ Tune & Set IF**.

### Tipps

- Auf die Frequenz abstimmen, die das Feld des Decoders vorschlägt, in der gezeigten Betriebsart; die meisten Digitalbetriebsarten nutzen USB.
- NR, NB, NS, AN und AI erreichen die Decoder nie, und Decoder laufen weiter, während die Seite stumm ist; Sie können also den Lautsprecher abschalten und einen Decoder oder einen QRSS-Grab sammeln lassen.
- **Alt + Umschalt + R** liest decodierten Text vor.

### Decoder ID im Detail

**Decoder ID** ist standardmäßig aus und kostet nichts, solange es aus ist. Drücken Sie **On** und lassen Sie das Signal abgestimmt: etwa eine halbe Minute zeigt es *Listening…* mit einem Fortschrittsbalken, denn seine Zeitmessungen brauchen zwei vollständige FT8-Zyklen, dann nennt es die Betriebsart mit einer Sicherheitsangabe, grün über 75 %, bernsteinfarben über 50 %, orange darunter. Nehmen Sie eine orange Antwort als Hinweis. Daneben steht, was gemessen wurde: belegte Bandbreite, Tonabstand, Symbolrate, Burstlänge, das UTC-Raster, zu dem es passt, und der Signal-Rausch-Abstand. **Use** startet den Decoder und stellt den Empfänger darauf ein; für die Betriebsarten der Fenster FLDIGI und SERVICES wählt es auch die richtige Variante (RTTY, PSK31 oder Olivia; Weather RTTY; DSC). Weitere Kandidaten folgen nach **or**; ein Klick probiert einen davon. Ein kleines Zeichen bedeutet, dass die abgestimmte Frequenz eine bekannte Anruffrequenz dieser Betriebsart ist, was in die Rangfolge einging. Decoder ID wechselt den Decoder nie von selbst und schaltet sich aus, sobald ein Decoder startet.

### Der QRSS-Grabber im Detail

Der Grabber hat einen eigenen Bereich **QRSS** neben dem Spectrogram. **Show** öffnet ihn; wählen Sie ein Fenster unter **Band** und drücken Sie **Tune**, das dort abstimmt, den Empfänger auf CW schaltet und einen Durchlassbereich setzt, der gerade breit genug für den betrachteten Ausschnitt ist, sodass die Skala die wahre QRSS-Frequenz zeigt. **Speed** passt zur Punktlänge der Bake; **Centre** (100–3000 Hz) und **Span** (20, 50, 100 oder 200 Hz, anfangs 100 Hz) wählen den Ausschnitt; **Gain** (−10 bis +40 dB) hellt schwache Spuren auf; **Color** bietet Rainbow, Green und Grayscale; **Clear** löscht das Bild. Die Statuszeile darunter nennt die verwendete Auflösung (zum Beispiel `0.183 Hz/bin · 5.5 s window`) und die Spaltenrate.

So liest man es: ein gleichmäßiger Träger zeichnet eine gerade Linie; langsames Morse zeichnet ihn als kurze und lange Striche, von links nach rechts gelesen; gekrümmte oder wandernde Spuren sind der Oszillator einer Bake, der sich erwärmt oder abkühlt, oft das, woran regelmäßige Beobachter eine Station erkennen; senkrechte Streifen über den ganzen Ausschnitt sind Störknacke oder örtliches Rauschen. Haben Sie Geduld: bei QRSS 30 dauert eine Spalte 5,5 Sekunden, ein Rufzeichen kann also zehn Minuten oder länger brauchen, um den Bildschirm zu durchqueren. Eine breite Spanne bei langsamer Geschwindigkeit ist die schwerste Kombination für Ihren Rechner; auf einem bescheidenen nehmen Sie lieber 50 Hz.

### HF FAX im Detail

Die meisten Faxstationen nutzen die mit ★ markierten Vorgaben: **LPM** 120 (Zeilen pro Minute), **IOC** 576 (Modulationsindex) und **Shift** 800 Hz; ändern Sie sie nur für eine Station, von der bekannt ist, dass sie andere nutzt. Zwei Lampen unter dem Bild zeigen Start- und Stopptöne: **300 Hz phasing** leuchtet cyan am Anfang einer Karte, **450 Hz stop** rot am Ende, und **[PHASING]** im Kopf bedeutet, dass der Decoder auf eine neue Karte eingerastet ist. Das Bild rollt nach oben, die neueste Zeile steht also immer unten.

### Gute Gewohnheiten mit den Decodern

- FT8, FT4, FT2, JS8 und WSPR hängen von der Uhr Ihres Rechners ab, nicht der der Station: halten Sie sie mit der Internetzeit (NTP) synchron. Eine Uhr, die ein paar Sekunden falsch geht, genügt, um das Decodieren zu beenden.
- Die Decoder laufen weiter, während die Seite stummgeschaltet oder von der Rauschsperre geschlossen ist, und die Rauschregler erreichen sie nie. Die eine Anzeige, die dem Gehörten folgt, ist der Audio-Analysator, der den gefilterten Ton zeigen soll.
- Es läuft immer nur ein Decoder, aber der QRSS-Grabber kann daneben laufen.
- Ein laufender Decoder hält seine Betriebsart und seinen Durchlassbereich, während Sie abstimmen; wenn Sie ihn ausschalten, kehren Betriebsart und Durchlassbereich zur Vorgabe des Bandplans für die Frequenz zurück.
- Wenn viele Hörer gleichzeitig decodieren, wird auf der Station nichts langsamer: die Decoder arbeiten im Browser jedes Hörers (DRM und RADE auf dem Server).

### Die Ausgabe der Decoder lesen

**FT8, FT4 und FT2.** Jeder Zyklus bringt einen Schwung Nachrichten. Eine typische, `CQ DX AA1BB FN31`, ist ein CQ-Ruf von AA1BB aus dem Locatorfeld FN31, der nach entfernten Stationen fragt. Eine lange Nachricht endet mit „…": ein Klick auf ihre Zeile öffnet sie ganz, ein weiterer schließt sie. Das Feld **Farthest** zeigt die größte in dieser Sitzung decodierte Entfernung in Kilometern.

**JS8** hat zwei Listen. *Noch eintreffende Nachrichten* stehen oben in Grün mit blinkendem Cursor: eine JS8-Nachricht kann vier Zyklen brauchen, eine ganze Minute bei Normal, dort baut sich also ein Satz auf. *Abgeschlossene Nachrichten* füllen die Hauptliste mit der Tonfrequenz, dem SNR (in einer Referenzbandbreite von 2500 Hz) und dem Text, Rufzeichen in Grün. `SV1BTL KM17: HB` ist ein Heartbeat, eine Station, die meldet, dass sie auf Sendung ist; `KN4CRD: K0OG SNR -05` ist eine gerichtete Nachricht, KN4CRD sagt K0OG, dass er ihn mit −5 dB hört. Eine abgedunkelte, kursive Nachricht lief ab, bevor ihr letzter Teil eintraf: der Text ist echt, kann aber abgeschnitten sein. JS8 hat fünf Geschwindigkeiten (Slow 30 s, Normal 15 s, Fast 10 s, Turbo 6 s, Ultra 4 s); fast alle Aktivität ist bei Normal, und JS8 ist viel ruhiger als FT8, geben Sie ihm also fünf oder zehn Minuten auf 7,078 oder 14,078 MHz, bevor Sie entscheiden, dass etwas nicht stimmt. Lassen Sie **Sync offset** auf **Auto**.

**WSPR.** Jeder Spot zeigt die gerade UTC-Minute, das Rufzeichen, das Locatorfeld des Senders, seine Leistung in dBm, die genaue Tonfrequenz im WSPR-Durchlassbereich und das SNR. Der erste Platz beginnt bei der nächsten geraden UTC-Minute, eine kurze Wartezeit nach dem Einschalten ist also normal, und die Uhr des Rechners muss auf etwa eine Sekunde genau mit UTC gehen.

**CW.** Der Kopf des Panels nennt den Ton des Signals in Hz und die geschätzte Geschwindigkeit, zum Beispiel `≈ 700 Hz · 22 WPM`, oder *scanning…*, solange kein Signal gefunden wird. Auf einem leeren Kanal wird nichts gedruckt, denn reines Rauschen ergibt keinen klaren Unterschied zwischen getasteter und ungetasteter Zeit. Geschwindigkeiten von etwa 8 bis 40 WPM werden mitgelesen, Farnsworth-Gebung eingeschlossen, und ein Signal, das schwindet und zurückkommt, wird weitergelesen. Der Regler **Pitch** stellt den Ton von 500 bis 800 Hz ein (600 Hz, bis Sie ihn ändern), **Save** schreibt den Text in eine Datei. Der Decoder bevorzugt ein sauberes Signal; starke Signale in der Nähe können ihn verwirren. Der **CW Browser** hält den Empfänger während des Laufs auf USB mit einem Filter 200–3000 Hz und gibt Ihnen beim Ausschalten Ihre eigene Betriebsart und Ihr Filter zurück.

**NAVTEX.** Jede Nachricht ist von `ZCZC` und `NNNN` eingerahmt. Die vier Zeichen nach `ZCZC` geben den Stationsbuchstaben, das Thema (`A` sind nautische Warnungen) und eine laufende Nummer an, `ZCZC MA12` ist also Nachricht 12 der Station M, eine nautische Warnung. Die Sendeplantabelle zeigt den Buchstaben jeder Station, ihre nächste Sendung und einen Countdown, bernsteinfarben innerhalb von 2 Minuten und rot innerhalb von 30 Sekunden. Auf 518 und 490 kHz beträgt die Reichweite typisch 200 bis 400 Seemeilen; die KW-Kanäle reichen viel weiter.

**SSTV.** Die Statuszeile sagt, was der Decoder tut:

| Status | Bedeutung |
|---|---|
| `Waiting for VIS / AUTO lock` | hört zu; noch nichts erkannt |
| `Martin M1? verifying sync…` | ein Kandidat wird an den nächsten Zeilen geprüft |
| `Martin M1 lock (VIS)` | eingerastet über den Bildkopf |
| `Martin M1 lock (AUTO)` | eingerastet über das Timing der Synchronimpulse |
| `Martin M1 lock (MANUAL)` | mit **⏺ Force** gestartet |
| `Candidate rejected (no sync)` | der Kandidat ist durchgefallen; normal bei Rauschen |
| `— sync lost, resetting` | das Signal verschwand mitten im Bild |
| `Frame complete` | das ganze Bild wurde empfangen |

Ein richtig abgestimmtes Bild hat seine Synchronimpulse bei 1200 Hz und seinen Inhalt zwischen 1500 Hz (schwarz) und 2300 Hz (weiß). Sehen Sie ein Bild im Wasserfall, aber der Decoder rastet nicht ein (eine ungewöhnliche Betriebsart, ein schwaches Signal, ein verpasster Kopf), wählen Sie die Betriebsart von Hand und drücken Sie **⏺ Force**: das Bild beginnt bei Ihrem Klick und rastet trotzdem auf einen echten Synchronimpuls ein, wenn es einen findet. Ein Seitenbandwechsel von Hand löscht das Bild und beginnt neu.

Vollständiges Kapitel: [Decoder](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/DECODERS.md)

## 11. RADE und DRM

### FreeDV RADE

**RADE** ist die Digitalsprache von FreeDV: klare Sprache aus schwachen KW-Signalen in etwa 1,5 kHz. Beide Versionen werden auf dem Stationsserver von einem kleinen Helfer decodiert, den `install_rade.sh` installiert (der Installer bietet ihn an):

- **RADE2** — RADE V2, die stabile Betriebsart von FreeDV 3.0 und später, immer USB. Es spielt bis etwa −6 dB SNR weiter.
- **RADE1** — RADE V1: der erste Druck in USB, wie in FreeDV auf jedem Band der Standard; der zweite in LSB, für eine Station, die noch dort sendet; der dritte schaltet es aus.

Die Taste drücken und die Station auf ihrer USB-Frequenz abstimmen (auf 40 m 7.174 MHz). Das Feld zeigt, wann der Decoder synchron ist, und den Signal-Rausch-Abstand. Bei V2 erscheint ein Hinweis **Tune up / Tune down 62 Hz**, wenn die Frequenz um einen Träger daneben liegt. Jede andere Betriebsartentaste schaltet RADE aus. Die Liste **FreeDV Reporter** zeigt die Stationen, die gerade in der Luft sind; ein Klick auf eine stimmt dorthin ab und wählt die richtige RADE-Version von selbst. V1- und V2-Sprache kommen mit gleichem Pegel heraus. Das Feld zeigt auch die aus den Durchgängen gelesenen Rufzeichen (*Heard RUFZEICHEN · SNR · Zeit UTC*).

Der Sysop hält die Decoder aktuell mit `./install_rade.sh`, `./update_rade.sh` (nur V2) oder der Taste **SOFTWARE UPDATE** im Dashboard; System Health zeigt, ob V1 und V2 bereit sind. Ist **FreeDV Reporter, receive only** unter System Health angekreuzt, steht die Station auf qso.freedv.org als reine Empfangsstation: eine Zeile für jede Frequenz, auf der Hörer RADE decodieren, höchstens 4, mit den gehörten Rufzeichen.

Vollständiges Kapitel: [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RADE_README.md)

### NORA V2

**NORA V2** ist ein neuronales Digital-Voice-Verfahren von Pieter Ibelings, N4IP: Sprache aus schwachen KW-Signalen in weniger als 1 kHz in USB. Es wird in Ihrem eigenen Browser decodiert, nicht auf dem Server, die Station muss dafür also nichts installieren.

Drücken Sie **NORA** neben der Überschrift Mode (oder wählen Sie **Nora v2** in der Decoder-Liste, nach DRM) und stimmen Sie auf die Frequenz der Station ab (auf 40 m 7,177 MHz); der Decoder findet sie bis etwa 150 Hz daneben. Beim ersten Mal lädt der Browser den Decoder (etwa 7 MB, für spätere Besuche aufbewahrt). Das Panel zeigt, wann der Decoder synchron ist, den Rauschabstand und die gehörten Rufzeichen. **NORA Map** listet die NORA-Stationen, die gerade senden, von hamdv.rfcake.com; **RADE too**, standardmäßig angehakt, fügt die RADE-Stationen hinzu, und ein Klick auf eine Frequenz stimmt dorthin ab und startet den passenden Decoder.

Ist **NORA map (hamdv.rfcake.com), receive only** unter System Health angehakt, erscheint die Station auf dieser Karte als reine Empfangsstation, solange Hörer NORA V2 decodieren, wie bei FreeDV Reporter. Es ist standardmäßig aus und von FreeDV Reporter getrennt.

Vollständiges Kapitel: [RADE README — NORA V2](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RADE_README.md#nora-v2)

### Mondrian

**Mondrian**, vom selben Autor, ist die breitere Betriebsart: 2,3 kHz in USB (350–2650 Hz), mit besserem Klang, wenn Platz und ein gutes Signal da sind. Drücken Sie **MOND** neben **NORA** (oder wählen Sie **Mondrian** in der Decoder-Liste) und stimmen Sie auf die Frequenz der Station ab; der Decoder findet sie bis etwa 200 Hz daneben. Es wird in Ihrem Browser mit den Gewichten von Mondrian Lite decodiert (3,2 MB, einmal geladen) und teilt sich das Fenster von NORA, die Liste **NORA Map** und den Karteneintrag.

Vollständiges Kapitel: [RADE README — Mondrian](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RADE_README.md#mondrian)

### PACE V1

**PACE V1**, vom selben Autor, ist die Betriebsart für schwache Signale: ein einziger Träger, nur 600 Hz breit, in USB (1200–1800 Hz), mit dem in den Tests des Autors bei −8 dB noch die meisten Wörter durchkommen. Drücken Sie **PACE**, die zweite Taste neben der Überschrift Mode, nach AUTO (oder wählen Sie **PACE v1** in der Decoder-Liste), und stimmen Sie genau auf die Frequenz der Station ab; der Decoder findet sie bis etwa 50 Hz daneben. Es wird in Ihrem Browser mit den Gewichten des Autors decodiert (6,9 MB, einmal geladen) und teilt sich das Fenster von NORA, die Liste **NORA Map** und den Karteneintrag (Betriebsart PACEV1).

Vollständiges Kapitel: [RADE README — PACE V1](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RADE_README.md#pace-v1)

### AUTO

**AUTO**, die erste Taste neben der Überschrift Mode (auch auf `/mobile`), startet selbst den richtigen Digital-Voice-Decoder. Es sieht nach, welche Stationen die NORA map und der FreeDV Reporter bis 300 Hz neben der Frequenz melden (Zeilen der letzten 15 Minuten; `/mobile` nutzt nur die NORA map), bevorzugt die Station, die gerade oder zuletzt gesendet hat, startet ihren Decoder und stimmt auf die Station ab. Ein Abstimmen von Hand bis 300 Hz daneben wird zur Station zurückgeholt; ist nichts gemeldet, wird der Empfänger auf USB gestellt, und die Taste wird orange. Eine Station leicht neben der Frequenz wird dort empfangen, wo sie ist, nur für diesen Durchgang: die angezeigte Frequenz bewegt sich nicht. Drücken Sie **AUTO** noch einmal, um es auszuschalten; der Decoder läuft weiter.

Vollständiges Kapitel: [RADE README — AUTO](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RADE_README.md#auto)

### Eine Digitalsprach-Betriebsart wählen

| Betriebsart | Breite auf USB | Decodiert | Gefunden neben der Frequenz | Am besten für |
|---|---|---|---|---|
| **RADE V1** | etwa 1500 Hz (Filter 700–2200 Hz) | auf dem Server | rastet in etwa 1,5 s ein | die FreeDV-Stationen der meisten Funkamateure |
| **RADE V2** | etwa 800 Hz (Filter 1040–1930 Hz) | auf dem Server | etwa ±30 Hz; einen Träger daneben gibt das Panel einen 62-Hz-Hinweis | schwache Signale, bis etwa −6 dB SNR |
| **NORA V2** | etwa 800 Hz (1100–1900 Hz) | im Browser | etwa ±150 Hz | schmale, robuste Sprache |
| **Mondrian** | 2,3 kHz (350–2650 Hz) | im Browser | etwa ±200 Hz | den besten Klang, wenn Platz und ein gutes Signal da sind |
| **PACE V1** | 600 Hz (1200–1800 Hz) | im Browser | etwa ±50 Hz | die schwächsten Signale, die meisten Wörter noch bei −8 dB |

Alle werden im oberen Seitenband empfangen; nur eine RADE-V1-Station, die noch in LSB sendet, braucht einen zweiten Druck auf **RADE1**. Wenn Sie die Betriebsart nicht kennen, findet **AUTO** sie aus den Stationslisten.

### Verlustfreier Ton für jeden Sprachdecoder

Digitalsprach-Decoder brauchen das Signal genau so, wie es empfangen wurde. Jeder von ihnen bekommt verlustfreien FLAC-Ton, nie Opus: solange ein Sprachdecoder läuft (RADE V1, RADE V2, NORA V2, Mondrian oder PACE V1), teilt die Seite dem Server mit, dass sie kein Opus nimmt, und der Server hält diesen Hörer auf FLAC, auch auf einer Station, deren `audio_compression` auf `"opus"` steht, und C-QUAM kann ihn währenddessen nicht auf Opus umschalten. Stoppt der Decoder, kehrt der Hörer zur Einstellung der Station zurück. Der Sysop muss nichts einstellen.

### Die Decoder vom 1. Januar 2027

Der Autor von PACE und Mondrian, Pieter Ibelings (N4IP), hat am 1. Januar 2027 beide Empfänger verbessert, und diese Station nutzt die neuen Versionen. Das Signal, die Gewichte und die Art, wie die Seite sie nutzt, sind unverändert, alte und neue Stationen arbeiten also zusammen, und die Browser holen die neuen Decoder von selbst.

- **PACE V1 1.0.4** hat weniger Aussetzer nach verlorenem Ton (eine Soundkarte oder ein ausgelasteter Rechner, der ein paar Millisekunden verliert oder hinzufügt), bei starken Echos und wenn ein Empfangsfilter in das Signal schneidet. Der Autor verlangt ein Filter, das mindestens 1100 bis 1900 Hz durchlässt; die Taste **PACE** setzt genau diesen Durchlassbereich, wenn Sie ihn also von Hand verengen, gehen Sie nicht darunter.
- **Mondrian** findet nun gleichmäßige Träger auf dem Signal (ein Rundfunksender, jemand, der abstimmt) und entfernt bis zu vier gleichzeitig, und es begrenzt Störknacke. In einem Test mit zwei starken Trägern auf einem Mondrian-Signal rastete der alte Empfänger nur ein Fünftel bis ein Drittel der Zeit ein und las kein Rufzeichen; der neue behielt die ganze Sprache und das Rufzeichen.

### Das RADE-Panel und die Rufzeichen

| Lampe | Bedeutung |
|---|---|
| rot, *Connecting to sidecar…* | der RADE-Helfer der Station ist nicht erreichbar (Port 9012) oder läuft nicht |
| gelb, *Searching for signal…* | der Helfer ist verbunden, aber noch kein RADE-Rahmen gefunden |
| gelb, *V2 signal ~62 Hz off — tune up / down* | nur RADE V2: die Station liegt einen Träger daneben; die Taste **▲ / ▼ 62 Hz** stimmt nach |
| grün, *Synced · SNR x.x dB* | decodiert: die Sprache spielt |

FreeDV sendet das Rufzeichen des Funkers bei jedem Durchgang: RADE V1 am Ende des Durchgangs, RADE V2 alle paar Sekunden währenddessen. Ein Rufzeichen wird nur angezeigt, wenn es fehlerfrei decodiert, bei einem schwachen oder schwindenden Signal bringen manche Durchgänge also keines. Mit RADE V2 beginnt jeder Durchgang 2 bis 3 Sekunden später, weil V2 das Signal festhält, während es einrastet, und dann den Anfang des Durchgangs spielt. Unter etwa −2 dB SNR ist der Ton von V2 stumm, es sei denn, die letzten zwei Sekunden sehen nach echtem V2 aus; dann spielt er bis etwa −6 dB. Das hält verzerrten Ton von belebten LSB-Sprachfrequenzen fern, die in USB gehört werden. Wenn Sie einen Sprachdecoder ausschalten, kehren Betriebsart und Durchlassbereich zur Vorgabe des Bandplans zurück.

### Wenn Digitalsprache stumm bleibt

1. Prüfen Sie, dass jemand sendet: **FreeDV Reporter** und **NORA Map** zeigen, wer jetzt auf Sendung ist, und **AUTO** geht von selbst dorthin.
2. Prüfen Sie das Seitenband: jede Betriebsart hier ist USB; nur eine alte RADE-V1-Station braucht vielleicht RADE1 auf LSB.
3. Stimmen Sie genau genug ab: PACE auf etwa 50 Hz, RADE V2 auf etwa 30 Hz (oder drücken Sie die angebotene 62-Hz-Taste), NORA V2 auf etwa 150 Hz.
4. Geben Sie ihm Zeit: RADE V1 braucht bis zu 1,5 Sekunden zum Einrasten, RADE V2 2 bis 3 Sekunden, und die Browser-Decoder brauchen beim ersten Mal ihre Dateien (etwa 7 MB für NORA V2 und PACE, 3,2 MB für Mondrian).
5. Mondrian braucht seine ganzen 2,3 kHz und ein gutes Signal; bei einem schwachen versuchen Sie PACE oder RADE V2, wenn die Station sie anbietet.
6. Eine rote RADE-Lampe ist Sache des Sysops: System Health zeigt, ob RADE V1 und V2 bereit sind, und ein erneuter Start des Empfängers startet auch den RADE-Helfer.

### DRM

**DRM** (Digital Radio Mondiale) ist Digitalrundfunk auf Kurz- und Mittelwelle. Er wird auf dem Stationsserver decodiert und spielt deshalb in jedem Browser, auch xHE-AAC.

1. **DRM** drücken. Die Betriebsart zeigt DRM, und der Durchlassbereich deckt den ganzen 10-kHz-Kanal ab.
2. Eine Sendung im Auswahlfeld wählen und **⇒ Tune** klicken, oder selbst auf die Mitte eines DRM-Kanals abstimmen.
3. Auf die Lampen achten: Sobald **Audio** grün ist, kommt Ton.

Das Auswahlfeld zeigt den Plan des DRM Reception Project, stündlich erneuert, mit den auf diese Station gerichteten Sendungen zuerst. Das Feld zeigt die Synchronlampen (Signal, Time, Frame, FAC, SDC, Audio), **WMER** (ab etwa 10 dB wird der Ton decodiert), MER, SNR, Robustheitsmodus, Bandbreite, QAM, Schutz und Codec sowie Name, Sprache und Textnachricht des Senders. Solange DRM an ist, ist der eigene Ton des Empfängers stumm. Der Sysop baut den Decoder mit `./setup-drm.sh` und legt im Dashboard fest, wie viele DRM-Hörer gleichzeitig decodieren dürfen (1–20).

| Lampe oder Wert | Bedeutung |
|---|---|
| **Signal, Time, Frame, FAC, SDC, Audio** | die Sync-Lampen: grün OK, bernsteinfarben Datenfehler, rot CRC-Fehler, grau nicht vorhanden; Ton kommt, wenn **Audio** grün ist |
| **WMER** | der Wert, der das Decodieren vorhersagt: ab etwa 10 dB wird der Ton decodiert |
| **MER, SNR** | Modulationsfehlerverhältnis und Signal-Rausch-Abstand, in dB |
| **Mode, BW, QAM, Prot** | Robustheitsmodus (A–E), Kanalbandbreite, Konstellation und Schutzstufen |
| **Codec** | AAC, AAC+SBR oder xHE-AAC, wie die Station es signalisiert |

Bei einem schwachen oder schwindenden Signal klingt ein beschädigter Rahmen in einen kurzen Hall und Stille aus statt in einen Rauschstoß, und der Decoder rastet von selbst wieder ein, wenn das Signal zurückkommt. „No decoder on the server for …" heißt, dass diese Station diesen Codec nicht decodieren kann. Für Sysops: `./setup-drm.sh` baut den Decoder (die Installer führen es aus und `update.sh` bietet es an), der Helfer startet und stoppt mit dem Empfänger, und `DRM_ENABLED=0` vor dem Startskript schaltet ihn ab.

Vollständiges Kapitel: [Decoder](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/DECODERS.md)

## 12. Receive Diversity, KiwiSDR-Software, Transceiversteuerung

### Receive Diversity

Kombinieren Sie Ihren Empfänger mit einem zweiten Empfänger anderswo und hören Sie jeweils den, der gerade das bessere Signal hat. Wenn ein Standort in einen Schwund fällt, ist es der andere meistens nicht. Es ist eine Auswahl, mit kurzer Überblendung bei jedem Wechsel, und die Sprachlautstärke wird angeglichen, damit ein Wechsel nicht springt.

1. Das Feld **Receive Diversity** unter den Decoderfenstern öffnen.
2. Den Typ des zweiten Empfängers wählen: **PhantomSDR+** (`host:9000`), **KiwiSDR** (`host:8073`), **UberSDR** (sein normaler Web-Port) oder **WebSDR** (`host:8901`).
3. Seine Adresse eingeben oder eine gespeicherte wählen und **Start** drücken.
4. Den eigenen Empfänger wie gewohnt abstimmen; der zweite folgt Frequenz, Betriebsart und Durchlassbereich.

Alles läuft im Browser des Hörers; nur ein WebSDR als Partner braucht das WebSDR-Relay der Station. Sie hören ein bis drei Sekunden hinter der Echtzeit, und die Decoder benutzen weiter den lokalen Empfänger. Was Sie gewinnen, ist Kontinuität auf einem flatternden Pfad und oft weniger lokales Rauschen, kein stärkeres Signal.

**Das Panel lesen.** Neben dem Titel sagt ein Wort, wo Sie stehen: `off` (grau), `Please wait…` (bernsteinfarben: verbindet, oder verbunden und richtet noch aus), `Ready` (grün: verbunden, eingerastet und folgt dem besseren Standort) oder der eigene Fehler des anderen Empfängers in Rot, was heißt, dass er gescheitert ist und sich nicht von selbst erholt. Bernstein heißt weiter warten, Rot heißt die Meldung lesen. Ein farbiger Punkt zeigt, welchen Standort Sie hören: grün für Ihren eigenen Empfänger, cyan für den anderen. Die kleine Tabelle darunter zeigt:

| Zeile | Bedeutung |
|---|---|
| **link** | die Verbindung zum zweiten Empfänger; `ready` ist das Ziel, ein Fehler zeigt den Fehlertext des anderen Servers |
| **aligned** | die gemessene Verzögerung zwischen den beiden Strömen, sobald sie zusammen eingerastet sind, oder `searching` |
| **corr** | wie stark die beiden Ströme übereinstimmen, aussagekräftig nach der Ausrichtung |
| **remote audio** | Ton, der vom zweiten Empfänger ankommt; `none` in Bernstein heißt, nichts wird decodiert |
| **SNR local / remote** | die beiden verglichenen Signal-Rausch-Werte |
| **switches** | wie oft der Standort gewechselt wurde |

Die Ausrichtung dauert etwa 15 Sekunden und ist normal: die beiden Ströme werden über ihre Tonhüllkurven abgeglichen, und eine zweite Messung muss mit der ersten übereinstimmen, bevor dem Ergebnis vertraut wird. Sie braucht an beiden Enden ein Signal; unter etwa 10 dB SNR an einem Standort bleibt sie bei `searching`, und ein Band mit nur Rauschen richtet sich nie aus.

**Remote SNR trim.** Dieser Regler gewichtet die Wahl zwischen den beiden Standorten; sonst ändert er nichts. Stimmen Sie beide auf ein gleichmäßiges Signal ab, warten Sie auf `aligned` und beobachten Sie die beiden SNR-Werte eine halbe Minute lang. **+15** erzwingt den entfernten Standort und **−15** Ihren eigenen: hören Sie jeden an, denn nur so hört man einen Standort allein. Zeigt der entfernte, sagen wir, 5 dB weniger, klingt aber genauso gut, stellen Sie **+5** ein. Ständiges Umschalten heißt, die Einstellung liegt zu nah am Gleichstand. Beginnen Sie bei 0 für ein anderes PhantomSDR-Plus und etwas über 0 für ein KiwiSDR oder UberSDR; brauchen Sie mehr als etwa ±8 dB, ist ein Empfänger für diesen Weg wirklich schlechter.

**Gespeicherte Empfänger.** Jede verwendete Adresse merkt sich Ihr eigener Browser, in einer Liste für jeden Empfängertyp; die Taste **☰** öffnet sie. Einträge lassen sich benennen, umsortieren und entfernen; **export** und **import** speichern die Listen als Datei, und **QR** zeigt sie als Code, den die Kamera eines Telefons in den Reiter **Div** von `/mobile` bringt.

**Wenn es nicht geht.** Verlässt `link` nie *connecting*, ist Adresse oder Port falsch (ein UberSDR nutzt seinen normalen Web-Port). Text nach einem Fehler kommt vom anderen Empfänger: ein voller Server, eine abgelehnte Sitzung oder einer, der keine fremden Clients annimmt; manche KiwiSDR brauchen ein Passwort. Kommt Ton an, richtet sich aber nie aus, hören die beiden Empfänger nicht dasselbe: versuchen Sie einen starken Rundfunksender. Diversity ist nicht kohärent (kein Phasen, kein Ausblenden), arbeitet nur mit zwei Empfängern, und in einer Stereo-Betriebsart wie C-QUAM läuft der Ton unverändert durch.

Vollständiges Kapitel: [Receive Diversity](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RECEIVE_DIVERSITY.md)

### KiwiSDR-Software

Mit `[kiwi_emulation] enabled = true` in der Konfiguration des Empfängers verbindet sich Software, die für KiwiSDR geschrieben ist — AetherSDR, kiwiclient, kiwirecorder und andere — direkt mit der Station, auf demselben Port, mit echtem Umstimmen, Wasserfall, S-Meter und IQ. Es ist aus, bis Sie es einschalten.

Geben Sie dem Client dieselbe Adresse und denselben Port, den die Hörer nutzen, ohne Pfad. Zum Beispiel mit kiwirecorder:

```bash
python3 kiwirecorder.py -s your.receiver.example -p 9000 -f 7100 -m lsb --tlimit=30
python3 kiwirecorder.py -s your.receiver.example -p 9000 -f 6030 -m iq --tlimit=30
```

Ein Kiwi-Client klingt dünner als die Webseite, weil die Seite den Ton im Browser neu aufbaut (Bass, Präsenz, Kompressor und der Lautstärkeregler). `audio_gain = 55.0` unter `[kiwi_emulation]` schließt die Lücke nur für Kiwi-Clients; beginnen Sie bei 55 bis 60 dB und wählen Sie nach Gehör. Das Kiwi-S-Meter bildet das eigene Instrument der Seite Stufe für Stufe nach, sodass ein Client und die Seite dasselbe Signal mit derselben Stärke zeigen.

Vollständiges Kapitel: [KiwiSDR-Client-Emulation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/Aether_config.md)

### Transceiversteuerung

Halten Sie Ihren eigenen Transceiver und einen Empfänger auf derselben Frequenz, Betriebsart und Filterbreite: am Knopf des Geräts drehen, und der Wasserfall folgt; auf ein Signal klicken, und das Gerät stimmt dorthin ab; der Empfänger kann beim Senden stumm schalten. Es bewegt nur Ihre eigene Hörsitzung. Drei Wege:

- **Desktop PhantomSDR+**, die Desktop-Anwendung für Linux und Windows, mit ihrem Menü **Rig**: eingebaute Unterstützung für Icom, Yaesu, Kenwood, Elecraft, FlexRadio und QRP Labs, mehr als 300 Geräte über Hamlib, rigctld oder flrig, und Icom LAN/WLAN. Version 7.0 steuert außerdem 24 ältere Icom-, Kenwood- und Yaesu-Geräte über ein CI-V- oder CAT-Kabel und zeigt Wasserfall und S-Meter des Geräts selbst, wo es diese sendet.
- Die Taste **TCI-CAT** auf der Empfängerseite: **TCI** für ExpertSDR, AetherSDR, Thetis oder jedes Hamlib-Gerät über die mitgelieferte Brücke, oder **Direct USB** direkt zum Gerät über sein USB-Kabel (Chrome, Edge, Opera oder Firefox 151+, auf einer https://-Seite), mit **CAT Sync**, **Split** und **Mute on TX**.
- Das **CATsync Tool**, ein eigenes Windows-Programm, das Frequenz und Betriebsart synchronisiert.

Auf der Empfängerseite kann **Direct USB** den Transceiver auch ein- und ausschalten, und bei einem Icom, das sein Scope sendet (das IC-7300 und andere), zeigt ein Schalter **Rig scope** dieses Scope als Wasserfallstreifen unter dem des Empfängers, auf denselben Frequenzen. **Split** lässt den Transceiver, wo er ist, während Sie die Seite abstimmen, und **Mute on TX** schaltet die Seite stumm, während Sie senden. Filterbreite und Stummschaltung beim Senden funktionieren auch an KiwiSDR-, WebSDR- und UberSDR-Empfängern und an jedem PhantomSDR-Plus-Empfänger ab Version 4.1.0; an einem älteren PhantomSDR-Plus folgen Frequenz und Betriebsart weiterhin, das Filter nicht.

### Direct USB im Detail

**Direct USB** spricht über das USB-Kabel mit dem Transceiver, über das Web Serial des Browsers; auf Ihrem Rechner läuft sonst nichts. Es braucht Chrome, Edge, Opera oder Firefox 151 oder neuer auf einem Desktop-Rechner (Safari und Telefonbrowser haben kein Web Serial) und eine `https://`-Seite, oder `http://localhost` auf dem Stationsrechner; auf einer einfachen `http://`-Adresse ist die Taste mit dem Grund ausgegraut. Unter Linux muss Ihr Benutzer in der Gruppe `dialout` sein.

1. Öffnen Sie **TCI-CAT** und wählen Sie **Connection: Direct USB**.
2. Wählen Sie das **Rig** (54 Modelle nach Hersteller, oder *Other CI-V rig* / *Other Kenwood-compatible rig*). Seine übliche **Baud**-Rate und bei einem Icom seine **CI-V**-Adresse (`94` für das IC-7300) werden eingetragen; gleichen Sie sie mit dem Menü des Transceivers ab.
3. Klicken Sie auf **Choose port…** und wählen Sie den Port des Transceivers; der Browser merkt ihn sich für diesen Empfänger.
4. Schalten Sie **CAT Sync** ein: der Port öffnet, und die Seite geht auf Frequenz, Betriebsart und Filter des Transceivers.

| Was | Wie es folgt |
|---|---|
| Transceiver → Seite: Frequenz | nur die Skala bewegt sich; Zoom und Helligkeit bleiben, und der Wasserfall rollt nur, wenn die Frequenz außerhalb des Bildschirms liegt |
| Transceiver → Seite: Betriebsart und Filter | USB, LSB, CW, AM, FM (Datenbetriebsarten als USB oder LSB); der Durchlassbereich übernimmt die Filterbreite des Transceivers. Ein laufender Decoder behält seine eigenen |
| Seite → Transceiver | Eintippen einer Frequenz, ein Lesezeichen, ein Klick in den Wasserfall, ein Ziehen des Durchlassbereichs und jeder Betriebsartwechsel bewegen den Transceiver; bei einem Icom wird das nächste von FIL1/FIL2/FIL3 gewählt, die eigenen Breiten des Transceivers werden nie geändert |
| Nicht unterstützt | VFO B, RIT/XIT und Transverter-Ablagen; **Split** verhindert nur, dass die Seite den Transceiver bewegt |

**DTR** und **RTS** bleiben aus: an vielen CAT-Kabeln tasten sie den Sender oder setzen den Transceiver zurück. Der Port öffnet von selbst nur, solange CAT Sync an ist, das Öffnen des Fensters nimmt den Transceiver also nie WSJT-X oder einem Logbuch weg; **Disconnect** gibt ihn für sie frei. Ziehen des Kabels zeigt *Link lost*, und Wiedereinstecken verbindet neu. Bei einem IC-705 oder IC-905 wählen Sie *Serial Port A (CI-V)*, bei einem IC-7610 oder IC-9700 den *Enhanced*-Port; antwortet der gewählte Port nicht, versucht die Seite den anderen. Unter Windows öffnet die Seite kein IC-705, weil der Treiber von Icom den Browser einfriert; nutzen Sie dort TCI mit der Hamlib-Brücke oder Desktop PhantomSDR+. Yaesu-Geräte und Icoms, die kein Scope senden, zeigen statt des Scope-Streifens einen Balken **Rig S-meter**.

| Meldung | Was zu tun ist |
|---|---|
| *Could not open the port* | das andere Programm schließen, das ihn hält; unter Linux `sudo usermod -aG dialout $USER`, dann ab- und wieder anmelden |
| *The rig did not answer at any usual speed* | der Transceiver ist aus, oder **CI-V** oder der Typ ist falsch; **⏻ Power on**, wenn er aus ist |
| *The rig answers only at 19200 baud* | die CI-V USB Baud Rate des Transceivers auf 115200 stellen, damit sein Scope mit voller Geschwindigkeit läuft |
| Die Skala springt hin und her | ein anderes Programm (Desktop PhantomSDR+, ein Logbuch) synchronisiert den Transceiver ebenfalls; immer nur eines verwenden |

Vollständiges Kapitel: [Transceiversteuerung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RIG_CONTROL.md)

## 13. Schutz der Station

### Verbindungsgrenzen

Ein öffentlicher Empfänger kann von einer Adresse überflutet werden, die viele Sitzungen öffnet. Drei Ebenen schützen ihn:

1. **Der Empfänger** — Grenzen pro Adresse unter `[limits]` in seiner Konfiguration:

```toml
[limits]
per_ip=3            # Hörer gleichzeitig von einer Adresse
per_ip_sockets=0    # Sockets gleichzeitig; 0 heißt per_ip * 4 + 4
per_ip_rate=40      # neue Verbindungen pro Minute von einer Adresse
per_ip_ban_s=600    # Sekunden, die eine Adresse über der Rate abgewiesen wird
```

Alles ist aus, bis Sie es setzen; drei Hörer pro Adresse sind ein guter Anfang. Der eigene Rechner der Station wird nie begrenzt, und hinter `proxy.py` zählen die Grenzen die echte Besucheradresse.

2. **Der Kernel** — `setup-firewall.sh` fügt eine optionale nftables-Ebene hinzu, die eine Flut abwirft, bevor der Server ein Byte liest, und Sie nicht aus Ihrem eigenen Rechner aussperren kann.
3. **Der Browser** — ein abgewiesener Hörer erfährt, warum, und die Seite versucht es nicht von selbst erneut.

Die Sperren des Admin-Panels, einzelner Adressen und ganzer Netze, kommen hinzu.

**Was ein abgewiesener Hörer sieht.** Eine abgebrochene Tonverbindung beendet die Sitzung; nichts verbindet sich von selbst neu, mit Absicht. Ein Hörer, der von einem Limit abgewiesen wird (Schließcode 4003), sieht *This receiver refused the connection*, den Grund und den Hinweis, dass alle, die sich eine Internetverbindung teilen, als eine Adresse zählen. Ein Kick (Schließcode 4001) beendet die Sitzung einfach ohne Meldung: es ist der Sysop, der eine Sitzung beendet, keine Strafe, und ein Neuladen bringt den Hörer zurück. Ein **Ban** ist derselbe Kick mit einer Abweisung für 8, 16 oder 24 Stunden.

**Sehen, dass es wirkt.** `grep Refused spectrumserver.log` listet die abgewiesenen Adressen, höchstens eine Zeile pro Adresse alle fünf Sekunden, damit eine Flut die Festplatte nicht füllen kann. `sudo ./setup-firewall.sh --status` zeigt die Regeln der Kernel-Ebene, und `counter packets` jeder Regel ist die Zahl, die sie tatsächlich verworfen hat; alles null heißt, nichts wurde blockiert.

**Die Zahlen wählen.** Denken Sie daran, dass ein Klub, eine Schule, ein Büro oder ein Mobilfunknetz als eine Adresse erscheint und alle dahinter sich ein Kontingent teilen. Meldet ein Hörer, dass er sich nicht verbinden kann, prüfen Sie zuerst `grep Refused`.

Vollständiges Kapitel: [Verbindungslimits](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/CONNECTION_LIMITS.md)

### Thermal Guard

Ein WebSDR hält die CPU den ganzen Tag beschäftigt. Der Thermal Guard liest die CPU-Temperatur alle 2 Sekunden und steigt eine Leiter hinauf: warnen, drosseln (den CPU-Takt um 20 % senken), den Server anhalten und ihn neu starten, sobald die CPU 5 Minuten kühl geblieben ist. Die Schwellen werden aus Ihrer eigenen CPU abgeleitet.

| Modus | Warnt | Drosselt | Hält an | Startet neu |
|---|:--:|:--:|:--:|:--:|
| `log` (Standard) | ✓ | — | — | — |
| `throttle` | ✓ | ✓ | — | — |
| `stop` | ✓ | ✓ | ✓ | — |
| `stop+restart` | ✓ | ✓ | ✓ | ✓ |

Er wird im Modus `log` ausgeliefert, der nur in `crash.log` schreibt, was er getan hätte: Nichts ist geschützt, bis Sie einen Modus wählen. Erst mit `python3 thermal_guard.py --once` prüfen, ein paar Tage in `log` lassen, dann scharf schalten: Admin-Panel → **Settings** → **THERMAL GUARD** → **MODE** → `stop+restart`, der empfohlene Modus für eine öffentliche, unbeaufsichtigte Station. Nach zwei thermischen Stopps in einer Stunde startet er nicht mehr selbst neu und lässt den Server aus, damit Sie nachsehen.

**Wie er entscheidet.** Der Schutz vertraut nur echten CPU-Sensoren (`coretemp` bei Intel, `k10temp` oder `zenpower` bei AMD, `cpu_thermal` beim Raspberry Pi). Jede Schwelle liegt unter der kritischen Temperatur, die Ihre eigene CPU angibt:

| Ihre CPU meldet | warn (−12 °C) | throttle (−8 °C) | stop (−5 °C) | resume (−25 °C) |
|---|---|---|---|---|
| Intel, kritisch 100 °C | 88 | 92 | 95 | 75 |
| AMD Ryzen, kritisch 95 °C | 83 | 87 | 90 | 70 |
| Raspberry Pi, kritisch 85 °C | 73 | 77 | 80 | 60 |

Bei einem einzelnen heißen Messwert passiert nichts: warn und throttle müssen 30 Sekunden anhalten, stop 60 Sekunden, und ein Neustart wartet 5 Minuten unter der Resume-Temperatur.

**Testen.** Warten Sie nicht auf eine Hitzewelle, um zu erfahren, ob Ihr Stoppskript funktioniert. Tragen Sie unter **Settings → THERMAL GUARD → TEST TEMPERATURE** einen Wert über Ihrer Stopp-Schwelle ein (zum Beispiel 97 bei einem Intel), speichern Sie und beobachten Sie die Thermokarte des Dashboards und den Reiter CRASH. Im Modus `log` zeigt das die ganze Leiter ohne jedes Risiko; im Modus `stop+restart` hält der Server wirklich an und kommt etwa fünf Minuten nach dem Leeren des Feldes zurück, tun Sie es also, wenn niemand zuhört. **Leeren Sie das Feld danach**, sonst liest der Schutz weiter Ihre Zahl statt des Sensors.

**Es hinterher erfahren.** Der Schutz handelt, ohne zu fragen, und das ist auf einer unbeaufsichtigten Station der Sinn. Jede Aktion wird in `crash.log` geschrieben (Reiter CRASH); die Dashboard-Karte zeigt Temperatur, Stufe und die Stopps der letzten Stunde, die Seite Graphs den Verlauf des Ereignisses, und ein Alarm kann es Ihnen sofort sagen. `grep THERMAL crash.log`, wenn Sie sich anmelden: leer heißt, es gibt nichts zu wissen.

Vollständiges Kapitel: [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/THERMAL_GUARD.md)

### Statistik

Der optionale Statistikserver sammelt Hörerstatistiken für die öffentliche Seite **Statistics**; die Seite **Visitors** des Admin-Panels führt private Statistiken für den Sysop: Besucher, Sitzungen, Hörstunden, belebteste Stunden und Länder.

Vollständiges Kapitel: [Statistikserver](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_de.md)

## 14. Fehlerbehebung

### Für Hörer

| Problem | Versuchen Sie |
|---|---|
| Kein Ton | Starttaste drücken; prüfen, dass Browser-Tab und Rechner nicht stumm sind; auf ein starkes Signal klicken; eine andere Betriebsart versuchen; Seite neu laden (F5). |
| Verzerrter Ton | Lautstärke senken, die richtige Betriebsart nehmen (ein AM-Signal in AM), Filter enger stellen. |
| Ton setzt aus oder hinkt nach | Puffer eine Stufe höher; WLAN oder Kabel statt Mobilfunk; andere Tabs schließen. |
| Wasserfall bleibt stehen | Verbindung prüfen, andere Tabs schließen, Seite neu laden. |
| Ein Decoder zeigt nichts | Auf die Frequenz abstimmen, die sein Feld vorschlägt, in der gezeigten Betriebsart; bei FT8, FT4 und WSPR die Uhr des Rechners prüfen. |
| *Disconnected … without activity* | Der Time Limiter der Station; **Connect again** drücken. |
| *You disconnected* / *The sleep timer disconnected you* | Ihr eigenes **⏻ Disconnect** oder der Schlaf-Timer; **Connect again** drücken. |
| *This receiver refused the connection* | Die Verbindungsgrenze der Station (alle, die Ihren Internetanschluss teilen, zählen als eine Adresse) oder eine veraltete Seite; andere Tabs auf derselben Station schließen und neu laden. |

### Für Sysops

| Problem | Prüfen |
|---|---|
| Die Installation schlug fehl | `install.txt` lesen: Es zeigt, welcher Schritt fehlschlug und warum. Nach der Behebung den Installer erneut starten. |
| Der Empfänger startet nicht | `tail -f logwebsdr.txt`; ist der Empfänger eingesteckt? `./stop-websdr.sh`, dann das Startskript erneut. |
| Das Gerät wird nicht gefunden | Ab- und wieder anstecken; nach der Installation ab- und wieder anmelden (Gruppenrechte). Ein RTL-SDR darf nicht vom DVB-T-Treiber des Kernels belegt sein, ein RSP1A nicht vom Kerneltreiber msi2500; `logwebsdr.txt` zeigt, welchen Treiber das Startskript gewählt hat. |
| Keine Seite von anderen Rechnern | Die Firewall und die Weiterleitung des öffentlichen Ports (9000) am Router. |
| Port schon belegt | Ein anderes Programm oder eine zweite Kopie des Empfängers: `./stop-websdr.sh`, dann neu starten. |
| Kein OpenCL-Gerät | `clinfo` listet keines: das OpenCL-Paket des Grafiktreibers installieren oder mit `accelerator = "none"` laufen lassen. |
| Hohe CPU-Last, Ton fällt für alle aus | OpenCL nutzen; Zahl der Spot-Reporting-Slots senken; Thermal Guard und Seite Graphs prüfen. |
| Das Admin-Panel öffnet nicht | `sudo systemctl status phantomsdr-admin phantomsdr-proxy`; neu starten. |
| https funktioniert nicht | `bash setup-https.sh --status`; Ports 443 und 80 weitergeleitet, der DNS-Name zeigt auf Ihre Adresse. |
| Nach einem Update stimmt etwas nicht | `./update.sh --restore LAST` oder **⬆ SOFTWARE UPDATE… → Go Back…** im Dashboard. |
| Der Build bricht nach einem Update ab | Eine alte Installation braucht neuere Bibliotheken: `./install.sh` erneut ausführen. |

### Mehr für Hörer

| Problem | Versuchen Sie |
|---|---|
| **AI** pulsiert und nichts ändert sich | Es lädt beim ersten Mal sein Modul (etwa 1,3 MB); warten Sie ein paar Sekunden. |
| Sprache klingt mit AI „wässrig" | Senken Sie den AI-Regler; bei sehr schwachen Stationen hält eine geringere Stärke die Sprache natürlich. |
| Der Anfang der Wörter wird in FM abgeschnitten | Senken Sie die SQ-Schwelle oder schalten Sie SQ aus, während Sie eine schwache Station hören. |
| Die Taste **3D** oder der Ausbreitungsglobus fehlt | Ihr Browser hat kein WebGL2; aktualisieren Sie ihn oder schalten Sie die Hardwarebeschleunigung ein. |
| Es gibt keine Taste **IQ** | Die Station hat IQ für Hörer abgeschaltet. |
| IQ bleibt bei 12 kHz | Alle Plätze für das breitere IQ sind belegt; die Seite fragt alle 30 Sekunden erneut. |
| Die Anzeige **QUAM** wird nicht grün | Die Station ist normales AM, oder das Signal schwindet oder teilt sich den Kanal mit einer anderen Station; Stereo beginnt etwa 2 Sekunden nach dem Abstimmen. |
| RTTY-Text ist verstümmelt | Versuchen Sie **Invert mark / space**; Amateur-RTTY und Maritime FSK lassen es aus, Weather und Naval RTTY brauchen es an. |
| Keine Aktivitätsmarken | Schalten Sie sie in der Ecke des Spektrums ein und zoomen Sie auf 3,5 MHz oder weniger; eine ältere Station hat keine Marken. |
| Digitalsprache ist stumm | Siehe *Wenn Digitalsprache stumm bleibt* in Kapitel 11. |
| FT8, FT4 oder WSPR decodieren nichts | Synchronisieren Sie die Uhr Ihres Rechners mit der Internetzeit. |

### Mehr für Sysops

| Problem | Prüfen Sie |
|---|---|
| Fedora oder openSUSE: Panel oder Proxy startet beim Booten nicht | SELinux verbietet systemd, Logs in Ihrem Home-Ordner zu öffnen: `./setup_admin.sh --selinux`, dann beide Dienste neu starten. |
| Fedora oder openSUSE: niemand von außen kann sich verbinden | firewalld verwirft den öffentlichen Port: `./setup_admin.sh --firewall`. |
| Das Panel bleibt *activating*, das Log sagt *address already in use* | Eine von Hand gestartete Kopie hält den Port: `./manage_admin.sh stop`, dann `sudo systemctl restart phantomsdr-admin phantomsdr-proxy`. |
| Der Wasserfall ist über den Proxy leer | `sdr_host` in `admin_config.json` muss `127.0.0.1` sein; starten Sie das Panel nach der Änderung neu. |
| **Kick** sagt *no connections* | `sudo setcap cap_net_admin+ep $(which ss)` |
| Der Status zeigt immer OFFLINE | Settings → SDR Process Name muss zu dem Namen passen, den `ps` zeigt. |
| Die Spot-Meldung startet nicht | Lesen Sie `autorun.log`: meist der fehlende Link `autorun/node_modules` (`ln -sfn ../frontend/node_modules autorun/node_modules`) oder ein fehlendes `taskset` (Paket util-linux). |
| Die Spot-Meldung läuft, decodiert aber nichts (`504`, `tap closed 1006`) | Der Audio-Abgriff erreicht den Empfänger nicht; legen Sie ihn in `autorun.json` fest mit `"server": { "host": "127.0.0.1", "port": <Ihr Port> }`, dann Stop und Start. |
| Telegram-Test: *Forbidden* | Öffnen Sie zuerst Ihren Bot und drücken Sie **Start**; verwenden Sie Ihre eigene Id von @userinfobot, nicht die des Bots. |
| E-Mail-Test: *Sender address rejected* | Tragen Sie eine volle Adresse in **FROM** ein oder machen Sie **USER** zu einer vollen Adresse. |
| Kein Alarm, als ein Empfänger stoppte | Es dauert etwa eine Minute (zwei Prüfungen), ein Alarm wiederholt sich höchstens alle 5 Minuten, und das Kästchen des Ereignisses muss angehakt sein. |
| RADE-Lampe für jeden Hörer rot | `ps aux | grep rade_helper`; starten Sie den Empfänger mit seinem Startskript erneut, das auch den Helfer startet; System Health zeigt, ob V1 und V2 bereit sind. |
| `lpcnet_demo: No such file or directory` | Der RADE-V1-Bau wurde nicht fertig: führen Sie `./install_rade.sh` erneut aus. |
| Ein neues Theme erscheint nicht im Panel | Starten Sie das Panel neu und laden Sie die Seite dann mit **Strg+F5** neu. |
| Die Seite Visitors ist leer | Sie liest `logs/users_*.jsonl`; prüfen Sie, dass diese Dateien für die gewählten Tage existieren. |

Vollständige Kapitel: [Installationsanleitung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/INSTALLATION.md), [Benutzerhandbuch](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/USER_GUIDE.md)

## 15. Die Befehle auf einen Blick

Aus dem Ordner `PhantomSDR-Plus` heraus ausführen.

### Installieren und einrichten

| Befehl | Was er macht |
|---|---|
| `bash install.sh` | vollständiger Installer für Ubuntu/Debian (`install_fedora.sh`, `install_arch.sh`, `install_opensuse.sh` für die anderen) |
| `bash configure-station.sh` | stellt die Stationsfragen erneut und schreibt jede Konfigurationsdatei neu |
| `bash configure-station.sh --show` | zeigt die aktuellen Antworten |
| `bash configure-station.sh --proxy-guide` | Anleitung für eine Station hinter Ihrem eigenen Reverse Proxy |
| `./add-receiver.sh` | fügt einen weiteren Empfänger hinzu |
| `./setup-rtlsdr.sh`, `./setup-rsp1a.sh`, `./setup-airspyhf.sh`, `./setup-fobos.sh`, `./setup-hackrf.sh`, `./setup-rx888-udev.sh` | installieren den Treiber eines Empfängers oder installieren ihn neu |
| `./install_rade.sh` | installiert oder aktualisiert die FreeDV-RADE-Decoder |
| `./setup-drm.sh` | baut den DRM-Decoder |
| `bash setup-https.sh` | richtet https:// mit Caddy ein (`--status` prüft es) |
| `bash setup-autostart.sh` | startet den Empfänger beim Hochfahren (`--status`, `--remove`) |

### Betrieb

| Befehl | Was er macht |
|---|---|
| `./start-rx888mk2.sh` (oder das Startskript Ihres Empfängers) | startet den Empfänger mit seinem Watchdog oder startet ihn neu |
| `./start-all.sh` | startet jeden Empfänger aus `receivers.toml` |
| `INSTANCE=vhf ./start-rtl.sh` | startet den in `instances/vhf/` eingerichteten zusätzlichen Empfänger |
| `./stop-websdr.sh` | hält jeden Empfänger an (`./stop-websdr.sh vhf` nur diesen) |
| `RADE_ENABLED=0 ./start-rx888mk2.sh` | startet ohne den RADE-Helfer (`DRM_ENABLED=0` ohne DRM) |
| `tail -f logwebsdr.txt` | verfolgt das Log des Empfängers |
| `./recompile.sh --both` | baut Server und Seite neu (`--backend`, `--frontend`) |

### Aktualisieren

| Befehl | Was er macht |
|---|---|
| `bash update.sh` | zeigt, was sich ändern würde, und fragt dann |
| `./update.sh --check` | nur Bericht (Exit 10 = ein Update wartet) |
| `./update.sh --apply --yes` | aktualisiert ohne Fragen; Ihre bearbeiteten Dateien bleiben |
| `./update.sh --restore LAST` | stellt die Version vor dem letzten Update wieder her |
| `./update.sh --from FILE` | aktualisiert aus einem heruntergeladenen `.zip`/`.tar.gz` oder Ordner |
| `./update_rade.sh` | aktualisiert den RADE-V2-Decoder (`--revert` setzt den vorherigen zurück) |

### Admin-Panel und Schutz

| Befehl | Was er macht |
|---|---|
| `./setup_admin.sh` | richtet das Admin-Panel ein |
| `./setup_admin.sh --sudoers` | erlaubt dem Panel, die Dienste der Station neu zu starten (einmal, vor dem Update aus dem Panel) |
| `sudo systemctl restart phantomsdr-admin phantomsdr-proxy` | startet Panel und Proxy neu; die Empfänger laufen weiter |
| `sudo journalctl -u phantomsdr-admin -f` | verfolgt das Log des Panels |
| `python3 thermal_guard.py --once` | zeigt, was der Thermal Guard misst, und seine Schwellen |
| `./setup-firewall.sh` | der optionale Flutschutz im Kernel (nftables) |
| `./waterfall.sh` | ändert den Standard-Mindestpegel des Wasserfalls |
| `./smeter_theme.sh` | wählt das Standardgesicht des S-Meters |

Vollständiges Kapitel: [Anhang](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/Appendix.md)

## 16. Mehr lesen

Die vollständige Dokumentation liegt auf GitHub, in sieben Sprachen: <https://github.com/sv1btl/PhantomSDR-Plus/tree/main/docs>

| Kapitel | Thema |
|---|---|
| [Installationsanleitung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/INSTALLATION.md) | Voraussetzungen, Installer, Konfiguration, Empfänger, Aktualisieren, Fehlerbehebung |
| [Admin-Panel](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/ADMIN_PANEL_SETUP.md) | jede Seite des Admin-Panels |
| [Benutzerhandbuch](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/USER_GUIDE.md) | jedes Bedienelement der Empfängerseite |
| [Decoder](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/DECODERS.md) | jeder Decoder, seine Frequenzen und Einstellungen |
| [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RADE_README.md) | FreeDV RADE V1 und V2 |
| [Mehrere Empfänger](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/MULTI_RECEIVER.md), [Zwei Rechner](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/TWO_COMPUTERS.md), [HTTPS](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/HTTPS.md) | größere Stationen und sicherer Zugang |
| [Receive Diversity](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RECEIVE_DIVERSITY.md), [Transceiversteuerung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RIG_CONTROL.md), [KiwiSDR-Emulation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/Aether_config.md) | Hören mit zwei Empfängern, mit dem eigenen Transceiver, mit KiwiSDR-Software |
| [Verbindungslimits](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/CONNECTION_LIMITS.md), [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/THERMAL_GUARD.md), [Statistikserver](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_de.md) | Schutz und Überwachung der Station |
| [Anhang](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/Appendix.md) | jeder Befehl in einer Tabelle |
