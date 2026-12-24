# PhantomSDR-Plus — Kurzanleitung

Diese Anleitung fasst das Wichtigste in einem kurzen Dokument zusammen: wie Sie eine Station installieren und betreiben, wie Sie das Admin-Panel benutzen und wie Sie mit der Empfängerseite hören. Jedes Thema endet mit einem Link zum vollständigen Kapitel auf GitHub, wo alle Einzelheiten stehen.

Die Beispiele verwenden die Ports, die `install.sh` vorschlägt: **9000** für die öffentliche Seite, **9001** für den Hauptempfänger, **9010** für das Admin-Panel. Ihre Station kann andere verwenden.

## 1. Was PhantomSDR-Plus ist

PhantomSDR-Plus macht aus einem Rechner mit SDR-Empfänger ein öffentliches **WebSDR**: Viele Hörer, jeder in seinem eigenen Browser, stimmen denselben Empfänger unabhängig ab, mit Live-Wasserfall, Audio in allen üblichen Betriebsarten und mehr als zwanzig Decodern direkt in der Seite.

### Unterstützte Empfänger

| Empfänger | Typischer Einsatz |
|---|---|
| RX-888 MkII | KW 0–30 MHz, das ganze Band auf einmal |
| RTL-SDR (auch Blog V4) | VHF/UHF, zum Beispiel 2 m oder das UKW-Band |
| SDRplay RSP1A | KW oder VHF |
| Airspy HF+ | KW und Teile von VHF |
| HackRF One | breitbandig |
| RigExpert Fobos | KW oder VHF |

Ein Rechner kann mehrere Empfänger betreiben, jeder mit einer eigenen Schaltfläche im Seitenkopf, und zwei Rechner können sich eine öffentliche Adresse teilen.

### Was Sie brauchen

- Einen 64-Bit-Linux-Rechner: Ubuntu 22.04 / 24.04 / 26.04, Debian 12 / 13, Fedora, Arch oder openSUSE Tumbleweed.
- Mindestens eine Zweikern-CPU und 4 GB RAM; empfohlen sind vier Kerne oder mehr, 8 GB und eine Grafikkarte mit OpenCL. KW 0–30 MHz mit einem RX-888 ist der anspruchsvollste Fall.
- Eine gute Internetverbindung: Jeder Hörer erhält einen ständigen Strom aus Audio und Wasserfall.
- Für https:// einen DNS-Namen (ein kostenloser Dynamic-DNS-Name genügt).

Vollständiges Kapitel: [Installationsanleitung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/INSTALLATION.md)

## 2. Installation

### Das Installationsprogramm starten

```bash
cd ~
git clone https://github.com/sv1btl/PhantomSDR-Plus
cd PhantomSDR-Plus
bash install.sh
```

Verwenden Sie das Skript für Ihr System; alle erledigen dieselbe Arbeit:

| System | Skript |
|---|---|
| Ubuntu, Debian | `install.sh` |
| Fedora | `install_fedora.sh` |
| Arch | `install_arch.sh` |
| openSUSE Tumbleweed | `install_opensuse.sh` |

Das Installationsprogramm stellt zuerst einige Fragen, fragt dann einmal nach dem sudo-Passwort und arbeitet danach allein: zwanzig Minuten bis über eine Stunde, je nach Rechner und je nachdem, ob RADE installiert wird. Am Ende startet es den Empfänger und zeigt die Adresse, die die Hörer verwenden. Jeder Lauf schreibt einen Bericht, `install.txt`, mit dem Ergebnis jedes Schritts.

> **PhantomSDR-Plus läuft schon?** Nicht neu installieren — aktualisieren (Kapitel 6).

### Die Stationsfragen

| # | Gefragt |
|---|---|
| 1 | Welcher Empfänger — der angeschlossene wird erkannt und vorgeschlagen |
| 2 | Was empfangen werden soll — fertige Auswahl oder eigene Mittenfrequenz und Abtastrate |
| 3 | Ihre Station — Rufzeichen, Name, E-Mail, Locator, Ort, Antenne |
| 4 | Internet — Ihre öffentliche Adresse oder Ihr DNS-Name, Verzeichniseinträge, https |
| 5 | Ports und Extras — Admin-Panel, FreeDV RADE, DRM, Statistik, WebSDR-Relay, Start beim Hochfahren |

