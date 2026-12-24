# Zwei Rechner, eine Adresse — Sysop-Handbuch

**Zwei PhantomSDR-Plus-Rechner im selben Netz, erreichbar über eine öffentliche Adresse, mit Schaltflächen auf der Seite zum Umschalten.**

Das ist kein Cluster: Die beiden Rechner teilen sich weder die Prozessorlast noch verschmelzen sie zu einem Empfänger. Jeder behält sein eigenes Funkgerät, seinen Wasserfall, Chat und sein Admin-Panel. Für mehrere Empfänger an **einem** Rechner siehe stattdessen [Mehrere Empfänger](MULTI_RECEIVER.md).

Die Beispiele verwenden `192.168.1.10` für den öffentlichen Rechner, `192.168.1.20` für den zweiten, den DNS-Namen `myname.ddns.net` und die Ports, die `install.sh` vorschlägt. Setzen Sie Ihre eigenen Werte ein. Geben Sie beiden Rechnern eine feste lokale Adresse und installieren Sie auf beiden dieselbe PhantomSDR-Plus-Version.

---

## So funktioniert es

```
Besucher ──► Router ──► proxy.py (192.168.1.10:9000) ──┬──► Hauptempfänger  127.0.0.1:9001
                                                       └──► zweiter Empfänger  192.168.1.20:9001
```

Jeder Besucher kommt am öffentlichen Rechner an. Dessen `proxy.py` liest `receivers.toml` und reicht jeden Besucher an den gewählten Empfänger weiter:

- `http://myname.ddns.net:9000/?rx=main` — Hauptempfänger
- `http://myname.ddns.net:9000/?rx=second` — zweiter Empfänger

Eine Adresse ohne `?rx=` öffnet den zuletzt benutzten Empfänger, beim ersten Besuch den Hauptempfänger.

---

## 1. Der zweite Rechner (192.168.1.20)

Setzen Sie in der `config-….toml`, die sein Empfänger verwendet, `port` dort, wo es unter `[server]` bereits steht, und fügen Sie dort die Zeile `trusted_proxy` hinzu; fügen Sie keinen zweiten Abschnitt `[server]` hinzu:

```toml
[server]
port=9001
trusted_proxy="192.168.1.10"
```

Steht unter `[server]` eine Zeile `host="127.0.0.1"`, ändern Sie sie in `host="0.0.0.0"`, sonst erreicht der öffentliche Rechner den Empfänger nicht.

`trusted_proxy` ist die lokale Adresse des öffentlichen Rechners. Nur von dieser Adresse glaubt dieser Empfänger die eigene Adresse des Besuchers, die `proxy.py` weitergibt, und nur dem Admin-Panel dieses Rechners erlaubt er, seine Hörerliste zu lesen, zu trennen, Sperren aufzuheben und den Time Limiter zu setzen. So erscheint jeder Besucher mit seinem eigenen Standort, und die Limits pro IP und der Time Limiter zählen jeden Besucher für sich. Mehrere Adressen werden durch Kommas getrennt. Führen Sie hier nicht `setup-firewall.sh` aus: Dem Internet zugewandt ist der öffentliche Rechner.

Setzen Sie sowohl in `frontend/site_information.json` als auch in `frontend/dist/site_information.json`:

```json
"siteReceiverId": "second",
"siteReceiversList": "",
"siteIP": "http://myname.ddns.net:9000",
```

`siteReceiverId` muss mit der `id` in `receivers.toml` weiter unten übereinstimmen. Starten Sie den Empfänger neu. Läuft auf diesem Rechner eine Firewall, erlauben Sie `192.168.1.10` den Zugriff auf Port 9001.

---

## 2. Der öffentliche Rechner (192.168.1.10)

Prüfen Sie zuerst, ob er den zweiten erreicht:

```bash
curl -I http://192.168.1.20:9001/
```

Jede HTTP-Antwort ist in Ordnung. Legen Sie dann `receivers.toml` im Ordner PhantomSDR-Plus an; gibt es die Datei schon, fügen Sie nur den zweiten Block hinzu:

```toml
[[receiver]]
id = "main"
name = "HF"
port = 9001
default = true

[[receiver]]
id = "second"
name = "VHF"
host = "192.168.1.20"
port = 9001
```

Lassen Sie `launcher` im zweiten Block weg: Dieser Rechner startet jenen Empfänger nicht. Lassen Sie auch `url` weg, dann bleiben die Schaltflächen auf der Adresse, die der Besucher geöffnet hat, ob http oder https. Starten Sie den Proxy neu:

```bash
sudo systemctl restart phantomsdr-proxy
```

---

## 3. Der Router

Leiten Sie den öffentlichen Port (TCP 9000) auf `192.168.1.10` weiter. Leiten Sie nichts auf `192.168.1.20` weiter.

---

## 4. Nur https://, ohne Port in der Adresse

Dieselben zwei Empfänger können allein hinter `https://myname.ddns.net/` stehen:

