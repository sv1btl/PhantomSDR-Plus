# PhantomSDR-Plus — Kratki vodič

Ovaj vodič sažima najvažnije u jednom kratkom dokumentu: kako instalirati i pokretati stanicu, kako koristiti administratorsku ploču i kako slušati na stranici prijemnika. Svaka tema završava poveznicom na potpuno poglavlje na GitHubu, gdje su sve pojedinosti.

Primjeri koriste portove koje predlaže `install.sh`: **9000** za javnu stranicu, **9001** za glavni prijemnik, **9010** za administratorsku ploču. Vaša stanica može koristiti druge.

## 1. Što je PhantomSDR-Plus

PhantomSDR-Plus pretvara računalo sa SDR prijemnikom u javni **WebSDR**: mnogo slušatelja, svaki u svom pregledniku, neovisno ugađa isti prijemnik, uz vodopad uživo, zvuk u svim uobičajenim načinima rada i više od dvadeset dekodera u samoj stranici.

### Podržani prijemnici

| Prijemnik | Uobičajena upotreba |
|---|---|
| RX-888 MkII | KV 0–30 MHz, cijelo područje odjednom |
| RTL-SDR (i Blog V4) | VHF/UHF, na primjer 2 m ili FM pojas |
| SDRplay RSP1A | KV ili VHF |
| Airspy HF+ | KV i dijelovi VHF-a |
| HackRF One | širokopojasno |
| RigExpert Fobos | KV ili VHF |

Jedno računalo može pokretati više prijemnika, svaki sa svojim gumbom u zaglavlju stranice, a dva računala mogu dijeliti jednu javnu adresu.

### Što vam treba

- 64-bitno Linux računalo: Ubuntu 22.04 / 24.04 / 26.04, Debian 12 / 13, Fedora, Arch ili openSUSE Tumbleweed.
- Barem dvojezgreni procesor i 4 GB RAM-a; preporučuju se četiri jezgre ili više, 8 GB i grafička kartica s OpenCL-om. KV 0–30 MHz s RX-888 najzahtjevniji je slučaj.
- Dobra internetska veza: svaki slušatelj prima neprekidan tok zvuka i vodopada.
- Za https:// DNS ime (dovoljno je besplatno dinamičko DNS ime).

Potpuno poglavlje: [Upute za instalaciju](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/INSTALLATION.md)

## 2. Instalacija

### Pokrenite instalacijski program

```bash
cd ~
git clone https://github.com/sv1btl/PhantomSDR-Plus
cd PhantomSDR-Plus
bash install.sh
```

Koristite skriptu za svoj sustav; sve rade isti posao:

| Sustav | Skripta |
|---|---|
| Ubuntu, Debian | `install.sh` |
| Fedora | `install_fedora.sh` |
| Arch | `install_arch.sh` |
| openSUSE Tumbleweed | `install_opensuse.sh` |

Instalacijski program najprije postavi nekoliko pitanja, zatim jednom zatraži sudo lozinku i nakon toga radi sam: od dvadeset minuta do više od sat vremena, ovisno o računalu i o tome instalira li se RADE. Na kraju pokreće prijemnik i prikazuje adresu koju koriste slušatelji. Svako pokretanje zapisuje izvještaj, `install.txt`, s rezultatom svakog koraka.

> **PhantomSDR-Plus već radi?** Nemojte ga ponovno instalirati — ažurirajte ga (poglavlje 6).

### Pitanja o stanici

| # | Pitanje |
|---|---|
| 1 | Koji prijemnik — priključeni se prepoznaje i predlaže |
| 2 | Što primati — gotovi izbori ili vlastita središnja frekvencija i brzina uzorkovanja |
| 3 | Vaša stanica — pozivni znak, ime, e-mail, lokator, grad, antena |
| 4 | Internet — vaša javna adresa ili DNS ime, upisi u imenike, https |
| 5 | Portovi i dodaci — administratorska ploča, FreeDV RADE, DRM, statistika, WebSDR relej, pokretanje s računalom |

Odgovori se spremaju u `station.conf`. Da ih kasnije promijenite, ponovno pokrenite ista pitanja; ENTER zadržava svaki odgovor:

```bash
bash configure-station.sh          # ponovno pitaj
bash configure-station.sh --show   # prikaži trenutne odgovore
```