Die Antworten stehen in `station.conf`. Um sie später zu ändern, stellen Sie dieselben Fragen erneut; ENTER behält jede Antwort:

```bash
bash configure-station.sh          # erneut fragen
bash configure-station.sh --show   # aktuelle Antworten anzeigen
```

### Ein Port am Router

Alles, was Hörer nutzen, läuft über einen öffentlichen Port, also wird nur dieser am Router weitergeleitet:

| Port | Was | Am Router öffnen |
|---|---|---|
| 9000 | die Empfängerseite (`proxy.py`), mit `/admin`, `/rade`, `/drm`, `/stats`, `/relay` | **ja, nur diesen** |
| 9001 | der Empfänger (spectrumserver) | nein |
| 9010 | Admin-Panel | nein |
| 9011 | Statistik | nein |
| 9012 | FreeDV-RADE-Decoder | nein |
| 9013 | WebSDR-Diversity-Relay | nein |
| 9015 | DRM-Decoder | nein |

Für https:// leiten Sie außerdem die Ports 443 und 80 weiter (Kapitel 5).

### Extras, die das Installationsprogramm anbietet

- Dekodierung der Digitalsprache **FreeDV RADE** (`install_rade.sh`, auch später ausführbar).
- Dekodierung des digitalen Kurzwellenrundfunks **DRM**.
- **Autorun Spot Reporter**: FT8/FT4/WSPR-Dekodierung im Hintergrund, mit Meldungen an PSK Reporter und WSPRnet.
- **Statistikserver** und **WebSDR-Relay** (für Receive Diversity mit WebSDRs).
- **Start beim Hochfahren.**

Vollständiges Kapitel: [Installationsanleitung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/INSTALLATION.md)

## 3. Betrieb der Station

### Starten und stoppen

Jeder Empfänger hat ein Startskript, das nach ihm benannt ist:

```bash
./start-rx888mk2.sh     # oder start-rtl.sh, start-rsp1a.sh, start-airspyhf.sh, …
./stop-websdr.sh        # stoppt jeden Empfänger
```

Das Startskript betreibt den Empfänger im Hintergrund unter einem Watchdog, der ihn neu startet, wenn er stoppt, daher **stoppt Strg+C ihn nicht** — verwenden Sie `./stop-websdr.sh`. Der Fortschritt steht in `logwebsdr.txt`:

```bash
tail -f logwebsdr.txt
```

Warten Sie auf `Server started normally`. Öffnen Sie dann `http://localhost:9000` auf der Station oder `http://YOUR_SERVER_IP:9000` von einem anderen Gerät Ihres Netzes.

### Start beim Hochfahren

```bash
bash setup-autostart.sh            # das Startskript aus station.conf
bash setup-autostart.sh --remove   # nicht mehr beim Hochfahren starten
```

Der Empfänger startet dann beim Hochfahren, ohne dass jemand angemeldet ist, und stoppt beim Herunterfahren sauber.

### Neu bauen

Nach Änderungen am Quellcode oder an der Seite bauen Sie neu mit:

```bash
./recompile.sh --both       # oder --backend / --frontend
```

Vollständiges Kapitel: [Installationsanleitung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/INSTALLATION.md)

## 4. Das Admin-Panel

### Öffnen

Das Installationsprogramm richtet das Panel ein, wenn Sie mit Ja antworten; sonst führen Sie `./setup_admin.sh` aus. Öffnen Sie:

```
http://YOUR_SERVER_IP:9000/admin
```

Das erste Passwort ist **`admin`**. Bei der ersten Anmeldung fragt ein Assistent in einem Schritt nach einem neuen Passwort — ändern Sie es sofort. Panel und Proxy laufen als systemd-Dienste `phantomsdr-admin` und `phantomsdr-proxy`:

