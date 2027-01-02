# RADE v1 Digitalsprache für PhantomSDR-Plus

> **Port 9012.** Auf einer mit `install.sh` eingerichteten Station lauscht der Sidecar nur innerhalb des Rechners, auf `PORT_RADE` (9012), und die Seite erreicht ihn als `/rade` auf dem öffentlichen Port 9000 über `proxy.py`; am Router muss also nichts geöffnet werden.

**RADE** (Radio AutoencoDEr) ist FreeDVs führende Betriebsart für digitale Sprache auf Kurzwelle. Sie nutzt einen Hybrid aus maschinellem Lernen und DSP (den neuronalen FARGAN-Vocoder) und liefert hochwertige Sprache über Kurzwelle bei Signal-Rausch-Abständen bis hinunter zu −2 dB, in nur 1500 Hz HF-Bandbreite — schmaler als ein SSB-Signal.

Dieses Dokument beschreibt die vollständige Integration des RADE-v1-Empfangs in PhantomSDR-Plus, umgesetzt als Python-Sidecar (`rade_helper.py`), der den Browser mit der Dekodierkette `radae_rxe.py` + `lpcnet_demo` verbindet.

Es dekodiert auch **RADE V2**, die neue Wellenform von FreeDV 3.0, mit der Taste **RADE2** — siehe [RADE V2 — RADE2](#rade-v2--rade2).

## Installation — der kurze Weg

```bash
cd ~/PhantomSDR-Plus
./install_rade.sh
```

Das ist die gesamte Installation. Das Skript installiert die Systempakete über den Paketmanager der Maschine (apt, pacman, dnf oder zypper), weicht für Module, die eine Distribution nicht mitbringt, auf pip aus, aktualisiert `websockets`, wenn die Distributionsversion älter als die vom Sidecar benötigte 11.0 ist, klont und baut radae, prüft die Modellgewichte, baut das Frontend neu und startet den Sidecar. Unter Ubuntu 22.04 übergibt es für Sie an `install_rade_ubuntu22.sh`. `./install.sh` bietet an, es im Rahmen der normalen PhantomSDR-Plus-Installation auszuführen — auf einer frischen Maschine ist RADE also bereits vorhanden. Außerdem baut es FreeDVs rade_c für RADE V2; schlägt dieser Schritt fehl, wird RADE V1 trotzdem installiert.

**Dieses Dokument erklärt, wie RADE funktioniert und wie man es betreibt.** Die Installation erledigt immer `./install_rade.sh` (oder `./install.sh`, das sie anbietet).

---

## Inhaltsverzeichnis

1. [Installation — der kurze Weg](#installation--der-kurze-weg)
2. [Funktionsweise](#funktionsweise)
3. [Architekturüberblick](#architekturüberblick)
4. [RADEL gegenüber RADEU](#radel-gegenüber-radeu)
   - [RADE V2 — RADE2](#rade-v2--rade2)
5. [Voraussetzungen](#voraussetzungen)
6. [Steuerung des Sidecars](#steuerung-des-sidecars)
7. [Port 9012](#port-9012)
8. [RADE im Browser nutzen](#rade-im-browser-nutzen)
   - [FreeDV Reporter, nur Empfang](#freedv-reporter-nur-empfang)
   - [NORA V2](#nora-v2)
   - [Mondrian](#mondrian)
   - [PACE V1](#pace-v1)
   - [AUTO](#auto)
9. [Überprüfung und Fehlersuche](#überprüfung-und-fehlersuche)
10. [Umgebungsvariablen](#umgebungsvariablen)
11. [Fehlerbehebung](#fehlerbehebung)
12. [RADE v1 aktualisieren](#rade-v1-aktualisieren)

---

## Funktionsweise

RADE v1 kann nicht im Browser laufen — es benötigt PyTorch und den neuronalen FARGAN-Vocoder, die für WASM zu groß sind. Die Lösung ist ein Python-Sidecar-Prozess (`rade_helper.py`), der auf demselben Server wie PhantomSDR-Plus läuft.

> **Wichtig:** `freedv_rx` aus dem codec2-Repository unterstützt RADEV1 **nicht**. Die RADE-Dekodierkette liegt vollständig im separaten Repository `radae` von David Rowe (VK5DGR). Versuchen Sie nicht, codec2s `freedv_rx` für RADE zu verwenden.

Wenn Sie RADE im Browser auswählen:

1. Das Frontend stellt die zugrunde liegende Demodulation auf USB oder LSB — der C++-Server demoduliert das SSB-Signal wie gewohnt.
2. Das rohe demodulierte PCM wird in `audio.js` **vor** jeder Stummschaltung oder Rauschsperre abgegriffen — `radae_rxe.py` braucht einen kontinuierlichen Eingang, um die Rahmensynchronisation zu halten.
3. Jeder PCM-Block wird von reellem f32 auf komplexes f32 mit Nullen aufgefüllt (Realteil + 0.0 Imaginärteil) — genau das erwartet `radae_rxe.py` auf der Standardeingabe.
4. Der Sidecar leitet diese Abtastwerte an `radae_rxe.py` weiter, das Vocoder-Merkmale ausgibt.
5. `lpcnet_demo -fargan-synthesis` wandelt die Merkmale in s16-Sprache mit 16000 Hz um.
6. Der Sidecar wandelt s16 → f32 und sendet das Ergebnis als binäre WebSocket-Rahmen zurück an den Browser.
7. Der Browser spielt die dekodierte Sprache über die Web-Audio-API mit 16000 Hz ab.

Der C++-Server (`spectrumserver.cpp`) wird überhaupt nicht verändert.

---

## Architekturüberblick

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

## RADEL gegenüber RADEU

RADE v1 wird stets über SSB übertragen. FreeDV betreibt RADE **auf jedem Band in USB**, daher ist RADEU auch hier die Vorgabe; RADEL bleibt für Stationen, die noch in LSB senden. In USB liegt derselbe Kanal 3 kHz tiefer auf der Skala als in LSB (7177 kHz LSB = 7174 kHz USB); die FreeDV-Marker im Wasserfall verwenden die USB-Frequenzen.

| Betriebsart | Seitenband | Zu verwenden auf den Bändern             |
|-------------|------------|------------------------------------------|
| RADEU       | USB        | jedes Band — die Vorgabe                |
| RADEL       | LSB        | nur für Stationen, die noch in LSB senden |

---

## RADE V2 — RADE2

**RADE V2** ist die neue Wellenform von FreeDV 3.0: etwa 800 Hz breit statt 1500 Hz, ohne Pilotsymbole und bei niedrigem SNR etwa 3 dB empfindlicher. Sie ist eine stabile FreeDV-Betriebsart. PhantomSDR-Plus dekodiert sie neben RADE V1:

| Taste | Version | Seitenband | Filter |
|---|---|---|---|
| **RADE2** | RADE V2 | USB auf jedem Band | 1040–1930 Hz |
| **RADE1** (RADEU / RADEL) | RADE V1 | USB / LSB | 700–2200 Hz |

V2 wird auf dem Server von FreeDVs C-Portierung **rade_c** dekodiert (`rade_rx_iq --v2` und sein eigenes `lpcnet_demo`), gebaut in einem eigenen Ordner `~/rade_c`, sodass die V1-Installation in `~/radae` nie berührt wird. `./install_rade.sh` lädt und baut es (Schritt „rade_c (RADE V2)“); schlägt dieser Schritt fehl, warnt es nur, und RADE V1 wird trotzdem installiert. `rade_helper.py` verwendet rade_c ab der nächsten RADE2-Verbindung — ein Neustart ist nicht nötig — und ohne es meldet RADE2 dem Hörer „RADE V2 is not installed on this station yet“. Eine V2-Dekodierung kostet etwa 1 % eines CPU-Kerns pro Hörer (V1: etwa 70–80 %).

**Auf Sendung**

- Bis auf etwa **±30 Hz** an die Frequenz der Station abstimmen. Um einen Träger daneben (etwa 30–90 Hz) rastet V2 nicht ein; das Panel zeigt *V2 signal ~62 Hz off — tune up* (oder *down*) mit einer Schaltfläche **▲ Tune up 62 Hz** / **▼ Tune down 62 Hz**, die die Skala verstellt, und /mobile zeigt dasselbe in seiner RADE-Statuszeile. Der Hinweis erscheint nur, wenn der Decoder ihn etwa 2 Sekunden lang stetig meldet — nie bei RADE V1 und nicht bei gewöhnlicher Sprache. Er braucht rade_c vom 17. November 2026 oder neuer.
- Jeder Durchgang beginnt **2–3 s verspätet**: Während V2 einrastet, hält es das Signal fest und spielt dann den Anfang des Durchgangs.
- Unterhalb von etwa **−2 dB SNR** wird der V2-Ton stummgeschaltet und das Panel zeigt „Searching for signal…“ — außer die letzten 2 Sekunden sehen nach echtem V2 aus (der Decoder sieht sein Signal die meiste Zeit und seine Frequenzschätzung bleibt ruhig); dann spielt er bis etwa **−6 dB**. Auf belebten LSB-Telefoniefrequenzen, in USB gehört (40 m), kann V2 auf gewöhnliche Stimmen einrasten und unverständlichen Ton spielen; diese wirken nie ruhig und bleiben daher stumm. `RADE_V2_MIN_SNR` und `RADE_V2_WEAK_SNR` legen die beiden Schwellen fest.
- Zwischen den Durchgängen kehrt das Panel zu „Searching for signal…“ zurück.

**Um den Decoder auf den neuesten Stand zu bringen**, `./update_rade.sh` ausführen — oder auf dem Dashboard des Admin-Panels **⬆ SOFTWARE UPDATE… → Update…** drücken —, dann verwenden neue RADE2-Verbindungen die neue Version. Es holt und baut FreeDVs neuestes rade_c, behält den funktionierenden Decoder (und legt ihn zurück, falls der neue sich nicht bauen lässt) und baut die Webseite neu; der Server wird nicht neu gebaut und kein Empfänger neu gestartet. `./update_rade.sh --revert` (oder **⬆ SOFTWARE UPDATE… → Go Back…**) kehrt zu dem Decoder zurück, den das letzte Update ersetzt hat. Dasselbe Update holt schon vorher die Korrekturen von rade_c: Das Update vom 17. November 2026 brachte den Abstimmhinweis und verhindert, dass V2 auf einer um einen Träger verstimmten Station einrastet. `install_rade.sh` und `update_rade.sh` bauen außerdem FreeDVs eigenen Rufzeichen-Code in den Decoder ein (`rade_c-patches/rade-v2-text.patch`), sodass das RADE-Feld und der FreeDV Reporter die Rufzeichen von V2-Stationen zeigen. Der Patch wird vor dem Aktualisieren von FreeDVs Quellcode entfernt und vor dem Bauen wieder eingespielt; passt ein neueres rade_c nicht mehr dazu, wird der Decoder ohne ihn gebaut und V2 decodiert weiter, ohne Rufzeichen.

---

## Voraussetzungen

| Anforderung | Version | Anmerkungen |
|---|---|---|
| PhantomSDR-Plus | beliebig | mit Vite-/Svelte-Frontend |
| Linux | Ubuntu 24.04+ / Debian Bookworm+ | getestet |
| Python | 3.8+ | für `rade_helper.py` und `radae_rxe.py` |
| radae-Repository | aktueller master | liefert `radae_rxe.py` und `lpcnet_demo` |
| cmake | 3.10+ | um `lpcnet_demo` aus radae zu bauen |
| PyTorch | 2.0+ | von `radae_rxe.py` benötigt |
| Node.js | 16+ | für `npm run build` |
| websockets (Python) | 10–16+ | `pip3 install websockets` — alle Versionen unterstützt |
| matplotlib | beliebig | von `radae_rxe.py` beim Import benötigt |
| numpy | 1.23+ | erforderlich; ermöglicht auch Resampling |
| scipy | beliebig | optional, ermöglicht genaues Resampling |

---

## Steuerung des Sidecars

**Normalerweise brauchen Sie kein eigenes Steuerskript für RADE.** Die Startskripte des Empfängers (`start-rx888mk2.sh`, `start-airspyhf.sh`, `start-rtl.sh`, `start-rsp1a.sh`, `start-fobos-hf.sh`, `start-fobos.sh`, `start-hackrf.sh`) starten das Sidecar selbst, sobald der Server bestätigt läuft, starten es neu, wenn es sich beendet, und melden seinen Zustand in ihrer Abschlusszusammenfassung — `✔ RADE sidecar running`, oder ein `·`-Hinweis, warum es nicht aktiviert wurde (nicht installiert, `RADE_ENABLED=0`, oder kein `python3`). `./stop-websdr.sh` stoppt es zusammen mit dem Server. Um den Server ohne RADE zu betreiben, starten Sie ihn mit `RADE_ENABLED=0`.

`rade.sh` bleibt für den eigenständigen Betrieb erhalten — das Sidecar ohne den PhantomSDR-Plus-Launcher zu betreiben oder es allein zu testen:

```bash
chmod +x ~/PhantomSDR-Plus/rade.sh
cd ~/PhantomSDR-Plus
./rade.sh start      # start sidecar with self-restarting watchdog
./rade.sh stop       # stop sidecar + watchdog + all lpcnet_demo children
./rade.sh restart    # stop then start cleanly
./rade.sh status     # show running / stopped + process info
```

Die Sidecar-Aktivität wird nach `~/PhantomSDR-Plus/rade.log` protokolliert:

```bash
tail -f ~/PhantomSDR-Plus/rade.log
```

> **Mischen Sie beides nicht, während der Server läuft.** Ist der Watchdog eines Startskripts aktiv, holt er das Sidecar innerhalb von etwa fünf Sekunden zurück, sodass `./rade.sh stop` wie ein Fehlschlag aussieht. Um RADE bei laufendem Server zu stoppen, starten Sie den Server entweder mit `RADE_ENABLED=0` oder halten Sie mit `./stop-websdr.sh` alles an.

> Wenn Sie `rade.sh` eigenständig betreiben, **verwenden Sie immer `./rade.sh stop`** — ein bloßes `pkill -f rade_helper.py` schlägt seinen eigenen Watchdog nicht, der den Prozess binnen 3 Sekunden neu startet.

---

## Port 9012

Der Sidecar lauscht auf TCP-Port **9012**, nur innerhalb des Rechners. Der Browser erreicht ihn über `proxy.py` als `/rade` auf dem öffentlichen Port 9000; am Router und in einer Firewall muss also kein weiterer Port geöffnet werden.

```bash
# Is the sidecar listening?
ss -tlnp | grep 9012
```

---

## RADE im Browser nutzen

1. Öffnen Sie Ihre PhantomSDR-Plus-Weboberfläche
2. Aktive Stationen finden Sie unter **[qso.freedv.org](https://qso.freedv.org)**
3. Stimmen Sie auf die Anzeigefrequenz der Station ab
4. Wählen Sie unter **Decoder Options**:
   - **RADE v2 · RADE2** für RADE V2, USB auf jedem Band
   - **RADE v1 — RADEU (USB)** auf jedem Band (die übliche Wahl)
   - **RADE v1 — RADEL (LSB)** nur für eine Station, die noch in LSB sendet
5. Klicken Sie auf **Decoder: ON**

### Die Taste RADE1 (ein Druck)

Die Schritte 4 und 5 lassen sich durch einen einzigen Druck ersetzen. Die Taste **RADE1** erledigt das für beide Seitenbänder: der erste Druck startet RADE V1 in USB (die Taste zeigt *RADE1 U*), der zweite schaltet auf LSB um (*RADE1 L*), der dritte schaltet es aus. Sie steht an drei Stellen zur Verfügung:

- neben der Überschrift **Mode** im Hauptpanel;
- im Popup-Fenster **Modes**;
- im Popup-Fenster **Bands**.

Ein Druck wählt den Decoder aus, schaltet den Decoder ON, schließt das Popup, in dem Sie gedrückt haben, und holt das RADE-Panel in den sichtbaren Bereich. Die Taste leuchtet blau, solange RADE läuft. **Ein erneuter Druck auf dieselbe Taste schaltet RADE ab** — das Panel schließt sich, und Betriebsart und Durchlassbereich werden wie unten beschrieben zurückgesetzt. Die Tasten, das Dropdown-Menü **Decoder Options** und die ON/OFF-Taste teilen sich denselben Zustand.

Eine Taste **RADE2** steht an denselben drei Stellen vor RADE1 (und eine RADE2-Taste auf `/mobile`); sie startet RADE V2 in USB — siehe [RADE V2 — RADE2](#rade-v2--rade2).

Wird während RADE läuft eine andere Betriebsart gewählt — eine Betriebsart-Taste (LSB, USB, AM, FM, CW …), das Modes-Pop-up oder die Tasten **l**, **u**, **a**, **q** und **f** —, schaltet sich RADE aus, als würde seine Taste erneut gedrückt, und der Empfänger geht in die gewählte Betriebsart. Eine andere RADE-Taste wechselt weiterhin zwischen den RADE-Decodern, und Betriebsartwechsel, die die Seite selbst vornimmt (der Bandplan beim Abstimmen, ein Link), lassen RADE laufen.

### FreeDV Reporter

**📡 FreeDV Reporter** im RADE-Panel öffnet eine Live-Liste der FreeDV-Stationen auf dem eingestellten Band (von qso.freedv.org): Rufzeichen, Locator, Frequenz, ob sie senden, ihre Betriebsart — **RADEV1** oder **RADEV2** — und wen sie zuletzt gehört haben. Ein kleines **USB** oder **LSB** hinter der Frequenz ist das Seitenband, das das FreeDV der Station selbst meldet; nur neuere FreeDV-Versionen mit Rig-Steuerung senden es.

Ein Klick auf die Frequenz einer Station stimmt auf sie ab. Bei eingeschaltetem RADE folgt der Decoder der Station: eine **RADEV2**-Station startet **RADE2**; eine **RADEV1**-Station startet **RADE1** auf dem gemeldeten Seitenband oder, wenn sie keines meldet, auf USB. Eine Station, die noch nicht gesendet hat, lässt RADE2 an, wenn es an ist.

### Gehörte Rufzeichen

FreeDV sendet das Rufzeichen des Funkers mit jedem Durchgang: RADE V1 am Ende des Durchgangs, RADE V2 alle paar Sekunden währenddessen. Der Decoder liest es, und das RADE-Feld zeigt die letzten fünf unter seiner Statuszeile als **Heard VK5KVA · 12 dB · 19:21 UTC**, das neueste zuerst. Ein Rufzeichen erscheint nur, wenn es fehlerfrei decodiert wird; bei schwachem oder schwankendem Signal bringen manche Durchgänge keines. Rufzeichen von RADE V2 brauchen den V2-Decoder der Station mit FreeDVs Rufzeichen-Code gebaut (siehe [RADE V2](#rade-v2--rade2)).

### Zustände der Anzeige im Bedienfeld

| Anzeige | Bedeutung |
|---|---|
| 🔴 Rot — „Connecting to sidecar…" | Port 9012 nicht erreichbar oder Sidecar läuft nicht |
| 🟡 Gelb — „Searching for signal…" | Sidecar verbunden, noch kein RADE-Rahmen erkannt |
| 🟡 Gelb — „V2 signal ~62 Hz off — tune up / down“ | Nur RADE V2: eine V2-Station, um einen Träger verstimmt; die Schaltfläche **▲ / ▼ 62 Hz** stimmt nach |
| 🟢 Grün — „Synced · SNR x.x dB" | Dekodierung läuft — Sprache ist zu hören |

### Wenn Sie den Decoder abschalten

Betriebsart und Durchlassbereich kehren automatisch zum korrekten Standard für die aktuelle Frequenz zurück, wie in `bands-config.js` festgelegt — genau wie bei FAX, NAVTEX, FSK.

---

## FreeDV Reporter, nur Empfang

Die Station kann sich im [FreeDV Reporter](https://qso.freedv.org) als **reine Empfangsstation** eintragen, damit FreeDV-Funker sehen, dass sie dort gehört werden:

- **Eine Zeile pro Frequenz.** Jede Frequenz, auf der Hörer einen RADE-Decoder laufen lassen, bekommt eine eigene Zeile unter Rufzeichen und Locator der Station; Hörer, die weniger als 300 Hz auseinander liegen, teilen sich eine Zeile. Höchstens **4 Zeilen**: sind mehr Frequenzen belegt, werden die mit den meisten Hörern eingetragen.
- Eine Zeile erscheint, wenn ein Hörer **10 Sekunden** auf einer Frequenz geblieben ist, und verschwindet **30 Sekunden**, nachdem ihr letzter Hörer gegangen ist oder weggedreht hat.
- Jede Zeile meldet, was ihre Decoder hören: die Betriebsart (**RADEV1** oder **RADEV2**), den SNR und die aus den Durchgängen gelesenen Rufzeichen (siehe [Gehörte Rufzeichen](#gehörte-rufzeichen)). Ihre Nachricht lautet *PhantomSDR-Plus WebSDR, receive only*, ihre Software *PhantomSDR-Plus* mit der Version.
- Über die Hörer wird nichts gemeldet: keine Adressen, Namen oder Anzahlen.
- In der Liste **FreeDV Reporter** im RADE-Fenster werden die eigenen Zeilen dieser Station hellblau hervorgehoben, mit der Marke *this receiver* neben dem Rufzeichen (Screenreader sagen ebenfalls *this receiver*) und stehen ganz oben, noch vor den sendenden Stationen. Ein Funkgerät des Sysops mit demselben Rufzeichen wird nicht markiert.

**Einschalten.** Ab Werk ist es **aus**. Im **Dashboard** des Admin-Panels, Karte **SYSTEM HEALTH**, **FreeDV Reporter, receive only** unter den RADE-Zeilen ankreuzen; die Zeile darunter sagt dann *on as SV1ABC KM17VX - listed while listeners decode RADE* oder welche Frequenzen eingetragen sind. Das Abwählen nimmt alle Zeilen binnen weniger Sekunden heraus. Die Einstellung steht in `admin_config.json` (`"freedv_reporter": true`).

**Was es braucht:**

- `siteCallsign` (oder ein Rufzeichen in `siteSysop`) und `siteGridSquare` in `frontend/site_information.json`; der Locator wird sechsstellig gesendet.
- Den RADE-Sidecar (`rade_helper.py`, siehe [Steuerung des Sidecars](#steuerung-des-sidecars)): er hält die Verbindungen zu qso.freedv.org, die Station braucht also ausgehenden https-Zugang.
- Für Rufzeichen von RADE V2 den V2-Decoder mit dem Rufzeichen-Patch: `./update_rade.sh` (oder **⬆ SOFTWARE UPDATE… → Update…**) fügt ihn hinzu. Rufzeichen von RADE V1 brauchen nichts weiter.

Öffnet sich eine Zeile, schreibt `rade.log` `[FreeDV Reporter] listed as SV1ABC, receive only, on 14.2360 MHz`.

---

## NORA V2

**NORA V2** ist ein neuronales Digital-Voice-Verfahren von Pieter Ibelings, N4IP ([github.com/ibelinp/nora-vocoder](https://github.com/ibelinp/nora-vocoder), MIT-Lizenz). Es überträgt Sprache in weniger als 1 kHz in USB, etwa 1,1 bis 1,9 kHz über der Anzeige, und decodiert auch bei schwachen Signalen weiter. Anders als RADE wird es **im Browser des Hörers** decodiert: Die Seite lädt den Decoder des Autors, für das Web gebaut, mit seinen Gewichten (etwa 7 MB, einmal geladen und dann vom Browser aufbewahrt). Die Station muss dafür nichts installieren, und es decodiert ohne das RADE-Sidecar.

- **Starten.** Drücken Sie **NORA**, die dritte der sechs Tasten neben der Überschrift **Mode** (nach **PACE**, vor **MOND**, **RADE2** und **RADE1**, auch im Popup-Fenster **Modes**), oder wählen Sie **Nora v2** in der Liste **Decoder**, nach DRM. Auf `/mobile` ist es der Chip **NORA**. Eine andere der fünf Tasten wechselt direkt zu jenem Decoder; jede andere Betriebsart schaltet NORA aus.
- **Abstimmen.** Stimmen Sie auf die Frequenz der Station ab (auf 40 m 7,177 MHz). Der Decoder findet eine Station bis etwa 150 Hz daneben.
- **Das Panel** zeigt *Decoder OK*, wenn der Decoder geladen ist, und *Frame Sync*, solange er ein NORA-Signal hört, mit dem Rauschabstand, der Frequenzablage und den gehörten Rufzeichen (die letzten fünf, mit Locator, SNR und Uhrzeit UTC). Bildschirmleser sagen, wann ein Signal gefunden oder verloren wird, und lesen jedes Rufzeichen vor.
- **Ton.** Solange NORA läuft, ist der einzige Ton die decodierte Sprache: Der eigene Ton des Empfängers ist stumm, wie bei RADE. Von der Antenne bis zum Ohr fügt NORA etwa 0,6 s hinzu.
- **Verlustfreier Ton.** Jeder Digitalsprach-Decoder (RADE V1, RADE V2, NORA V2, Mondrian und PACE V1) bekommt verlustfreies FLAC, nie Opus. Solange einer läuft, teilt die Seite dem Server mit, dass sie kein Opus nimmt, und der Server hält diesen Hörer auf FLAC, auch auf einer Station mit `audio_compression` `"opus"`; C-QUAM kann ihn währenddessen nicht auf Opus umschalten. Stoppt der Decoder, kehrt der Hörer zur Einstellung der Station zurück. Nichts einzustellen.

### NORA Map

**NORA Map** im NORA-Panel öffnet eine Live-Liste der Stationen der [NORA-Karte](https://hamdv.rfcake.com) (hamdv.rfcake.com, betrieben vom Autor von NORA) auf dem eingestellten Band: Rufzeichen, Locator, Frequenz, ob sie senden, ihre Betriebsart und wen sie zuletzt gehört haben. **RADE too**, standardmäßig angehakt, fügt die RADE-Stationen der Karte hinzu. Ein Klick auf die Frequenz einer Station stimmt dorthin ab: Eine NORA-Station lässt NORA an, eine RADE-Station startet ihren RADE-Decoder. **open in tab** öffnet die Karte selbst. Der Proxy der Station holt die Liste für alle Hörer gemeinsam alle 10 Sekunden (`/nora-map.json`).

### NORA-Karte, nur Empfang

Wie bei FreeDV Reporter (siehe [FreeDV Reporter, nur Empfang](#freedv-reporter-nur-empfang)) kann sich die Station auf der NORA-Karte als **reine Empfangsstation** eintragen: eine Zeile für jede Frequenz, auf der Hörer NORA V2 laufen lassen (Hörer innerhalb von 300 Hz teilen sich eine Zeile, höchstens 4 Zeilen), mit der Betriebsart **NORAV2**, dem Rauschabstand und den gehörten Rufzeichen. Eine Zeile erscheint, nachdem ein Hörer 10 Sekunden auf einer Frequenz geblieben ist, und verschwindet 30 Sekunden nachdem der letzte gegangen ist. Über die Hörer wird nichts gemeldet. In der Liste **NORA Map** sind die eigenen Zeilen der Station mit dem Etikett *this receiver* hervorgehoben und stehen oben, und das NORA-Panel sagt dem Hörer, dass das, was der Decoder hört, auf der Karte erscheint.

**Einschalten.** Es ist standardmäßig **aus** und von FreeDV Reporter getrennt: NORA wird nie an FreeDV Reporter gesendet, und das Anhaken von FreeDV Reporter trägt die Station nicht auf der NORA-Karte ein. Haken Sie im **Dashboard** des Admin-Panels unter **SYSTEM HEALTH** **NORA map (hamdv.rfcake.com), receive only** an; die Zeile darunter sagt *on as SV1ABC KM17VX - listed while listeners decode NORA V2* oder welche Frequenzen eingetragen sind. Die Einstellung steht in `admin_config.json` (`"nora_reporter": true`).

**Was es braucht:** `siteCallsign` und `siteGridSquare`, wie für FreeDV Reporter, und das laufende RADE-Sidecar. Der Browser sagt dem Sidecar, was sein Decoder hört, und das Sidecar meldet nur Hörer, die die eigene Hörerliste der Station auf NORA V2 zeigt. Ein Hörer, bei dem NORA beim Einschalten schon lief, drückt **NORA** noch einmal. Öffnet sich eine Zeile, schreibt `rade.log` `[NORA map] listed as SV1ABC, receive only, on 7.1770 MHz`.

---

## Mondrian

**Mondrian** ist das breitere neuronale Digital-Voice-Verfahren desselben Autors, Pieter Ibelings, N4IP ([github.com/ibelinp/mondrian-vocoder](https://github.com/ibelinp/mondrian-vocoder), MIT-Lizenz): ein 2,3 kHz breites Signal in USB, 350 bis 2650 Hz über der Anzeige, das besser klingt als NORA, wenn Platz und ein gutes Signal da sind. Wie NORA V2 wird es **im Browser des Hörers** decodiert, mit den Gewichten **Mondrian Lite** des Autors (3,2 MB, einmal geladen und dann vom Browser aufbewahrt). Lite empfängt dasselbe Signal wie das volle Mondrian, von vollen und Lite-Stationen gleichermaßen, mit einem Viertel der Rechenarbeit, und kommt so auf gewöhnlichen Computern und Telefonen mit; die vollen 15-MB-Gewichte liefen auf einem schnellen PC nur etwa dreimal schneller als Echtzeit. Die Station muss dafür nichts installieren.

- **Starten.** Drücken Sie **MOND**, die vierte der sechs Tasten neben der Überschrift **Mode** (nach **PACE** und **NORA**, auch im Popup-Fenster **Modes**), oder wählen Sie **Mondrian** in der Liste **Decoder**, nach Nora v2. Auf `/mobile` ist es der Chip **MOND**. Die Betriebsart unter der Frequenz lautet **MOND** (USB, 150–2850 Hz).
- **Abstimmen.** Stimmen Sie auf die Frequenz der Station ab; der Decoder findet eine Station bis etwa 200 Hz daneben.
- **Das Panel** ist das Fenster von NORA, mit dem Titel *Mondrian*, mit denselben Anzeigen, Rauschabstand, Ablage und gehörten Rufzeichen. Mondrian, NORA und RADE können einander nicht decodieren: Beide Seiten müssen dieselbe Betriebsart verwenden.
- **NORA Map und Karteneintrag.** Die Liste **NORA Map** zeigt auch die Mondrian-Stationen, und ein Klick auf eine startet Mondrian. Ist **NORA map (hamdv.rfcake.com), receive only** an, wird die Station auch für die Hörer eingetragen, die Mondrian decodieren, mit der Betriebsart **MONDRIAN1**. Mondrian wird nie an FreeDV Reporter gesendet.
- **Träger und Störknacke (1. Januar 2027).** Der Decoder ist die Version des Autors vom 1. Januar 2027: Er findet gleichmäßige Träger auf dem Signal (ein Rundfunksender, jemand, der abstimmt) und entfernt bis zu vier gleichzeitig, und er begrenzt Störknacke. In einem Test mit zwei starken Trägern auf einem Mondrian-Signal rastete der alte Decoder nur ein Fünftel bis ein Drittel der Zeit ein und las kein Rufzeichen; der neue behielt die ganze Sprache und das Rufzeichen. Signal und Gewichte sind unverändert, alte und neue Stationen arbeiten also zusammen.

---

## PACE V1

**PACE V1** ist das neueste neuronale Digital-Voice-Verfahren desselben Autors, Pieter Ibelings, N4IP ([github.com/ibelinp/pace-vocoder](https://github.com/ibelinp/pace-vocoder), MIT-Lizenz), gemacht für schwache Signale: ein einziger Träger, nur 600 Hz breit, 1200 bis 1800 Hz über der Skalenfrequenz in USB. In den Tests des Autors kommen bei −8 dB noch die meisten Wörter durch, wo NORA V2 und RADE V2 viele verlieren; bei starken Signalen klingt NORA V2 etwas besser und hat weniger Verzögerung. Wie NORA V2 wird es **im Browser des Hörers** decodiert, mit den Gewichten des Autors (6,9 MB, einmal geladen und dann vom Browser behalten). Die Station muss dafür nichts installieren.

- **Starten.** Drücken Sie **PACE**, die zweite der sechs Tasten neben der Überschrift **Mode** (nach **AUTO**, vor **NORA**, auch im Popup-Fenster **Modes**), oder wählen Sie **PACE v1** in der Liste **Decoder**, vor Nora v2. Auf `/mobile` ist es der Chip **PACE**. Die Betriebsart unter der Frequenz lautet **PACE** (USB, 1100–1900 Hz).
- **Abstimmen.** Stimmen Sie auf die Skalenfrequenz der Station ab; der Decoder findet eine Station bis etwa 50 Hz daneben, also genauer abstimmen als bei NORA.
- **Das Fenster** ist das von NORA, mit dem Titel *PACE V1*, mit denselben Lampen, SNR, Ablage und gehörten Rufzeichen (PACE sendet das Rufzeichen am Anfang und Ende eines Durchgangs und in Pausen). Der Autor misst etwa 0,84 s vom Mund bis zum Ohr. PACE, NORA, Mondrian und RADE können einander nicht decodieren: beide Seiten müssen dieselbe Betriebsart verwenden.
- **NORA Map und der Karteneintrag.** Die Liste **NORA Map** zeigt auch die PACE-Stationen, und ein Klick auf eine startet PACE. Mit **NORA map (hamdv.rfcake.com), receive only** eingeschaltet wird die Station auch für die Hörer eingetragen, die PACE decodieren, mit der Betriebsart **PACEV1**. PACE wird nie an FreeDV Reporter gesendet.
- **Version 1.0.4 (1. Januar 2027).** Weniger Aussetzer nach verlorenem Ton (eine Soundkarte oder ein ausgelasteter Rechner, der ein paar Millisekunden verliert oder hinzufügt), bei starken Echos und wenn ein Empfangsfilter in das Signal schneidet. Der Autor verlangt ein Empfangsfilter, das mindestens 1100 bis 1900 Hz durchlässt; die Taste **PACE** stellt genau das ein, wenn Sie den Durchlassbereich also von Hand verengen, gehen Sie nicht darunter. Signal und Gewichte sind unverändert.

---

## AUTO

**AUTO** findet die Digital-Voice-Betriebsart für Sie. Es ist die erste der sechs Tasten neben der Überschrift **Mode** (vor **PACE**, auch im Popup-Fenster **Modes**); auf `/mobile` ist es der Chip **AUTO** vor **PACE**. Solange es an ist, sieht die Seite nach, welche Stationen nahe der Frequenz gemeldet sind, und startet selbst den passenden Decoder.

- **Wo es nachsieht.** In der **NORA map** (hamdv.rfcake.com) und im **FreeDV Reporter**; `/mobile` nutzt nur die NORA map. Eine Station zählt, wenn sie bis 300 Hz neben der Frequenz gemeldet ist und ihre Zeile in der Karte in den letzten 15 Minuten aktualisiert wurde. AUTO sieht alle 10 Sekunden nach und gleich nach jedem Abstimmen noch einmal.
- **Welcher Station es folgt.** Zuerst einer Station, die gerade sendet, dann der, die zuletzt gesendet hat, dann einem Funkgerät, das auf eine Betriebsart eingestellt ist (die zuletzt aktualisierte Zeile gewinnt), dann dem, was ein Hörer dort decodiert. Die eigene Nur-Empfang-Zeile dieses Empfängers wird übersprungen. Wechseln die Stationen die Betriebsart, folgt AUTO etwa 10–15 Sekunden, nachdem die Karte den Wechsel zeigt.
- **Was es tut.** Es startet den Decoder dieser Betriebsart (PACE V1, NORA V2, Mondrian, RADE V2 oder RADE V1 auf dem Seitenband, das die Station meldet) mit seiner Betriebsart und Bandbreite und stimmt auf die gemeldete Frequenz der Station ab. Stimmen Sie von Hand bis 300 Hz neben der Station ab, holt AUTO die Frequenz etwa eine Sekunde nach dem Loslassen zur Station zurück; weiter weg folgt es dem, was dort gemeldet ist.
- **Nichts gemeldet.** Der laufende Decoder bleibt, und die Taste wird orange. Der Empfänger wird auf USB gestellt, das Seitenband jeder Digital-Voice-Betriebsart (unter 10 MHz ließe das übliche LSB des Bandes eine USB-Station außerhalb des Filters).
- **Eine Station leicht neben der Frequenz.** PACE, NORA V2 und Mondrian messen die Ablage der Station. Ab 20 Hz verschiebt AUTO für diesen Durchgang nur den Empfänger auf die Station: die Abstimmung und die angezeigte Frequenz bleiben, wo sie sind, und der Empfänger kehrt zur Abstimmung zurück, sobald der Durchgang endet. Kleinere Ablagen korrigieren die Decoder selbst. Eine RADE-V2-Station, die einen Träger (etwa 62 Hz) daneben liegt und auf die RADE V2 nicht einrastet, wird 62 Hz versetzt empfangen, bis sie einrastet, und für den Rest ihres Durchgangs. RADE V1 und das eingerastete RADE V2 korrigieren ihre Ablage selbst.
- **Betriebsarten, die diese Seite nicht decodiert** (ESCHER, 700D), werden im Hinweistext der Taste genannt, und der Decoder bleibt, wie er ist.
- **Ausschalten.** Drücken Sie **AUTO** noch einmal: der Decoder läuft weiter, und hatte AUTO USB eingestellt, kommt die Betriebsart des Bandes zurück. Drücken Sie selbst eine der Voice-Tasten, schaltet sich AUTO ebenfalls aus.
- **Hinweistext und Bildschirmleser.** Der Hinweistext nennt die Station, wo sie gemeldet wurde, und eine Empfangsverschiebung; Bildschirmleser hören jede Wahl, jedes Abstimmen und jede Verschiebung, das Rufzeichen buchstabiert.

---

## Überprüfung und Fehlersuche

### Läuft der Sidecar?

```bash
ps aux | grep rade_helper | grep -v grep
ss -tlnp | grep 9012
```

### Aktivität live beobachten

```bash
tail -f ~/PhantomSDR-Plus/rade.log
```

Wenn sich ein Browser verbindet:
```
[RADE] client connected: x.x.x.x:XXXXX
[RADE] x.x.x.x:XXXXX  sps=12000 sideband=LSB
[RADE] x.x.x.x:XXXXX spawning pipeline (torch_threads=1)
```

### Browserkonsole (F12)

```
[RADE] ▶ ENABLED LSB @ 12000 Hz → helper ws://localhost:9000/rade
```
Gut — der WebSocket ist offen. Der Hz-Wert entspricht dem `audioOutputSps` Ihres Servers (typischerweise 8000–12000 Hz).

```
[RADE] sidecar socket error
```
Der Sidecar ist nicht erreichbar — prüfen Sie, ob er läuft (`ss -tlnp | grep 9012`) und ob `proxy.py` läuft.

---

## Umgebungsvariablen

| Variable | Standard | Beschreibung |
|---|---|---|
| `RADE_HELPER_PORT` | `9012` | TCP-Port, auf dem der Sidecar lauscht |
| `RADE_HELPER_HOST` | `0.0.0.0` | Bindeadresse (`127.0.0.1` hinter einem Proxy) |
| `RADAE_DIR` | `~/radae` | Wurzel des radae-Repositories |
| `RADE_MODEL` | `RADAE_DIR/model19_check3/checkpoints/checkpoint_epoch_100.pth` | Modellgewichte |
| `LPCNET_DEMO` | `RADAE_DIR/build/src/lpcnet_demo` | Binärdatei lpcnet_demo |
| `RADE_AUXDATA` | `1` | Auf `0` setzen, um `--noauxdata` an `radae_rxe.py` zu übergeben |
| `RADE_TORCH_THREADS` | `1` | PyTorch-/OpenBLAS-Threads je `radae_rxe.py`-Instanz — begrenzt die CPU-Last |
| `RADE_PIN_CORES` | `1` | Bindet jede Dekodierkette an einen eigenen Kernsatz; `0` deaktiviert das Pinning |
| `RADE_CORES_PER_CLIENT` | `2` | Zugewiesene Kerne pro Client, wenn Pinning aktiv ist |
| `RADE_C_DIR` | `~/rade_c` | Wurzel von rade_c (RADE V2) |
| `RADE_C_RX` | `RADE_C_DIR/build/src/rade_rx_iq` (`radae_rx`) | Empfangsprogramm von rade_c |
| `RADE_C_LPCNET` | `RADE_C_DIR/build/src/lpcnet_demo` | Das eigene lpcnet_demo von rade_c |
| `RADE_V2_MIN_SNR` | `-2` | Unter diesem SNR (dB) wird der V2-Ton stummgeschaltet |
| `RADE_V2_WEAK_SNR` | `-6` | Bis zu diesem SNR (dB) spielt V2 weiter, solange das Signal nach echtem V2 aussieht; auf `RADE_V2_MIN_SNR` oder höher setzen, um das abzuschalten |
| `RADE_V2_TARGET_DB` | `-16` | Pegel, auf den die V2-Sprache gebracht wird, in dBFS (`0` = aus) |

---

## Fehlerbehebung

### Rotes Banner — „Sidecar not reachable"

```bash
# Is sidecar running?
ps aux | grep rade_helper | grep -v grep

# Start it manually for testing
python3 ~/PhantomSDR-Plus/rade_helper.py &
```

---

### `lpcnet_demo: No such file or directory`

Der radae-Build wurde nicht abgeschlossen. Neu bauen:

```bash
cd ~/radae/build
cmake .. && make -j$(nproc)
ls src/lpcnet_demo     # should exist now
```

---

### Gelbe Anzeige — „Searching for signal" — rastet nie ein

- Prüfen Sie das Seitenband: RADEU (USB) auf jedem Band; RADEL nur, wenn die Station in LSB sendet (ihr Eintrag im FreeDV Reporter zeigt LSB)
- Prüfen Sie auf [qso.freedv.org](https://qso.freedv.org), ob gerade eine Station sendet
- RADE v1 nutzt 30 Träger in 1500 Hz Bandbreite — es erscheint als kompakte Gruppe im Wasserfall
- Rechnen Sie mit bis zu 1,5 Sekunden für das Einrasten
- RADE2: Zeigt das Panel *V2 signal ~62 Hz off*, dessen Schaltfläche **▲ / ▼ 62 Hz** drücken (oder um etwa 62 Hz nachstimmen)

---

### Mehrere gleichzeitige Nutzer

Jede Browserverbindung startet ihr eigenes, unabhängiges Paar aus `radae_rxe.py` + `lpcnet_demo`, sodass jeder Nutzer frei auf eine andere Frequenz abstimmen kann.

Standardmäßig nutzt `radae_rxe.py` **alle verfügbaren CPU-Kerne** für PyTorch-Matrixoperationen und verursacht damit rund 900 % CPU-Last pro Instanz. `rade_helper.py` begrenzt das mit zwei Optimierungen:

1. `OMP_NUM_THREADS=1` (sowie die MKL-/OpenBLAS-Entsprechungen) — begrenzt PyTorch auf 1 Thread
2. Mit numpy vektorisierte Audio-Konvertierungsfunktionen — beseitigen den Aufwand von Python-Schleifen

Ergebnis: Jede Instanz belegt grob **8–10 %** eines Kerns, genug für eine RADE-Dekodierung in Echtzeit. Falls Sie Tonaussetzer hören, erhöhen Sie auf 2 Threads:

```bash
RADE_TORCH_THREADS=2 ./start-rx888mk2.sh     # or your receiver's launcher
# standalone: RADE_TORCH_THREADS=2 ./rade.sh restart
```

| Gleichzeitige RADE-Nutzer | Ungefähre CPU-Last |
|---|---|
| 1 | ~9 % |
| 5 | ~45 % |
| 10 | ~90 % |
| 20 | ~180 % |

Auf einem i5-12450H (12 Threads), auf dem spectrumserver ~42 % und rx888_stream ~11 % belegen, haben Sie rund **1000 % Reserve** — genug für **20 und mehr gleichzeitige** RADE-Nutzer, bevor die CPU zum Problem wird.

---

## RADE v1 aktualisieren

**Um RADE zu aktualisieren, führen Sie `./install_rade.sh` erneut aus.** Es holt die neuesten Stände von radae und rade_c, baut sie neu und startet den Sidecar neu; der Empfänger selbst braucht keinen Neustart. Nur für den RADE-V2-Decoder genügt `./update_rade.sh` (oder **⬆ SOFTWARE UPDATE… → Update…** im Admin-Panel): Es fragt nichts und braucht kein sudo.

---

*Entwickelt und getestet auf PhantomSDR-Plus (Fork sv1btl/PhantomSDR-Plus) mit RX-888 MK2 unter Ubuntu 24.04. Der C++-Server wird nicht verändert.*

*RADE wird von David Rowe VK5DGR und dem FreeDV-Team entwickelt.* *Siehe [freedv.org/radio-autoencoder](https://freedv.org/radio-autoencoder).*

---

### Vollständige Deinstallation und Neuinstallation

Hier der komplette Rückbau, bevor install_rade.sh erneut ausgeführt wird:
1. Den Sidecar stoppen cd ~/PhantomSDR-Plus && ./rade.sh stop
2. Das radae-Repository und den Build entfernen rm -rf ~/radae
3. torch entfernen (im Benutzerverzeichnis installiert) pip3 uninstall -y torch rm -rf ~/.local/lib/python3.11/site-packages/torch*
4. Python-Pakete aus apt entfernen (optional — überspringen, wenn andere sie nutzen) sudo apt-get remove -y python3-numpy python3-scipy python3-matplotlib python3-websockets sudo apt-get autoremove -y
5. Prüfen, dass alles weg ist python3 -c "import torch" 2>&1        # should say ModuleNotFoundError ls ~/radae 2>&1                        # should say No such file or directory
6. Neuinstallation chmod +x ~/PhantomSDR-Plus/install_rade.sh ~/PhantomSDR-Plus/install_rade.sh