### Jedan port na usmjerivaču

Sve što slušatelji koriste prolazi kroz jedan javni port, pa se na usmjerivaču prosljeđuje samo on:

| Port | Što | Otvoren na usmjerivaču |
|---|---|---|
| 9000 | stranica prijemnika (`proxy.py`), s `/admin`, `/rade`, `/drm`, `/stats`, `/relay` | **da, samo ovaj** |
| 9001 | prijemnik (spectrumserver) | ne |
| 9010 | administratorska ploča | ne |
| 9011 | statistika | ne |
| 9012 | FreeDV RADE dekoder | ne |
| 9013 | WebSDR diversity relej | ne |
| 9015 | DRM dekoder | ne |

Za https:// proslijedite i portove 443 i 80 (poglavlje 5).

### Dodaci koje nudi instalacijski program

- Dekodiranje digitalnog govora **FreeDV RADE** (`install_rade.sh`, može se pokrenuti i kasnije).
- Dekodiranje digitalnog kratkovalnog radija **DRM**.
- **Autorun spot reporter**: dekodiranje FT8/FT4/WSPR u pozadini, s prijavama na PSK Reporter i WSPRnet.
- **Poslužitelj statistike** i **WebSDR relej** (za prijem u diverzitetu s WebSDR-ovima).
- **Pokretanje s računalom.**

Potpuno poglavlje: [Upute za instalaciju](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/INSTALLATION.md)

## 3. Rad stanice

### Pokretanje i zaustavljanje

Svaki prijemnik ima skriptu za pokretanje nazvanu po njemu:

```bash
./start-rx888mk2.sh     # ili start-rtl.sh, start-rsp1a.sh, start-airspyhf.sh, …
./stop-websdr.sh        # zaustavlja bilo koji prijemnik
```

Skripta za pokretanje vrti prijemnik u pozadini pod watchdogom koji ga ponovno pokreće ako stane, pa ga **Ctrl+C ne zaustavlja** — koristite `./stop-websdr.sh`. Napredak se zapisuje u `logwebsdr.txt`:

```bash
tail -f logwebsdr.txt
```

Pričekajte `Server started normally`. Zatim otvorite `http://localhost:9000` na stanici ili `http://YOUR_SERVER_IP:9000` s drugog uređaja u svojoj mreži.

### Pokretanje s računalom

```bash
bash setup-autostart.sh            # skripta za pokretanje iz station.conf
bash setup-autostart.sh --remove   # više ne pokretati s računalom
```

Prijemnik se tada pokreće s računalom bez prijave korisnika i uredno se zaustavlja pri gašenju.

### Ponovna izgradnja

Nakon promjene koda ili stranice izgradite ponovno sa:

```bash
./recompile.sh --both       # ili --backend / --frontend
```

Potpuno poglavlje: [Upute za instalaciju](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/INSTALLATION.md)

## 4. Administratorska ploča

### Otvaranje

Instalacijski program postavlja ploču kad odgovorite potvrdno; inače pokrenite `./setup_admin.sh`. Otvorite:

```
http://YOUR_SERVER_IP:9000/admin
```

Prva lozinka je **`admin`**. Pri prvoj prijavi čarobnjak u jednom koraku traži novu lozinku — promijenite je odmah. Ploča i proxy rade kao systemd usluge `phantomsdr-admin` i `phantomsdr-proxy`:

```bash
sudo systemctl restart phantomsdr-admin
```

### Stranice