```bash
sudo systemctl restart phantomsdr-admin
```

### Die Seiten

| Seite | Was sie tut |
|---|---|
| **Dashboard** | Serverstatus, CPU und Speicher, aktuelles Log, ein Terminal; **System Health** (jeder Empfänger in Betrieb oder nicht, Plattenplatz, letzter Absturz); **UPDATES** (PhantomSDR-Plus und RADE aktualisieren oder zur vorigen Version zurück); die Karten DRM und Receive Diversity |
| **Users** | Jeder Hörer: Name oder Rufzeichen, Standort, Adresse, Frequenz, Betriebsart, Decoder, Verbindungsdauer, Karte. **Kick** trennt; **Ban ▾** sperrt für 8, 16 oder 24 Stunden oder ein ganzes Netz (AS-Nummer oder Providername); **Time Limiter** |
| **Receivers** | Jeder Empfänger, was er abdeckt, seine Verstärkung und ob er sendet; Einstellungen ändern, starten, stoppen, umbenennen, löschen, einen neuen hinzufügen |
| **Markers** | Ihre eigenen Frequenzmarken, die Rundfunklisten HFCC und EiBi, eine Sperrliste |
| **Chat** | Das Chatprotokoll; einzelne Nachrichten löschen oder alles leeren |
| **Waterfall Message** | Ein Text für einen Empfänger oder alle: Banner, Laufschrift oder in den Wasserfall geschrieben |
| **Spot Reporting** | Der Autorun-Decoder FT8/FT4/JS8/WSPR: Bänder, Betriebsarten, Stunden, Meldungen |
| **Graphs** | CPU-Takt, Last, Temperatur und Hörer über bis zu 24 Stunden |
| **Visitors** | Private Besucherstatistik für 1 bis 31 Tage |
| **Settings** | Passwort, Ordner, Ports, Start-/Stopp-Schaltflächen, die Karte **HTTPS**, **Thermal Guard**, **Alerts** (E-Mail und/oder Telegram, wenn ein Empfänger ausfällt oder neu startet, die CPU überhitzt oder ein Absturz protokolliert wird) und **Backup & restore** der Stationseinstellungen |
| **Site Info**, **Config**, **Logs** | Name, Standort und Beschreibung der Station; die Konfigurationsdateien bearbeiten; jedes Log lesen |

Eine Schaltfläche **THEME** in der oberen Leiste ändert das Aussehen. Das Panel funktioniert auch auf dem Handy.

### Time Limiter

