# Dva računala, jedna adresa — Priručnik za sysopa

**Dva PhantomSDR-Plus računala u istoj mreži, dostupna preko jedne javne adrese, s gumbima na stranici za prebacivanje između njih.**

To nije klaster: dva računala ne dijele procesor i ne spajaju se u jedan prijemnik. Svako zadržava vlastiti radio, vodopad, chat i administratorsku ploču. Za više prijemnika na **jednom** računalu vidi [Više prijemnika](MULTI_RECEIVER.md).

Primjeri koriste `192.168.1.10` za javno računalo, `192.168.1.20` za drugo, DNS ime `myname.ddns.net` i portove koje predlaže `install.sh`. Umjesto njih upišite svoje. Dajte obama računalima stalnu lokalnu adresu i na oba instalirajte istu verziju PhantomSDR-Plus.

---

## Kako radi

```
posjetitelj ──► usmjerivač ──► proxy.py (192.168.1.10:9000) ──┬──► glavni prijemnik  127.0.0.1:9001
                                                              └──► drugi prijemnik  192.168.1.20:9001
```

Svaki posjetitelj dolazi na javno računalo. Njegov `proxy.py` čita `receivers.toml` i prosljeđuje posjetitelja na prijemnik koji je odabrao:

- `http://myname.ddns.net:9000/?rx=main` — glavni prijemnik
- `http://myname.ddns.net:9000/?rx=second` — drugi prijemnik

Adresa bez `?rx=` otvara prijemnik koji je posjetitelj zadnji koristio, a pri prvom posjetu glavni.

---

## 1. Drugo računalo (192.168.1.20)

U datoteci `config-….toml` koju koristi njegov prijemnik postavite `port` ondje gdje već stoji pod `[server]` i ondje dodajte redak `trusted_proxy`; ne dodajte drugi odjeljak `[server]`:

```toml
[server]
port=9001
trusted_proxy="192.168.1.10"
```

Ako u `[server]` postoji redak `host="127.0.0.1"`, promijenite ga u `host="0.0.0.0"`, inače javno računalo ne može doći do prijemnika.

`trusted_proxy` je lokalna adresa javnog računala. Samo s te adrese ovaj prijemnik vjeruje posjetiteljevoj vlastitoj adresi koju prosljeđuje `proxy.py`, i samo administratorskoj ploči tog računala dopušta čitanje popisa slušatelja, izbacivanje, ukidanje blokada i postavljanje Time Limitera. Tako se svaki posjetitelj prikazuje sa svojom lokacijom, a ograničenja po IP-u i Time Limiter broje svakog posjetitelja zasebno. Više adresa odvaja se zarezima. Ovdje ne pokrećite `setup-firewall.sh`: prema internetu je okrenuto javno računalo.

I u `frontend/site_information.json` i u `frontend/dist/site_information.json` postavite:

```json
"siteReceiverId": "second",
"siteReceiversList": "",
"siteIP": "http://myname.ddns.net:9000",
```

`siteReceiverId` mora biti jednak `id`-u u datoteci `receivers.toml` u nastavku. Ponovno pokrenite prijemnik. Ako ovo računalo ima vatrozid, dopustite adresi `192.168.1.10` pristup portu 9001.

---

## 2. Javno računalo (192.168.1.10)

Najprije provjerite može li doći do drugoga:

```bash
curl -I http://192.168.1.20:9001/
```

Bilo kakav HTTP odgovor je dobar. Zatim u mapi PhantomSDR-Plus napravite `receivers.toml`; ako datoteka već postoji, dodajte samo drugi blok:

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

U drugi blok nemojte upisivati `launcher`: ovo računalo ne pokreće taj prijemnik. Nemojte upisivati ni `url`, pa gumbi ostaju na adresi koju je posjetitelj otvorio, http ili https. Ponovno pokrenite proxy:

```bash
sudo systemctl restart phantomsdr-proxy
```

---

## 3. Usmjerivač

Proslijedite javni port (TCP 9000) na `192.168.1.10`. Na `192.168.1.20` nemojte prosljeđivati ništa.

---

## 4. Samo https://, bez porta u adresi

Ista dva prijemnika mogu biti samo iza `https://myname.ddns.net/`:

```
posjetitelj ──► usmjerivač 443 ──► Caddy / nginx ──► proxy.py (192.168.1.10:9014) ──► glavni prijemnik / drugi prijemnik
```