```
Besucher ──► Router 443 ──► Caddy / nginx ──► proxy.py (192.168.1.10:9014) ──► Hauptempfänger / zweiter Empfänger
```

Es gibt zwei Proxys, jeder mit eigener Aufgabe: Der https-Proxy (Caddy, nginx …) hält das Zertifikat, und `proxy.py` wählt den Empfänger. Der https-Proxy muss alles an `proxy.py` auf Port 9014 senden, nie direkt an einen Empfänger.

- **Noch kein https-Proxy:** Führen Sie auf dem öffentlichen Rechner `bash setup-https.sh` aus. Es installiert Caddy und holt das Zertifikat.
- **Ihr eigener Reverse Proxy:** Führen Sie auf dem öffentlichen Rechner `bash configure-station.sh` aus und wählen Sie bei der https-Frage **3**; `bash configure-station.sh --proxy-guide` zeigt die Einstellungen dafür an. Siehe [Ihr eigener Reverse Proxy](HTTPS.md#ihr-eigener-reverse-proxy).
- **Router:** Leiten Sie TCP 80 und 443 auf den Rechner weiter, auf dem der https-Proxy läuft, und entfernen Sie die Weiterleitung von Port 9000.
- **Zweiter Rechner:** Setzen Sie `"siteIP": "https://myname.ddns.net"` in den beiden Dateien aus Schritt 1. Ein eigenes Zertifikat braucht er nicht.

Prüfen Sie es mit `bash setup-https.sh --status` und danach von außerhalb Ihres Netzes, zum Beispiel mit einem Telefon über mobile Daten.

Ohne den öffentlichen Port 9000 entfällt, was nur über einfaches http funktioniert:

- die Einträge bei websdr.org und sdr-list.xyz verwenden die http-Adresse und funktionieren möglicherweise nicht mehr;
- Kiwi-Programme können sich nicht von außen verbinden;
- Stationen, die nur http verwenden, können Ihren Empfänger nicht als Diversity-Partner nutzen;
- alte Links mit `:9000` funktionieren nicht mehr.

---

## Gut zu wissen

- **Admin-Panels.** Jeder Rechner behält sein eigenes. Starten, stoppen und aktualisieren Sie den zweiten Empfänger über sein eigenes Panel. Die Seite **Users** des öffentlichen Rechners listet die Hörer beider Rechner, mit ihren Standorten und auf der Karte; die Spalte **RX** zeigt, welchen Empfänger jeder nutzt.
- **Trennen, sperren und der Time Limiter** über das Panel des öffentlichen Rechners: Sie wirken auf beide Rechner. Ein dort gespeicherter Time Limiter wird jede Minute an den zweiten Empfänger gesendet und ersetzt den in dessen eigenem Panel gesetzten.
- **Hörerliste.** Der Tab **Users** jedes Empfängers zeigt seine eigenen Hörer mit ihren eigenen Standorten, ebenso die Namen im Wasserfall.
- **RADE, DRM und Statistik** kommen für beide Empfänger vom öffentlichen Rechner.
- **Kiwi-Programme** erreichen immer den Hauptempfänger.
- **Verzeichnisse.** Schalten Sie die eigenen Einträge des zweiten Empfängers in seiner Konfiguration aus: `register_online=false` unter `[websdr]` und `enabled=false` unter `[websdr.org]`.

---

## Fehlersuche

| Symptom | Was zu prüfen ist |
|---|---|
| `curl` bekommt keine Antwort | Der zweite Empfänger ist gestoppt, hat `host="127.0.0.1"`, oder eine Firewall sperrt Port 9001. |
| Die zweite Schaltfläche fehlt | Der Proxy führt keinen Empfänger auf, den er nicht erreicht: Wiederholen Sie den Test mit `curl`. Nach dem Anlegen von `receivers.toml` den Proxy neu starten. |
| Der vierte Hörer wird am zweiten Empfänger abgewiesen, oder jeder Hörer des zweiten Empfängers erscheint als Local | `trusted_proxy` fehlt oder ist nicht die lokale Adresse des öffentlichen Rechners; korrigieren Sie es und starten Sie den Empfänger neu. |
| Die Seite **Users** des öffentlichen Rechners meldet *Not listed: SECOND: … does not let this computer in* | Der zweite Rechner hat eine ältere Version (aktualisieren Sie ihn), oder dort fehlt `trusted_proxy`. *no answer* bedeutet, dass der zweite Empfänger gestoppt ist oder eine Firewall Port 9001 sperrt. |
| Die Seite des zweiten Empfängers hebt den Hauptempfänger hervor | Auf dem zweiten Rechner läuft eine ältere Version, die sich allein auf `siteReceiverId` stützt: Setzen Sie es auf die `id` in `receivers.toml`, oder aktualisieren Sie diesen Rechner. |
| Nach `configure-station.sh` auf dem zweiten Rechner sind die Einstellungen verloren | Es schreibt `siteIP` neu: Tragen Sie die öffentliche Adresse in beiden Dateien wieder ein. |