Auf der Seite **Users** trennt die Karte **TIME LIMITER** Hörer, die die Seite nicht mehr benutzen: **Off** (Standard), 15, 30, 60 oder 120 Minuten. Benutzung heißt ein Klick, eine Taste, eine Berührung, das Mausrad oder ein CAT-Knopf; nur Zuhören oder ein Decoder, der allein läuft, zählen nicht. Der Hörer wird eine Minute vorher gewarnt (*„Are you still there?“* mit **I'm here**) und kann danach **Connect again** drücken — niemand wird gesperrt. Hörer auf dem Stationsrechner oder in seinem lokalen Netz werden nie getrennt.

Vollständiges Kapitel: [Admin-Panel](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/ADMIN_PANEL_SETUP.md)

## 5. Weitere Empfänger, zwei Rechner, https

### Ein zweiter Empfänger auf demselben Rechner

```bash
./add-receiver.sh
```

Es fragt, welcher Empfänger und was er abdecken soll, installiert seinen Treiber, schreibt seine Einstellungen, trägt ihn in `receivers.toml` ein und startet ihn. Die Seite **Receivers** des Admin-Panels bietet dasselbe als **ADD NEW RECEIVER**. Die Hörer sehen dann eine Schaltfläche pro Empfänger im Seitenkopf; der Wechsel geschieht ohne Neuladen, und **Show All** zeigt die Wasserfälle der anderen Empfänger unter dem eigenen.

Vollständiges Kapitel: [Mehrere Empfänger](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/MULTI_RECEIVER.md)

### Zwei Rechner hinter einer Adresse

Ein Empfänger auf einem zweiten Rechner im selben Netz kann die öffentliche Adresse mitbenutzen: `proxy.py` des öffentlichen Rechners leitet jeden Hörer an den gewählten Empfänger weiter. Kurz:

- Auf dem zweiten Rechner, in der `config-….toml` seines Empfängers unter `[server]`, `port=9001`, `host="0.0.0.0"` und `trusted_proxy="<lokale Adresse des öffentlichen Rechners>"` setzen.
- Auf dem öffentlichen Rechner einen Block mit `host = "<Adresse des zweiten Rechners>"` in `receivers.toml` eintragen, dann `sudo systemctl restart phantomsdr-proxy`.
- Am Router nur den Port des öffentlichen Rechners weiterleiten.

Mit `trusted_proxy` sieht der zweite Empfänger die eigene Adresse und den Standort jedes Besuchers, und das Admin-Panel des öffentlichen Rechners listet, trennt, sperrt und begrenzt zeitlich die Hörer beider Rechner. Installieren Sie auf beiden Rechnern dieselbe PhantomSDR-Plus-Version.

Vollständiges Kapitel: [Zwei Rechner, eine Adresse](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/TWO_COMPUTERS.md)

### https://

Mit https:// zeigt der Browser das Schloss und gibt der Seite ihren besseren Audioweg. Sie brauchen einen DNS-Namen und die Ports 443 und 80 an die Station weitergeleitet, zusätzlich zu 9000. Wählen Sie https bei den Stationsfragen oder auf einer laufenden Station:

```bash
bash setup-https.sh
bash setup-https.sh --status
```

Es installiert Caddy, der ein kostenloses Let's-Encrypt-Zertifikat holt und selbst erneuert. Die http-Adresse funktioniert weiter.

Vollständiges Kapitel: [Sicherer Zugang (HTTPS)](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/HTTPS.md)

## 6. Die Station aktuell halten

### Über das Admin-Panel

Die Karte **UPDATES** im Dashboard zeigt, ob GitHub eine neuere Version hat, und aktualisiert mit einer Schaltfläche; sie zeigt das Log und kann zur vorigen Version zurückkehren. Auch der RADE-V2-Decoder wird dort aktualisiert.

### Über die Kommandozeile

```bash
cd ~/PhantomSDR-Plus
bash update.sh
```

Es zeigt, was sich ändern würde, und fragt **Update these files now?** (ENTER heißt nein). Antworten Sie `y`, dann stoppt es die Dienste der Station, legt von jeder ersetzten Datei eine Kopie in `update-backups/` ab, schreibt die neuen Dateien, baut neu, was sich geändert hat, und startet alles wieder.

- **Ihre eigenen Dateien werden nie angetastet**: `station.conf`, die `config-….toml` der Empfänger, Marken, `admin_config.json`, die Stationsinformationen, die Frequenzliste, der Chatverlauf, die Logs.
- Bei einer Datei, die Sie selbst geändert haben (etwa einem Startskript), wird gefragt: Ihre behalten, die neue nehmen oder beide behalten.
- Das letzte Update **rückgängig machen**: `./update.sh --restore LAST`.
- Eine alte Installation ohne `update.sh` holt es einmal:

```bash
curl -fLO https://raw.githubusercontent.com/sv1btl/PhantomSDR-Plus/main/update.sh
```

Die RADE-Decoder werden mit `./install_rade.sh` aktualisiert (oder mit `./update_rade.sh` nur für V2).

Vollständiges Kapitel: [Installationsanleitung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/INSTALLATION.md)

## 7. Hören — die Empfängerseite

### Erste Schritte

Öffnen Sie die Adresse der Station im Browser, drücken Sie die Startschaltfläche und **klicken Sie auf ein Signal** im Wasserfall: Der Empfänger stimmt dorthin ab und der Ton beginnt. Geben Sie eine Frequenz in das Frequenzfeld ein oder verwenden Sie die Bandschaltflächen.

### Abstimmen

- **Klick** in den Wasserfall stimmt ab; **Ziehen** verschiebt die Ansicht.
- Das **Mausrad** über dem Wasserfall zoomt; mit **Strg** oder **Umschalt** stimmt es stattdessen ab.
- **Pfeiltasten** stimmen von überall ab: Hoch/Runter ±10 Hz, Links/Rechts ±100 Hz; mit **Umschalt** ±1 kHz / ±10 kHz, mit **Strg** ±100 kHz / ±500 kHz.
- In der Frequenzanzeige ändert Mausrad oder Klick auf eine Ziffer diese Ziffer.
- **Escape** schließt das offene Fenster.

### Betriebsarten

| Betriebsart | Für |
|---|---|
| **AM**, **QUAM** | AM-Rundfunk; QUAM spielt C-QUAM-AM-Stereo |
| **USB**, **LSB** | Amateurfunk-Sprache (USB über 10 MHz, LSB darunter) und Digitalbetrieb (USB) |
| **CW**, **CW-L** | Morsetelegrafie |
| **FM**, **WBFM** | Schmalband-FM (VHF-Sprechfunk); Breitband-FM-Rundfunk |
| **IQ** | das rohe Signal, für Dekodiersoftware |
| **RADE**, **DRM** | FreeDV-Digitalsprache; Digital Radio Mondiale (Kapitel 9) |

Die Bandbreite ändern Sie, indem Sie ihre Ränder im Wasserfall ziehen, oder im Fenster **IF Filters**.

### Audio-Einstellungen

- **AGC** — **Auto** (Standard), **Fast**, **Medium** oder **Slow**: wie schnell der Pegel zurückkommt, wenn ein Signal schwächer wird.
- **Rauschfilter** — **NR** (Rauschminderung), **NB** (Noise Blanker, für Knacken und Impulse), **NS** (Unterdrückung des Hintergrundrauschens), **AN** (Auto-Notch, für Träger), **SQL** (automatische Rauschsperre) und **AI** (KI-Rauschminderung). Sie lassen sich frei kombinieren und wirken nie auf die Decoder.
- **Puffer** — wenn der Ton aussetzt, den Puffer eine Stufe höher stellen; bei guter Verbindung niedrig halten für weniger Verzögerung.
- **Mute** und der **Lautstärkeregler**.

### Die Anzeige

- **S-Meter**, analog oder digital, mit **Peak**-Hold.
- **Wasserfall** mit **Auto Adj.** für die Farben, 3D-Spektrum, Bandplan-Einblendung, Frequenzmarken (ein Klick auf eine Marke stimmt ab und startet bei Digitalbetrieb ihren Decoder) und Aktivitätsmarken.
- **Signalstärkeverlauf** und ein Audio-Analysator.

### Mehr auf der Seite

- **Ihr Name oder Rufzeichen** — für die anderen Hörer und im Chat sichtbar.
- **Chat** mit den anderen Hörern.
- **Bookmarks** — Frequenzen mit Namen speichern und teilen.
- **Users** — wer zuhört und von wo.
- **EiBi schedule** und **Band propagation** — was gesendet wird und welche Bänder offen sind.
- **Aufnahme** von Audio oder Audio mit Wasserfall.
- **Helles Design** — die Sonne/Mond-Schaltfläche wechselt zwischen heller und dunkler Seite.
- **Receivers** — auf einer Station mit mehreren Empfängern eine Schaltfläche für jeden.

### Auf dem Handy

- **`/mobile`** — eine vereinfachte Seite ohne Wasserfall, mit etwa der Hälfte der Daten: Frequenzeingabe, Betriebsarten, S-Meter, Bänder, Bookmarks, Hörer, Chat.
- **Die erweiterte Ansicht** — die volle Seite im Handy-Layout, mit Wasserfall; die Frequenz bleibt in der Mitte.

### Bildschirmleser

Die Seite ist mit einem Bildschirmleser bedienbar: Tastenkürzel mit **Alt+Umschalt**, und Decodertexte und Chat werden vorgelesen.

Vollständiges Kapitel: [Benutzerhandbuch](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/USER_GUIDE.md)

## 8. Decoder

Jeder Decoder läuft im Browser des Hörers, also kann jeder Hörer ein anderes Signal dekodieren. Starten Sie einen mit seiner Schaltfläche in der Reihe **Decoders**, oder schalten Sie **Decoder** auf **ON** und wählen Sie aus der Liste. Sein Fenster öffnet sich unter den Bedienelementen; die Schaltfläche erneut oder **— Select decoder —** stoppt ihn. Ein Klick auf eine Frequenzmarke einer Digitalbetriebsart startet ebenfalls ihren Decoder, und **Decoder ID** erkennt die Betriebsart eines unbekannten Signals.

| Decoder | Was er dekodiert | Übliche Betriebsart |
|---|---|---|
| **FT8**, **FT4**, **FT2** | Amateur-Digitalbetrieb für schwache Signale | USB |
| **JS8** | Tastaturnachrichten von JS8Call | USB |
| **WSPR** | Ausbreitungsbaken mit schwachen Signalen | USB |
| **CW** | Morsetelegrafie, mit einem **CW Browser**, der alle Signale gleichzeitig dekodiert | CW |
| **QRSS** | sehr langsame CW-Baken, als Bild | USB |
| **FLDIGI** | RTTY, PSK31/63/125, Olivia, Contestia, MFSK, DominoEX, THOR, THROB, Hellschreiber, MT63, FST4W, MSK144, ALE 2G, Packet und APRS | USB (Packet 1200 Bd: FM) |
| **SSTV** | Slow-Scan-Fernsehbilder | USB |
| **HF FAX** | Wetterfaxkarten | USB |
| **NAVTEX** | Sicherheitsmeldungen für die Seefahrt | USB |
| **SERVICES** | HFDL-Flugzeugmeldungen, See- und Wetter-RTTY, DSC, Zeitzeichen, Selektivruf, Utility-Betriebsarten | USB |
| **DRM** | digitaler Rundfunk (auf dem Server dekodiert) | DRM |
| **RADE** | FreeDV-Digitalsprache (auf dem Server dekodiert) | USB |

Tipps:

- Stimmen Sie auf die Frequenz ab, die das Decoderfenster vorschlägt, in der angezeigten Betriebsart; die meisten Digitalbetriebsarten verwenden USB.
- Solange ein Decoder offen ist, bleibt die AGC auf Slow, und die Rauschfilter erreichen ihn nicht — stellen Sie sie frei nach Gehör ein.
- Spots von FT8, FT4, JS8 und WSPR kann der Autorun Spot Reporter mit dem Rufzeichen der Station an PSK Reporter und WSPRnet melden (Kapitel 4, Spot Reporting).

Vollständiges Kapitel: [Decoder](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/DECODERS.md)

## 9. RADE und DRM

### FreeDV RADE

**RADE** ist die Digitalsprache von FreeDV: klare Sprache aus schwachen KW-Signalen in etwa 1,5 kHz. Beide Versionen werden auf dem Server der Station von einem kleinen Hilfsprogramm dekodiert, das `install_rade.sh` installiert (das Installationsprogramm bietet es an):

- **RADE-v2U** — RADE V2, die Betriebsart von FreeDV 3.0 und neuer, immer USB.
- **RADE-v1U** / **RADE-v1L** — RADE V1, auf USB oder LSB.

Drücken Sie die Schaltfläche, stimmen Sie auf die USB-Frequenz der Station ab, und das Fenster zeigt, wann der Decoder synchron ist, und den Signal-Rausch-Abstand. Bei V2 erscheint ein Hinweis **Tune up / Tune down**, wenn die Frequenz etwa 62 Hz daneben liegt. Ein Klick auf eine Station in der Liste **FreeDV Reporter** stimmt dorthin ab und wählt selbst die richtige RADE-Version. Aktualisieren Sie die Decoder mit `./install_rade.sh` oder über das Dashboard des Admin-Panels.

Vollständiges Kapitel: [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RADE_README.md)

### DRM

**DRM** (Digital Radio Mondiale) ist digitaler Rundfunk auf Kurz- und Mittelwelle. Drücken Sie **DRM**, wählen Sie eine Sendung und klicken Sie **⇒ Tune**, oder stimmen Sie auf die Mitte eines DRM-Kanals ab; sobald **Audio** grün ist, kommt Ton. DRM wird auf dem Server dekodiert; der Sysop legt im Dashboard fest, wie viele DRM-Hörer gleichzeitig möglich sind.

Vollständiges Kapitel: [Decoder](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/DECODERS.md)

## 10. Receive Diversity, KiwiSDR-Software, Transceiversteuerung

### Receive Diversity

Kombinieren Sie den Empfänger mit einem zweiten Empfänger an einem anderen Ort — einem anderen PhantomSDR-Plus, einem KiwiSDR, einem UberSDR oder einem WebSDR — und hören Sie immer den Standort mit dem besseren Signal. Wenn einer im Fading versinkt, ist es der andere meist nicht. Alles läuft im Browser des Hörers; nur ein WebSDR als Partner braucht das WebSDR-Relay auf der Station.

Vollständiges Kapitel: [Receive Diversity](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RECEIVE_DIVERSITY.md)

### KiwiSDR-Software

Ist `[kiwi_emulation]` in der Konfiguration des Empfängers aktiviert, verbindet sich Software für KiwiSDR — AetherSDR, kiwiclient und andere — direkt mit der Station, auf demselben Port. Sie ist aus, bis Sie sie einschalten.

Vollständiges Kapitel: [KiwiSDR-Client-Emulation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/Aether_config.md)

### Transceiversteuerung

Halten Sie Ihren eigenen Transceiver und einen Empfänger auf derselben Frequenz, Betriebsart und Filterbreite: Drehen Sie am Transceiver, und der Wasserfall folgt; klicken Sie auf ein Signal, und der Transceiver stimmt dorthin ab; beim Senden kann der Empfänger stumm werden. Es verändert nur Ihre eigene Hörsitzung. Drei Wege:

- **Desktop PhantomSDR+**, die Desktop-Anwendung, mit ihrem Menü **Rig** (Linux und Windows).
- Die Schaltfläche **TCI-CAT** auf der Empfängerseite, für ExpertSDR, AetherSDR, Thetis oder jeden Hamlib-Transceiver über eine kleine Brücke.
- Das **CATsync Tool**, ein eigenes Windows-Programm.

Vollständiges Kapitel: [Transceiversteuerung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RIG_CONTROL.md)

## 11. Schutz der Station

### Verbindungslimits

Ein öffentlicher Empfänger kann von einer Adresse überflutet werden, die viele Sitzungen öffnet. Die Konfiguration des Empfängers hat Limits pro Adresse unter `[limits]`: `per_ip` (Hörer pro Adresse), `per_ip_sockets` und `per_ip_rate`. Ein abgewiesener Hörer sieht den Grund, und die Seite versucht es nicht von selbst erneut. Die Sperren des Admin-Panels, auch die ganzer Netze, kommen hinzu.

Vollständiges Kapitel: [Verbindungslimits](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/CONNECTION_LIMITS.md)

### Thermal Guard

Ein WebSDR hält die CPU den ganzen Tag beschäftigt. Der Thermal Guard stoppt den Server, wenn die CPU überhitzt, und startet ihn nach dem Abkühlen wieder, mit Grenzwerten aus Ihrer eigenen CPU. Er wird im reinen Protokollmodus ausgeliefert: Nichts ist geschützt, bis Sie einen Modus wählen — Admin-Panel → **Settings** → **THERMAL GUARD** → **MODE** → `stop+restart`.

Vollständiges Kapitel: [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/THERMAL_GUARD.md)

### Statistik

Der optionale Statistikserver sammelt Hörerstatistiken für die öffentliche Seite **Statistics**; die Seite **Visitors** des Admin-Panels führt eine private Statistik für den Sysop.

Vollständiges Kapitel: [Statistikserver](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_de.md)

## 12. Fehlerbehebung

### Für Hörer

| Problem | Versuchen Sie |
|---|---|
| Kein Ton | Startschaltfläche drücken; prüfen, dass Browser-Tab und Rechner nicht stumm sind; ein starkes Signal anklicken; eine andere Betriebsart; die Seite neu laden (F5). |
| Verzerrter Ton | Lautstärke senken, die richtige Betriebsart (AM-Signal in AM), Filter schmaler. |
| Ton setzt aus oder hinkt nach | Puffer eine Stufe höher; WLAN oder Kabel statt Mobilfunk; andere Tabs schließen. |
| Wasserfall bleibt stehen | Verbindung prüfen, andere Tabs schließen, Seite neu laden. |
| *Disconnected … without activity* | Der Time Limiter der Station; **Connect again** drücken. |

### Für Sysops

| Problem | Prüfen |
|---|---|
| Die Installation schlug fehl | `install.txt` lesen: Es zeigt, welcher Schritt fehlschlug und warum. Nach der Behebung das Installationsprogramm erneut starten. |
| Der Empfänger startet nicht | `tail -f logwebsdr.txt`; ist der Empfänger angeschlossen? `./stop-websdr.sh`, dann das Startskript erneut. |
| Das Gerät wird nicht gefunden | Abziehen und wieder anstecken; nach der Installation ab- und wieder anmelden (Gruppenrechte). Beim RTL-SDR darf der DVB-T-Treiber des Kernels es nicht belegen. |
| Keine Seite von anderen Rechnern | Die Firewall und die Weiterleitung des öffentlichen Ports (9000) am Router. |
| Port bereits belegt | Ein anderes Programm oder eine zweite Instanz des Empfängers: `./stop-websdr.sh`, dann erneut starten. |
| Das Admin-Panel öffnet sich nicht | `sudo systemctl status phantomsdr-admin phantomsdr-proxy`; neu starten. |
| https funktioniert nicht | `bash setup-https.sh --status`; Ports 443 und 80 weitergeleitet, der DNS-Name zeigt auf Ihre Adresse. |
| Nach einem Update stimmt etwas nicht | `./update.sh --restore LAST` oder **back to previous** im Dashboard. |

Vollständige Kapitel: [Installationsanleitung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/INSTALLATION.md), [Benutzerhandbuch](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/USER_GUIDE.md)

## 13. Mehr lesen

Die vollständige Dokumentation steht auf GitHub, in sieben Sprachen: <https://github.com/sv1btl/PhantomSDR-Plus/tree/main/docs>

| Kapitel | Inhalt |
|---|---|
| [Installationsanleitung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/INSTALLATION.md) | Voraussetzungen, Installationsprogramme, Konfiguration, Empfänger, Aktualisierung, Fehlerbehebung |
| [Admin-Panel](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/ADMIN_PANEL_SETUP.md) | jede Seite des Admin-Panels |
| [Benutzerhandbuch](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/USER_GUIDE.md) | jedes Bedienelement der Empfängerseite |
| [Decoder](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/DECODERS.md) | jeder Decoder, seine Frequenzen und Einstellungen |
| [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RADE_README.md) | FreeDV RADE V1 und V2 |
| [Mehrere Empfänger](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/MULTI_RECEIVER.md), [Zwei Rechner](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/TWO_COMPUTERS.md), [HTTPS](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/HTTPS.md) | größere Stationen und sicherer Zugang |
| [Receive Diversity](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RECEIVE_DIVERSITY.md), [Transceiversteuerung](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/RIG_CONTROL.md), [KiwiSDR-Emulation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/Aether_config.md) | Hören mit zwei Empfängern, mit dem eigenen Transceiver, mit KiwiSDR-Software |
| [Verbindungslimits](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/CONNECTION_LIMITS.md), [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/THERMAL_GUARD.md), [Statistikserver](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_de.md) | Schutz und Überwachung der Station |
| [Anhang](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/de/Appendix.md) | jeder Befehl in einer Tabelle |