Postoje dva proxyja i svaki ima svoj zadatak: https proxy (Caddy, nginx …) drži certifikat, a `proxy.py` odabire prijemnik. Https proxy mora sve slati na `proxy.py`, na port 9014, nikada izravno na prijemnik.

- **Još nemate https proxy:** na javnom računalu pokrenite `bash setup-https.sh`. Instalira Caddy i pribavlja certifikat.
- **Vaš vlastiti reverse proxy:** na javnom računalu pokrenite `bash configure-station.sh` i na pitanje o https-u odaberite **3**; `bash configure-station.sh --proxy-guide` ispisuje postavke za njega. Vidi [Vaš vlastiti reverse proxy](HTTPS.md#vaš-vlastiti-reverse-proxy).
- **Usmjerivač:** proslijedite TCP 80 i 443 na računalo na kojem radi https proxy i uklonite prosljeđivanje porta 9000.
- **Drugo računalo:** u dvije datoteke iz koraka 1 postavite `"siteIP": "https://myname.ddns.net"`. Vlastiti certifikat mu ne treba.

Provjerite naredbom `bash setup-https.sh --status`, a zatim izvan svoje mreže, na primjer mobitelom preko mobilnih podataka.

Bez javnog porta 9000 gubite ono što radi samo preko običnog http-a:

- unosi na websdr.org i sdr-list.xyz koriste http adresu i mogli bi prestati raditi;
- Kiwi programi ne mogu se spojiti izvana;
- stanice koje koriste samo http ne mogu uzeti vaš prijemnik kao partnera za diverziti prijam;
- stare poveznice s `:9000` prestaju raditi.

---

## Dobro je znati

- **Administratorske ploče.** Svako računalo zadržava svoju. Drugi prijemnik pokrećite, zaustavljajte i ažurirajte s njegove vlastite ploče. Stranica **Users** javnog računala prikazuje slušatelje obaju računala, s njihovim lokacijama i na karti; stupac **RX** kaže koji prijemnik tko koristi.
- **Izbacivanje, blokiranje i Time Limiter** s ploče javnog računala: djeluju na oba računala. Time Limiter spremljen ondje šalje se drugom prijemniku svake minute i zamjenjuje onaj postavljen na njegovoj vlastitoj ploči.
- **Popis slušatelja.** Kartica **Users** svakog prijemnika prikazuje njegove slušatelje s njihovim vlastitim lokacijama, kao i imena na vodopadu.
- **RADE, DRM i statistika** za oba prijemnika dolaze s javnog računala.
- **Kiwi programi** uvijek dolaze na glavni prijemnik.
- **Imenici.** Isključite vlastite unose drugog prijemnika u njegovoj konfiguraciji: `register_online=false` u `[websdr]` i `enabled=false` u `[websdr.org]`.

---

## Rješavanje problema

| Simptom | Što provjeriti |
|---|---|
| `curl` ne dobiva odgovor | Drugi prijemnik je zaustavljen, ima `host="127.0.0.1"` ili vatrozid blokira port 9001. |
| Nedostaje drugi gumb | Proxy ne prikazuje prijemnik do kojeg ne može doći: ponovite provjeru s `curl`. Nakon izrade datoteke `receivers.toml` ponovno pokrenite proxy. |
| Četvrti slušatelj odbijen je na drugom prijemniku, ili se svi slušatelji drugog prijemnika prikazuju kao Local | `trusted_proxy` nedostaje ili nije lokalna adresa javnog računala; ispravite ga i ponovno pokrenite prijemnik. |
| Stranica **Users** javnog računala javlja *Not listed: SECOND: … does not let this computer in* | Drugo računalo ima stariju verziju (ažurirajte ga) ili ondje nedostaje `trusted_proxy`. *no answer* znači da je drugi prijemnik zaustavljen ili da vatrozid blokira port 9001. |
| Stranica drugog prijemnika ističe glavni | Na drugom računalu je starija verzija, koja se oslanja samo na `siteReceiverId`: postavite ga na `id` iz `receivers.toml` ili ažurirajte to računalo. |
| Postavke su izgubljene nakon pokretanja `configure-station.sh` na drugom računalu | Skripta ponovno zapisuje `siteIP`: vratite javnu adresu u obje datoteke. |