| Stranica | Što radi |
|---|---|
| **Dashboard** | Stanje poslužitelja, CPU i memorija, nedavni log, terminal; **System Health** (svaki prijemnik u radu ili ne, prostor na disku, zadnji pad); **UPDATES** (ažuriranje PhantomSDR-Plus i RADE ili povratak na prethodnu verziju); kartice DRM i prijema u diverzitetu |
| **Users** | Svaki slušatelj: ime ili pozivni znak, lokacija, adresa, frekvencija, način rada, dekoder, vrijeme spajanja, karta. **Kick** odspaja; **Ban ▾** blokira na 8, 16 ili 24 sata ili cijelu mrežu (AS broj ili ime pružatelja); **Time Limiter** |
| **Receivers** | Svaki prijemnik, što pokriva, njegovo pojačanje i radi li; promjena postavki, pokretanje, zaustavljanje, preimenovanje, brisanje, dodavanje novog |
| **Markers** | Vaše vlastite oznake frekvencija, popisi emisija HFCC i EiBi, crna lista |
| **Chat** | Zapis chata; brisanje pojedinih poruka ili svega |
| **Waterfall Message** | Tekst za jedan prijemnik ili sve: natpis, tekst koji klizi ili tekst upisan u vodopad |
| **Spot Reporting** | Autorun dekoder FT8/FT4/JS8/WSPR: pojasevi, načini, sati, prijave |
| **Graphs** | Takt, opterećenje i temperatura CPU-a te slušatelji, do 24 sata |
| **Visitors** | Privatna statistika posjetitelja za 1 do 31 dan |
| **Settings** | Lozinka, mape, portovi, gumbi za pokretanje/zaustavljanje, kartica **HTTPS**, **Thermal Guard**, **Alerts** (e-mail i/ili Telegram kad prijemnik prestane raditi ili se ponovno pokrene, CPU se pregrije ili se zabilježi pad) i **Backup & restore** postavki stanice |
| **Site Info**, **Config**, **Logs** | Ime, lokacija i opis stanice; uređivanje konfiguracijskih datoteka; čitanje bilo kojeg loga |

Gumb **THEME** u gornjoj traci mijenja izgled. Ploča radi i na mobitelu.

### Time Limiter

