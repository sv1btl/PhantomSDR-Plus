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

Vollständiges Kapitel: [Zwei Rechner, eine Adresse](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/TWO_COMPUTERS.md)

### https://

Mit https:// zeigt der Browser das Schloss, und die Seite bekommt ihren besseren Tonweg (das AudioWorklet des Browsers braucht eine sichere Seite). Sie brauchen einen DNS-Namen und die Ports 443 und 80 zur Station weitergeleitet, zusätzlich zu 9000. Wählen Sie https in den Stationsfragen, oder auf einer laufenden Station:

```bash
bash setup-https.sh
bash setup-https.sh --status
```

Es installiert Caddy, das ein kostenloses Let's-Encrypt-Zertifikat holt und selbst erneuert, und übergibt die Besucher an `proxy.py` auf Port 9014. Die http-Adresse funktioniert weiter für websdr.org, Kiwi-Clients und Partner, die nur http können. Eine Station mit eigenem Reverse Proxy (nginx, Nginx Proxy Manager, Apache, Traefik) bekommt stattdessen mit `bash configure-station.sh --proxy-guide` eine Anleitung: die ganze Seite an `http://<dieser Rechner>:9014/` weiterleiten.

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

### Tastatur und Screenreader

Die Seite arbeitet mit NVDA, JAWS, Narrator, VoiceOver, TalkBack, Orca und ChromeVox; jedes Bedienelement hat einen gesprochenen Namen, und Fenster nehmen und geben den Fokus zurück. Kürzel, die überall gehen: **Alt + Umschalt + F** sagt Frequenz, Betriebsart und Bandbreite; **Alt + Umschalt + S** Signalstärke, SNR und Spitze; **Alt + Umschalt + R** liest den Text der Decoder vor; **Alt + Umschalt + C** liest neue Chatnachrichten; **Alt + Strg** öffnet den Ziffernblock; **Alt + Umschalt + D** öffnet Trennen und den Schlaf-Timer; **Alt + Umschalt + H** sagt die Kürzel. Die Tasten **l**, **u**, **a**, **q** und **f** wechseln die Betriebsart.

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

### DRM

**DRM** (Digital Radio Mondiale) ist Digitalrundfunk auf Kurz- und Mittelwelle. Er wird auf dem Stationsserver decodiert und spielt deshalb in jedem Browser, auch xHE-AAC.

1. **DRM** drücken. Die Betriebsart zeigt DRM, und der Durchlassbereich deckt den ganzen 10-kHz-Kanal ab.
2. Eine Sendung im Auswahlfeld wählen und **⇒ Tune** klicken, oder selbst auf die Mitte eines DRM-Kanals abstimmen.
3. Auf die Lampen achten: Sobald **Audio** grün ist, kommt Ton.

Das Auswahlfeld zeigt den Plan des DRM Reception Project, stündlich erneuert, mit den auf diese Station gerichteten Sendungen zuerst. Das Feld zeigt die Synchronlampen (Signal, Time, Frame, FAC, SDC, Audio), **WMER** (ab etwa 10 dB wird der Ton decodiert), MER, SNR, Robustheitsmodus, Bandbreite, QAM, Schutz und Codec sowie Name, Sprache und Textnachricht des Senders. Solange DRM an ist, ist der eigene Ton des Empfängers stumm. Der Sysop baut den Decoder mit `./setup-drm.sh` und legt im Dashboard fest, wie viele DRM-Hörer gleichzeitig decodieren dürfen (1–20).

Vollständiges Kapitel: [Decoder](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/DECODERS.md)

## 12. Receive Diversity, KiwiSDR-Software, Transceiversteuerung

### Receive Diversity

Kombinieren Sie Ihren Empfänger mit einem zweiten Empfänger anderswo und hören Sie jeweils den, der gerade das bessere Signal hat. Wenn ein Standort in einen Schwund fällt, ist es der andere meistens nicht. Es ist eine Auswahl, mit kurzer Überblendung bei jedem Wechsel, und die Sprachlautstärke wird angeglichen, damit ein Wechsel nicht springt.

1. Das Feld **Receive Diversity** unter den Decoderfenstern öffnen.
2. Den Typ des zweiten Empfängers wählen: **PhantomSDR+** (`host:9000`), **KiwiSDR** (`host:8073`), **UberSDR** (sein normaler Web-Port) oder **WebSDR** (`host:8901`).
3. Seine Adresse eingeben oder eine gespeicherte wählen und **Start** drücken.
4. Den eigenen Empfänger wie gewohnt abstimmen; der zweite folgt Frequenz, Betriebsart und Durchlassbereich.

Alles läuft im Browser des Hörers; nur ein WebSDR als Partner braucht das WebSDR-Relay der Station. Sie hören ein bis drei Sekunden hinter der Echtzeit, und die Decoder benutzen weiter den lokalen Empfänger. Was Sie gewinnen, ist Kontinuität auf einem flatternden Pfad und oft weniger lokales Rauschen, kein stärkeres Signal.

Vollständiges Kapitel: [Receive Diversity](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RECEIVE_DIVERSITY.md)

### KiwiSDR-Software

Mit `[kiwi_emulation] enabled = true` in der Konfiguration des Empfängers verbindet sich Software, die für KiwiSDR geschrieben ist — AetherSDR, kiwiclient, kiwirecorder und andere — direkt mit der Station, auf demselben Port, mit echtem Umstimmen, Wasserfall, S-Meter und IQ. Es ist aus, bis Sie es einschalten.

Vollständiges Kapitel: [KiwiSDR-Client-Emulation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/Aether_config.md)

### Transceiversteuerung

Halten Sie Ihren eigenen Transceiver und einen Empfänger auf derselben Frequenz, Betriebsart und Filterbreite: am Knopf des Geräts drehen, und der Wasserfall folgt; auf ein Signal klicken, und das Gerät stimmt dorthin ab; der Empfänger kann beim Senden stumm schalten. Es bewegt nur Ihre eigene Hörsitzung. Drei Wege:

- **Desktop PhantomSDR+**, die Desktop-Anwendung für Linux und Windows, mit ihrem Menü **Rig**: eingebaute Unterstützung für Icom, Yaesu, Kenwood, Elecraft, FlexRadio und QRP Labs, mehr als 300 Geräte über Hamlib, rigctld oder flrig, und Icom LAN/WLAN. Version 7.0 steuert außerdem 24 ältere Icom-, Kenwood- und Yaesu-Geräte über ein CI-V- oder CAT-Kabel und zeigt Wasserfall und S-Meter des Geräts selbst, wo es diese sendet.
- Die Taste **TCI-CAT** auf der Empfängerseite: **TCI** für ExpertSDR, AetherSDR, Thetis oder jedes Hamlib-Gerät über die mitgelieferte Brücke, oder **Direct USB** direkt zum Gerät über sein USB-Kabel (Chrome, Edge, Opera oder Firefox 151+, auf einer https://-Seite), mit **CAT Sync**, **Split** und **Mute on TX**.
- Das **CATsync Tool**, ein eigenes Windows-Programm, das Frequenz und Betriebsart synchronisiert.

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