Na stranici **Users** kartica **TIME LIMITER** odspaja slušatelje koji su prestali koristiti stranicu: **Off** (zadano), 15, 30, 60 ili 120 minuta. Korištenje stranice je klik, tipka, dodir, kotačić ili CAT gumb; samo slušanje ili dekoder koji radi sam ne računaju se. Slušatelj se upozorava minutu prije (*"Are you still there?"* s **I'm here**), a nakon toga može pritisnuti **Connect again** — nitko nije blokiran. Slušatelji na računalu stanice ili u njezinoj lokalnoj mreži nikad se ne odspajaju.

Potpuno poglavlje: [Administratorska ploča](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/ADMIN_PANEL_SETUP.md)

## 5. Više prijemnika, dva računala, https

### Drugi prijemnik na istom računalu

```bash
./add-receiver.sh
```

Pita koji prijemnik i što treba pokrivati, instalira njegov upravljački program, zapisuje postavke, dodaje ga u `receivers.toml` i pokreće ga. Stranica **Receivers** na ploči radi isto s **ADD NEW RECEIVER**. Slušatelji tada vide gumb za svaki prijemnik u zaglavlju stranice; prebacivanje ide bez ponovnog učitavanja, a **Show All** prikazuje vodopade ostalih prijemnika ispod vlastitog.

Potpuno poglavlje: [Više prijemnika](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/MULTI_RECEIVER.md)

### Dva računala iza jedne adrese

Prijemnik na drugom računalu iste mreže može dijeliti javnu adresu: `proxy.py` javnog računala prosljeđuje svakog slušatelja prijemniku koji je odabrao. Ukratko:

- Na drugom računalu, u `config-….toml` njegova prijemnika pod `[server]`, postavite `port=9001`, `host="0.0.0.0"` i `trusted_proxy="<lokalna adresa javnog računala>"`.
- Na javnom računalu dodajte u `receivers.toml` blok s `host = "<adresa drugog računala>"`, zatim `sudo systemctl restart phantomsdr-proxy`.
- Na usmjerivaču proslijedite samo port javnog računala.

S `trusted_proxy` drugi prijemnik vidi vlastitu adresu i lokaciju svakog posjetitelja, a ploča javnog računala prikazuje, izbacuje, blokira i vremenski ograničava slušatelje obaju. Na oba računala instalirajte istu verziju PhantomSDR-Plus.

Potpuno poglavlje: [Dva računala, jedna adresa](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/TWO_COMPUTERS.md)

### https://

S https:// preglednik prikazuje lokot i daje stranici bolji put zvuka. Trebate DNS ime i portove 443 i 80 proslijeđene na stanicu, uz 9000. Odaberite https među pitanjima o stanici ili, na stanici koja već radi:

```bash
bash setup-https.sh
bash setup-https.sh --status
```

Instalira Caddy, koji dobiva besplatni Let's Encrypt certifikat i sam ga obnavlja. Http adresa i dalje radi.

Potpuno poglavlje: [Siguran pristup (HTTPS)](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/HTTPS.md)

## 6. Ažuriranje stanice

### S administratorske ploče

Kartica **UPDATES** na Dashboardu pokazuje ima li GitHub noviju verziju i ažurira jednim gumbom; prikazuje log i može se vratiti na prethodnu verziju. Ondje se ažurira i RADE V2 dekoder.

### Iz naredbenog retka

```bash
cd ~/PhantomSDR-Plus
bash update.sh
```

Pokazuje što bi se promijenilo i pita **Update these files now?** (ENTER znači ne). Odgovorite `y` i ono zaustavlja usluge stanice, sprema kopiju svake datoteke koju zamjenjuje u `update-backups/`, zapisuje nove datoteke, ponovno gradi ono što se promijenilo i sve ponovno pokreće.

- **Vaše vlastite datoteke nikad se ne diraju**: `station.conf`, `config-….toml` prijemnika, oznake, `admin_config.json`, podaci o stanici, popis frekvencija, povijest chata, logovi.
- Za datoteku koju ste sami mijenjali (npr. skriptu za pokretanje) pita vas: zadržati svoju, uzeti novu ili zadržati obje.
- **Poništavanje** zadnjeg ažuriranja: `./update.sh --restore LAST`.
- Stara instalacija bez `update.sh` preuzima ga jednom:

```bash
curl -fLO https://raw.githubusercontent.com/sv1btl/PhantomSDR-Plus/main/update.sh
```

RADE dekoderi ažuriraju se s `./install_rade.sh` (ili `./update_rade.sh` samo za V2).

Potpuno poglavlje: [Upute za instalaciju](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/INSTALLATION.md)

## 7. Slušanje — stranica prijemnika

### Prvi koraci

Otvorite adresu stanice u pregledniku, pritisnite gumb za početak i **kliknite na signal** u vodopadu: prijemnik se ondje ugađa i zvuk počinje. Upišite frekvenciju u polje frekvencije ili koristite gumbe pojaseva.

### Ugađanje

- **Klik** na vodopad ugađa; **povlačenje** pomiče prikaz.
- **Kotačić miša** iznad vodopada zumira; s **Ctrl** ili **Shift** ugađa.
- **Strelice** ugađaju s bilo kojeg mjesta: Gore/Dolje ±10 Hz, Lijevo/Desno ±100 Hz; sa **Shift** ±1 kHz / ±10 kHz, s **Ctrl** ±100 kHz / ±500 kHz.
- Na prikazu frekvencije kotačić ili klik na znamenku mijenja tu znamenku.
- **Escape** zatvara otvoreni prozor.

### Načini rada

| Način | Za |
|---|---|
| **AM**, **QUAM** | AM radiodifuzija; QUAM reproducira C-QUAM AM stereo |
| **USB**, **LSB** | amaterski govor (USB iznad 10 MHz, LSB ispod) i digitalni načini (USB) |
| **CW**, **CW-L** | Morseov kod |
| **FM**, **WBFM** | uski FM (VHF govor); širokopojasni FM radiodifuzije |
| **IQ** | sirovi signal, za softver za dekodiranje |
| **RADE**, **DRM** | FreeDV digitalni govor; Digital Radio Mondiale (poglavlje 9) |

Propusni pojas mijenja se povlačenjem njegovih rubova na vodopadu ili u prozoru **IF Filters**.

### Postavke zvuka

- **AGC** — **Auto** (zadano), **Fast**, **Medium** ili **Slow**: koliko se brzo razina vraća kad signal oslabi.
- **Filtri šuma** — **NR** (smanjenje šuma), **NB** (noise blanker, za klikove i impulse), **NS** (potiskivanje pozadinskog šuma), **AN** (automatski notch, za nosioce), **SQL** (automatski squelch) i **AI** (smanjenje šuma umjetnom inteligencijom). Slobodno se kombiniraju i nikad ne utječu na dekodere.
- **Međuspremnik** — ako se zvuk prekida, podignite međuspremnik za jedan korak; uz dobru vezu držite ga nisko radi manjeg kašnjenja.
- **Mute** i klizač **glasnoće**.

### Prikaz

- **S-metar**, analogni ili digitalni, s držanjem **Peak**.
- **Vodopad** s **Auto Adj.** za boje, 3D spektar, prikaz plana pojaseva, oznake frekvencija (klik na oznaku ugađa i, za digitalne načine, pokreće njezin dekoder) i oznake aktivnosti.
- **Graf jačine signala** i analizator zvuka.

### Još na stranici

- **Vaše ime ili pozivni znak** — vidljivo ostalim slušateljima i u chatu.
- **Chat** s ostalim slušateljima.
- **Bookmarks** — spremanje frekvencija s imenom i njihovo dijeljenje.
- **Users** — tko sluša i odakle.
- **EiBi schedule** i **Band propagation** — što se emitira i koji su pojasevi otvoreni.
- **Snimanje** zvuka ili zvuka s vodopadom.
- **Svijetla tema** — gumb sunce/mjesec prebacuje između svijetle i tamne stranice.
- **Receivers** — na stanici s više prijemnika, gumb za svaki.

### Na mobitelu

- **`/mobile`** — pojednostavljena stranica bez vodopada, s otprilike pola podataka: unos frekvencije, načini, S-metar, pojasevi, bookmarks, korisnici, chat.
- **Prošireni prikaz** — cijela stranica u rasporedu za mobitel, s vodopadom; frekvencija ostaje u sredini.

### Čitači zaslona

Stranica se može koristiti s čitačem zaslona: prečaci s **Alt+Shift**, a tekstovi dekodera i chat čitaju se naglas.

Potpuno poglavlje: [Korisnički vodič](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/USER_GUIDE.md)

## 8. Dekoderi

Svaki dekoder radi u pregledniku slušatelja, pa svaki slušatelj može dekodirati drugi signal. Pokrenite jedan njegovim gumbom u redu **Decoders** ili prebacite **Decoder** na **ON** i odaberite s popisa. Njegova ploča otvara se ispod kontrola; ponovni pritisak gumba ili **— Select decoder —** ga zaustavlja. Klik na oznaku frekvencije digitalnog načina također pokreće njegov dekoder, a **Decoder ID** prepoznaje način rada nepoznatog signala.

| Dekoder | Što dekodira | Uobičajeni način |
|---|---|---|
| **FT8**, **FT4**, **FT2** | amaterski digitalni načini za slabe signale | USB |
| **JS8** | poruke tipkovnice JS8Call | USB |
| **WSPR** | propagacijski svjetionici slabih signala | USB |
| **CW** | Morseov kod, s **CW Browserom** koji dekodira sve signale odjednom | CW |
| **QRSS** | vrlo spori CW svjetionici, kao slika | USB |
| **FLDIGI** | RTTY, PSK31/63/125, Olivia, Contestia, MFSK, DominoEX, THOR, THROB, Hellschreiber, MT63, FST4W, MSK144, ALE 2G, Packet i APRS | USB (Packet 1200 Bd: FM) |
| **SSTV** | slike televizije sporog skeniranja | USB |
| **HF FAX** | meteorološke faks karte | USB |
| **NAVTEX** | pomorske sigurnosne poruke | USB |
| **SERVICES** | HFDL poruke zrakoplova, pomorski i meteorološki RTTY, DSC, vremenski signali, selcall, utility načini | USB |
| **DRM** | digitalna radiodifuzija (dekodira se na poslužitelju) | DRM |
| **RADE** | FreeDV digitalni govor (dekodira se na poslužitelju) | USB |

Savjeti:

- Ugodite na frekvenciju koju predlaže ploča dekodera, u prikazanom načinu; većina digitalnih načina koristi USB.
- Dok je dekoder otvoren, AGC ostaje na Slow, a filtri šuma do njega ne dopiru, pa ih slobodno podesite po sluhu.
- Spotove FT8, FT4, JS8 i WSPR autorun spot reporter može prijaviti na PSK Reporter i WSPRnet pozivnim znakom stanice (poglavlje 4, Spot Reporting).

Potpuno poglavlje: [Dekoderi](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/DECODERS.md)

## 9. RADE i DRM

### FreeDV RADE

**RADE** je FreeDV način digitalnog govora: jasan govor iz slabih KV signala u oko 1,5 kHz. Obje verzije dekodira na poslužitelju stanice mali pomoćni program, instaliran s `install_rade.sh` (nudi ga instalacijski program):

- **RADE-v2U** — RADE V2, način FreeDV 3.0 i novijih, uvijek USB.
- **RADE-v1U** / **RADE-v1L** — RADE V1, na USB ili LSB.

Pritisnite gumb, ugodite stanicu na njezinu USB frekvenciju, a ploča prikazuje kad je dekoder sinkroniziran i omjer signala i šuma. Kod V2 pojavljuje se uputa **Tune up / Tune down** kad je frekvencija pomaknuta za oko 62 Hz. Klik na stanicu s popisa **FreeDV Reporter** ugađa onamo i sam bira ispravnu verziju RADE. Dekodere ažurirajte s `./install_rade.sh` ili s Dashboarda ploče.

Potpuno poglavlje: [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RADE_README.md)

### DRM

**DRM** (Digital Radio Mondiale) je digitalna radiodifuzija na kratkom i srednjem valu. Pritisnite **DRM**, odaberite emisiju i kliknite **⇒ Tune** ili ugodite na sredinu DRM kanala; čim **Audio** postane zelen, čuje se zvuk. DRM se dekodira na poslužitelju; operater na Dashboardu određuje koliko DRM slušatelja može biti istodobno.

Potpuno poglavlje: [Dekoderi](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/DECODERS.md)

## 10. Prijem u diverzitetu, KiwiSDR softver, upravljanje primopredajnikom

### Prijem u diverzitetu

Kombinirajte prijemnik s drugim prijemnikom negdje drugdje — drugim PhantomSDR-Plus, KiwiSDR-om, UberSDR-om ili WebSDR-om — i uvijek slušajte mjesto s boljim signalom. Kad jedno upadne u feding, drugo obično ne. Sve radi u pregledniku slušatelja; samo WebSDR kao partner treba WebSDR relej na stanici.

Potpuno poglavlje: [Prijem u diverzitetu](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RECEIVE_DIVERSITY.md)

### KiwiSDR softver

Kad je `[kiwi_emulation]` uključen u konfiguraciji prijemnika, softver pisan za KiwiSDR — AetherSDR, kiwiclient i drugi — spaja se izravno na stanicu, na istom portu. Isključen je dok ga ne uključite.

Potpuno poglavlje: [Emulacija KiwiSDR klijenta](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/Aether_config.md)

### Upravljanje primopredajnikom

Držite svoj primopredajnik i prijemnik na istoj frekvenciji, načinu i filtru: okrenite gumb primopredajnika i vodopad slijedi, kliknite na signal i primopredajnik se ondje ugađa, a prijemnik može utihnuti dok odašiljete. Mijenja se samo vaša vlastita sesija slušanja. Tri načina:

- **Desktop PhantomSDR+**, desktop aplikacija, s izbornikom **Rig** (Linux i Windows).
- Gumb **TCI-CAT** na stranici prijemnika, za ExpertSDR, AetherSDR, Thetis ili bilo koji Hamlib primopredajnik preko malog mosta.
- **CATsync Tool**, zaseban Windows program.

Potpuno poglavlje: [Upravljanje primopredajnikom](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RIG_CONTROL.md)

## 11. Zaštita stanice

### Ograničenja veza

Javni prijemnik može preplaviti jedna adresa koja otvara mnogo sesija. Konfiguracija prijemnika ima ograničenja po adresi pod `[limits]`: `per_ip` (slušatelji po adresi), `per_ip_sockets` i `per_ip_rate`. Odbijeni slušatelj vidi razlog, a stranica sama ne pokušava ponovno. Blokade s ploče, i one cijelih mreža, dodaju se tome.

Potpuno poglavlje: [Ograničenja veza](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/CONNECTION_LIMITS.md)

### Toplinska zaštita

WebSDR drži procesor zauzetim cijeli dan. Thermal guard zaustavlja poslužitelj ako se procesor pregrije i ponovno ga pokreće kad se ohladi, s granicama uzetima iz vašeg procesora. Isporučuje se u načinu samo zapisivanja: ništa nije zaštićeno dok ne odaberete način — ploča → **Settings** → **THERMAL GUARD** → **MODE** → `stop+restart`.

Potpuno poglavlje: [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/THERMAL_GUARD.md)

### Statistika

Neobavezni poslužitelj statistike prikuplja statistiku slušatelja za javnu stranicu **Statistics**; stranica **Visitors** na ploči vodi privatnu statistiku za operatera.

Potpuno poglavlje: [Poslužitelj statistike](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_hr.md)

## 12. Rješavanje problema

### Za slušatelje

| Problem | Pokušajte |
|---|---|
| Nema zvuka | Pritisnite gumb za početak; provjerite da kartica i računalo nisu utišani; kliknite na jak signal; probajte drugi način; ponovno učitajte stranicu (F5). |
| Izobličen zvuk | Smanjite glasnoću, koristite ispravan način (AM signal u AM), suzite filtar. |
| Zvuk se prekida ili kasni | Podignite međuspremnik za jedan korak; Wi-Fi ili kabel umjesto mobilnih podataka; zatvorite druge kartice. |
| Vodopad stoji | Provjerite vezu, zatvorite druge kartice, ponovno učitajte stranicu. |
| *Disconnected … without activity* | Time Limiter stanice; pritisnite **Connect again**. |

### Za operatere

| Problem | Provjerite |
|---|---|
| Instalacija nije uspjela | Pročitajte `install.txt`: pokazuje koji je korak pao i zašto. Nakon ispravka ponovno pokrenite instalacijski program. |
| Prijemnik se ne pokreće | `tail -f logwebsdr.txt`; je li prijemnik priključen? Pokrenite `./stop-websdr.sh`, zatim ponovno skriptu za pokretanje. |
| Uređaj nije pronađen | Iskopčajte ga i ponovno ukopčajte; nakon instalacije se odjavite i ponovno prijavite (prava grupe). Kod RTL-SDR-a ga DVB-T upravljački program jezgre ne smije držati. |
| Stranica se ne otvara s drugih računala | Vatrozid i prosljeđivanje javnog porta (9000) na usmjerivaču. |
| Port je već zauzet | Drugi program ili druga kopija prijemnika: `./stop-websdr.sh`, zatim ponovno pokretanje. |
| Ploča se ne otvara | `sudo systemctl status phantomsdr-admin phantomsdr-proxy`; ponovno ih pokrenite. |
| https ne radi | `bash setup-https.sh --status`; portovi 443 i 80 proslijeđeni, DNS ime pokazuje na vašu adresu. |
| Nakon ažuriranja nešto ne valja | `./update.sh --restore LAST` ili **back to previous** na Dashboardu. |

Potpuna poglavlja: [Upute za instalaciju](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/INSTALLATION.md), [Korisnički vodič](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/USER_GUIDE.md)

## 13. Gdje pročitati više

Potpuna dokumentacija nalazi se na GitHubu, na sedam jezika: <https://github.com/sv1btl/PhantomSDR-Plus/tree/main/docs>

| Poglavlje | Tema |
|---|---|
| [Upute za instalaciju](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/INSTALLATION.md) | zahtjevi, instalacijski programi, konfiguracija, prijemnici, ažuriranje, problemi |
| [Administratorska ploča](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/ADMIN_PANEL_SETUP.md) | svaka stranica ploče |
| [Korisnički vodič](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/USER_GUIDE.md) | svaka kontrola stranice prijemnika |
| [Dekoderi](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/DECODERS.md) | svaki dekoder, njegove frekvencije i postavke |
| [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RADE_README.md) | FreeDV RADE V1 i V2 |
| [Više prijemnika](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/MULTI_RECEIVER.md), [Dva računala](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/TWO_COMPUTERS.md), [HTTPS](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/HTTPS.md) | veće stanice i siguran pristup |
| [Prijem u diverzitetu](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RECEIVE_DIVERSITY.md), [Upravljanje primopredajnikom](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RIG_CONTROL.md), [Emulacija KiwiSDR](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/Aether_config.md) | slušanje s dva prijemnika, s vlastitim primopredajnikom, s KiwiSDR softverom |
| [Ograničenja veza](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/CONNECTION_LIMITS.md), [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/THERMAL_GUARD.md), [Poslužitelj statistike](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_hr.md) | zaštita i nadzor stanice |
| [Dodatak](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/Appendix.md) | svaka naredba u jednoj tablici |
