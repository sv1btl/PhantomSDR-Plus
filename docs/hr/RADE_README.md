# Digitalni glas RADE v1 za PhantomSDR-Plus

> **Port 9012.** Na stanici postavljenoj s `install.sh` sidecar sluša samo unutar računala, na `PORT_RADE` (9012), a stranica ga doseže kao `/rade` na javnom portu 9000 preko `proxy.py`, pa na routeru ne treba ništa otvarati.

**RADE** (Radio AutoencoDEr) vodeći je FreeDV-ov način rada digitalnog glasa na kratkim valovima. Koristi hibrid strojnog učenja i DSP-a (neuronski vokoder FARGAN) i pruža govor visoke kvalitete na KV-u pri omjerima signal/šum do −2 dB, u tek 1500 Hz RF širine pojasa — uže od SSB signala.

Ovaj dokument obrađuje potpunu integraciju prijama RADE v1 u PhantomSDR-Plus, izvedenu kao sidecar proces u Pythonu (`rade_helper.py`) koji povezuje preglednik s lancem dekodiranja `radae_rxe.py` + `lpcnet_demo`.

Dekodira i **RADE V2**, novi valni oblik FreeDV-a 3.0, gumbom **RADE2** — pogledajte [RADE V2 — RADE2](#rade-v2--rade2).

## Instalacija — kraći put

```bash
cd ~/PhantomSDR-Plus
./install_rade.sh
```

To je cijela instalacija. Skripta instalira sistemske pakete preko upravitelja paketa koji stroj ima (apt, pacman, dnf ili zypper), za ono što distribucija ne isporučuje poseže za pipom, nadograđuje `websockets` ako je verzija iz distribucije starija od 11.0 koju sidecar treba, klonira i gradi radae, provjerava težine modela, ponovno gradi frontend i pokreće sidecar. Na Ubuntuu 22.04 predaje posao skripti `install_rade_ubuntu22.sh`. `./install.sh` nudi da je pokrene u sklopu normalne instalacije, pa je na svježem stroju RADE već tu. Gradi i FreeDV-ov rade_c za RADE V2; ako taj korak ne uspije, RADE V1 se svejedno instalira.

**Ovaj dokument objašnjava kako RADE radi i kako se koristi.** Instalaciju uvijek obavlja `./install_rade.sh` (ili `./install.sh`, koji je nudi).

---

## Sadržaj

1. [Instalacija — kraći put](#instalacija--kraći-put)
2. [Kako to radi](#kako-to-radi)
3. [Pregled arhitekture](#pregled-arhitekture)
4. [RADEL naspram RADEU](#radel-naspram-radeu)
   - [RADE V2 — RADE2](#rade-v2--rade2)
5. [Preduvjeti](#preduvjeti)
6. [Upravljanje sidecarom](#upravljanje-sidecarom)
7. [Vrata 9012](#vrata-9012)
8. [Korištenje RADE-a u pregledniku](#korištenje-rade-a-u-pregledniku)
   - [FreeDV Reporter, samo prijem](#freedv-reporter-samo-prijem)
   - [NORA V2](#nora-v2)
   - [Mondrian](#mondrian)
   - [PACE V1](#pace-v1)
   - [AUTO](#auto)
9. [Provjera i otklanjanje pogrešaka](#provjera-i-otklanjanje-pogrešaka)
10. [Varijable okruženja](#varijable-okruženja)
11. [Rješavanje problema](#rješavanje-problema)
12. [Ažuriranje RADE v1](#ažuriranje-rade-v1)

---

## Kako to radi

RADE v1 ne može raditi u pregledniku — traži PyTorch i neuronski vokoder FARGAN, koji su preveliki za WASM. Rješenje je sidecar proces u Pythonu (`rade_helper.py`) koji radi na istom poslužitelju kao PhantomSDR-Plus.

> **Važno:** `freedv_rx` iz repozitorija codec2 **ne** podržava RADEV1. Lanac dekodiranja RADE u cijelosti se nalazi u zasebnom repozitoriju `radae` Davida Rowea (VK5DGR). Nemojte pokušavati koristiti codec2-ov `freedv_rx` za RADE.

Kada u pregledniku odaberete RADE:

1. Sučelje postavlja osnovnu demodulaciju na USB ili LSB — poslužitelj u C++-u demodulira SSB signal na uobičajen način.
2. Sirovi demodulirani PCM preuzima se u `audio.js` **prije** bilo kakvog utišavanja ili squelch vrata — `radae_rxe.py` treba neprekidan ulaz da bi održao sinkronizaciju okvira.
3. Svaki blok PCM-a dopunjava se nulama iz realnog f32 u kompleksni f32 (realni + 0.0 imaginarni) — upravo to `radae_rxe.py` očekuje na standardnom ulazu.
4. Sidecar te uzorke prosljeđuje u `radae_rxe.py`, koji ispisuje značajke vokodera.
5. `lpcnet_demo -fargan-synthesis` pretvara značajke u govor s16 pri 16000 Hz.
6. Sidecar pretvara s16 → f32 i vraća to pregledniku kao binarne WebSocket okvire.
7. Preglednik reproducira dekodirani govor putem Web Audio API-ja pri 16000 Hz.

Poslužitelj u C++-u (`spectrumserver.cpp`) uopće se ne mijenja.

---

## Pregled arhitekture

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

## RADEL naspram RADEU

RADE v1 uvijek se prenosi putem SSB-a. FreeDV radi RADE **na USB-u na svim pojasevima**, pa je i ovdje RADEU zadani izbor; RADEL ostaje za postaje koje još odašilju na LSB-u. Na USB-u je isti kanal 3 kHz niže na skali nego na LSB-u (7177 kHz LSB = 7174 kHz USB); FreeDV oznake na vodopadu koriste USB frekvencije.

| Način rada | Bočni pojas | Koristiti na pojasevima                  |
|------------|-------------|------------------------------------------|
| RADEU      | USB         | svi pojasevi — zadano                   |
| RADEL      | LSB         | samo za postaju koja još radi na LSB-u  |

---

## RADE V2 — RADE2

**RADE V2** je novi valni oblik FreeDV-a 3.0: širok oko 800 Hz umjesto 1500 Hz, bez pilotskih simbola i oko 3 dB osjetljiviji pri niskom SNR-u. To je stabilan FreeDV način rada. PhantomSDR-Plus ga dekodira uz RADE V1:

| Gumb | Verzija | Bočni pojas | Filtar |
|---|---|---|---|
| **RADE2** | RADE V2 | USB na svakom pojasu | 1040–1930 Hz |
| **RADE1** (RADEU / RADEL) | RADE V1 | USB / LSB | 700–2200 Hz |

V2 se dekodira na poslužitelju FreeDV-ovim prijenosom u C, **rade_c** (`rade_rx_iq --v2` i njegov vlastiti `lpcnet_demo`), izgrađenim u vlastitoj mapi `~/rade_c`, tako da se V1 instalacija u `~/radae` nikada ne dira. `./install_rade.sh` ga preuzima i gradi (korak „rade_c (RADE V2)”); ako taj korak ne uspije, samo upozorava, a RADE V1 se svejedno instalira. `rade_helper.py` koristi rade_c od sljedeće RADE2 veze — ponovno pokretanje nije potrebno — a bez njega RADE2 slušatelju javlja „RADE V2 is not installed on this station yet”. Dekodiranje V2 stoji oko 1 % jedne CPU jezgre po slušatelju (V1: oko 70–80 %).

**U eteru**

- Ugodite unutar otprilike **±30 Hz** od frekvencije stanice. Jedan nosilac dalje (oko 30–90 Hz) V2 se ne zaključava; ploča piše *V2 signal ~62 Hz off — tune up* (ili *down*) s gumbom **▲ Tune up 62 Hz** / **▼ Tune down 62 Hz** koji pomiče frekvenciju, a /mobile pokazuje isto u svojem retku stanja RADE. Uputa se pojavljuje samo kad je dekoder javlja postojano oko 2 sekunde — nikad za RADE V1 i ne na običnom govoru. Treba rade_c od 17. studenoga 2026. ili noviji.
- Svako javljanje počinje **2–3 s kasnije**: dok se V2 zaključava, zadržava signal i zatim reproducira početak javljanja.
- Ispod oko **−2 dB SNR-a** zvuk V2 se utišava, a ploča piše „Searching for signal…” — osim ako zadnje 2 sekunde izgledaju kao pravi V2 (dekoder većinu vremena vidi svoj signal, a njegova procjena frekvencije ostaje mirna); tada svira do oko **−6 dB**. Na zauzetim LSB fonijskim frekvencijama slušanima u USB-u (40 m) V2 se može zaključati na obične glasove i puštati nerazumljiv zvuk; oni nikad ne izgledaju mirno pa ostaju utišani. `RADE_V2_MIN_SNR` i `RADE_V2_WEAK_SNR` određuju oba praga.
- Između javljanja ploča se vraća na „Searching for signal…”.

**Da biste ažurirali dekoder**, pokrenite `./update_rade.sh` — ili pritisnite **⬆ SOFTWARE UPDATE… → Update…** na Dashboardu administratorske ploče — i nove RADE2 veze tada koriste novu verziju. Dohvaća i gradi najnoviji FreeDV-ov rade_c, čuva dekoder koji je radio (i vraća ga ako se novi ne da izgraditi) i ponovno gradi web-stranicu; poslužitelj se ne gradi ponovno i nijedan se prijamnik ne pokreće ponovno. `./update_rade.sh --revert` (ili **⬆ SOFTWARE UPDATE… → Go Back…**) vraća dekoder koji je posljednje ažuriranje zamijenilo. Isto ažuriranje donosi ispravke rade_c-a i prije toga: ažuriranje od 17. studenoga 2026. dodalo je uputu za ugađanje i sprječava da se V2 zaključa na stanicu pomaknutu za jedan nosilac. `install_rade.sh` i `update_rade.sh` ugrađuju u dekoder i FreeDV-ov vlastiti kod za pozivne znakove (`rade_c-patches/rade-v2-text.patch`), pa ploča RADE i FreeDV Reporter prikazuju pozivne znakove postaja V2. Zakrpa se uklanja prije ažuriranja FreeDV-ova izvornog koda i vraća prije izgradnje; ako noviji rade_c više ne odgovara zakrpi, dekoder se gradi bez nje i V2 se i dalje dekodira, bez pozivnih znakova.

---

## Preduvjeti

| Zahtjev | Verzija | Napomene |
|---|---|---|
| PhantomSDR-Plus | bilo koja | s Vite/Svelte sučeljem |
| Linux | Ubuntu 24.04+ / Debian Bookworm+ | testirano |
| Python | 3.8+ | za `rade_helper.py` i `radae_rxe.py` |
| repozitorij radae | najnoviji master | daje `radae_rxe.py` i `lpcnet_demo` |
| cmake | 3.10+ | za izgradnju `lpcnet_demo` iz radae |
| PyTorch | 2.0+ | traži ga `radae_rxe.py` |
| Node.js | 16+ | za `npm run build` |
| websockets (Python) | 10–16+ | `pip3 install websockets` — podržane sve verzije |
| matplotlib | bilo koja | traži ga `radae_rxe.py` pri uvozu |
| numpy | 1.23+ | obavezan; omogućuje i ponovno uzorkovanje |
| scipy | bilo koja | neobavezno, omogućuje precizno ponovno uzorkovanje |

---

## Upravljanje sidecarom

**Obično vam ne treba zasebna upravljačka skripta za RADE.** Pokretači prijamnika (`start-rx888mk2.sh`, `start-airspyhf.sh`, `start-rtl.sh`, `start-rsp1a.sh`, `start-fobos-hf.sh`, `start-fobos.sh`, `start-hackrf.sh`) sami pokreću sidecar čim se potvrdi da poslužitelj radi, ponovno ga pokreću ako se ugasi i javljaju njegovo stanje u završnom sažetku — `✔ RADE sidecar running`, ili napomena `·` koja objašnjava zašto nije aktiviran (nije instaliran, `RADE_ENABLED=0` ili nema `python3`). `./stop-websdr.sh` zaustavlja ga zajedno s poslužiteljem. Za rad poslužitelja bez RADE-a pokrenite ga s `RADE_ENABLED=0`.

`rade.sh` i dalje postoji za samostalnu upotrebu — pokretanje sidecara bez PhantomSDR-Plus pokretača ili njegovo zasebno testiranje:

```bash
chmod +x ~/PhantomSDR-Plus/rade.sh
cd ~/PhantomSDR-Plus
./rade.sh start      # start sidecar with self-restarting watchdog
./rade.sh stop       # stop sidecar + watchdog + all lpcnet_demo children
./rade.sh restart    # stop then start cleanly
./rade.sh status     # show running / stopped + process info
```

Aktivnost sidecara bilježi se u `~/PhantomSDR-Plus/rade.log`:

```bash
tail -f ~/PhantomSDR-Plus/rade.log
```

> **Nemojte miješati to dvoje dok poslužitelj radi.** Ako je čuvar nekog pokretača aktivan, vratit će sidecar u roku od otprilike pet sekundi, pa će izgledati kao da `./rade.sh stop` nije uspio. Da biste zaustavili RADE dok poslužitelj radi, pokrenite poslužitelj s `RADE_ENABLED=0` ili zaustavite sve s `./stop-websdr.sh`.

> Ako `rade.sh` pokrećete samostalno, **uvijek koristite `./rade.sh stop`** — sam `pkill -f rade_helper.py` ne pobjeđuje njegova čuvara, koji proces ponovno pokreće u roku od 3 sekunde.

---

## Vrata 9012

Sidecar sluša na TCP portu **9012**, samo unutar računala. Preglednik ga doseže preko `proxy.py` kao `/rade` na javnom portu 9000, pa na routeru ni u vatrozidu ne treba otvarati nijedan drugi port.

```bash
# Is the sidecar listening?
ss -tlnp | grep 9012
```

---

## Korištenje RADE-a u pregledniku

1. Otvorite svoje web-sučelje PhantomSDR-Plusa
2. Aktivne postaje potražite na **[qso.freedv.org](https://qso.freedv.org)**
3. Ugodite se na prikazanu frekvenciju postaje
4. U **Decoder Options** odaberite:
   - **RADE v2 · RADE2** za RADE V2, USB na svakom pojasu
   - **RADE v1 — RADEU (USB)** na svim pojasevima (uobičajeni izbor)
   - **RADE v1 — RADEL (LSB)** samo za postaju koja još odašilje na LSB-u
5. Kliknite **Decoder: ON**

### Gumb RADE1 (jedan pritisak)

Korake 4 i 5 može zamijeniti jedan pritisak. Gumb **RADE1** to radi za oba bočna pojasa: prvi pritisak pokreće RADE V1 na USB-u (gumb pokazuje *RADE1 U*), drugi ga prebacuje na LSB (*RADE1 L*), treći ga isključuje. Dostupan je na tri mjesta:

- uz naslov **Mode** na glavnoj ploči;
- u skočnom prozoru **Modes**;
- u skočnom prozoru **Bands**.

Pritisak odabire dekoder, uključuje dekoder (ON), zatvara skočni prozor u kojem ste ga pritisnuli i dovodi RADE ploču na zaslon. Gumb je plav dok RADE radi. **Ponovni pritisak na isti gumb isključuje RADE** — ploča se zatvara, a način rada i propusni pojas vraćaju se kako je opisano niže. Gumbi, padajući izbornik **Decoder Options** i gumb ON/OFF dijele isto stanje.

Gumb **RADE2** stoji ispred RADE1 na ista tri mjesta (i gumb RADE2 na `/mobile`); pokreće RADE V2 u USB-u — pogledajte [RADE V2 — RADE2](#rade-v2--rade2).

Odabir drugog načina rada dok RADE radi — gumb načina rada (LSB, USB, AM, FM, CW …), skočni prozor Modes ili tipke **l**, **u**, **a**, **q** i **f** — isključuje RADE, kao da ste ponovno pritisnuli njegov gumb, a prijemnik prelazi na odabrani način rada. Drugi gumb RADE i dalje mijenja između RADE dekodera, a promjene načina rada koje stranica napravi sama (plan pojasa pri ugađanju, poveznica) ostavljaju RADE da radi.

### FreeDV Reporter

**📡 FreeDV Reporter** u RADE ploči otvara živi popis FreeDV postaja na pojasu na koji ste ugođeni (s qso.freedv.org): pozivni znak, lokator, frekvencija, odašilju li, njihov način rada — **RADEV1** ili **RADEV2** — i koga su zadnje čuli. Mali **USB** ili **LSB** iza frekvencije bočni je pojas koji javlja sam FreeDV postaje; šalju ga samo novije verzije FreeDV-a s upravljanjem uređajem.

Kliknite frekvenciju postaje da se ugodite na nju. Kad je RADE uključen, dekoder prati postaju: postaja **RADEV2** pokreće **RADE2**; postaja **RADEV1** pokreće **RADE1** na bočnom pojasu koji javlja ili, ako ne javlja nijedan, na USB-u. Postaja koja još nije odašiljala ostavlja RADE2 uključen ako je uključen.

### Čuti pozivni znakovi

FreeDV šalje pozivni znak operatera u svakom javljanju: RADE V1 na kraju javljanja, RADE V2 svakih nekoliko sekundi tijekom njega. Dekoder ga čita, a ploča RADE prikazuje zadnjih pet ispod svog retka stanja kao **Heard VK5KVA · 12 dB · 19:21 UTC**, najnoviji prvi. Pozivni znak prikazuje se samo kad se dekodira bez pogreške, pa kod slabog signala ili signala s fadingom neka javljanja ne donesu nijedan. Pozivni znakovi RADE V2 trebaju dekoder V2 postaje izgrađen s FreeDV-ovim kodom za pozivne znakove (vidi [RADE V2](#rade-v2--rade2)).

### Stanja pokazatelja na ploči

| Pokazatelj | Značenje |
|---|---|
| 🔴 Crveno — „Connecting to sidecar…" | Port 9012 nedostupan ili sidecar ne radi |
| 🟡 Žuto — „Searching for signal…" | Sidecar spojen, RADE okvir još nije otkriven |
| 🟡 Žuto — „V2 signal ~62 Hz off — tune up / down” | Samo RADE V2: stanica V2 pomaknuta za jedan nosilac; gumb **▲ / ▼ 62 Hz** ispravlja ugađanje |
| 🟢 Zeleno — „Synced · SNR x.x dB" | Dekodiranje — govor se reproducira |

### Kada isključite dekoder

Način rada i propusni pojas automatski se vraćaju na ispravnu zadanu vrijednost za trenutačnu frekvenciju, kako je određeno u `bands-config.js` — jednako kao kod FAX-a, NAVTEX-a i FSK-a.

---

## FreeDV Reporter, samo prijem

Postaja se može prikazati na [FreeDV Reporteru](https://qso.freedv.org) kao postaja **samo za prijem**, da FreeDV operateri vide da ih se ondje čuje:

- **Jedan redak po frekvenciji.** Svaka frekvencija na kojoj slušatelji koriste dekoder RADE dobiva svoj redak, pod pozivnim znakom i lokatorom postaje; slušatelji udaljeni manje od 300 Hz dijele redak. Najviše **4 retka**: kad se koristi više frekvencija, prikazuju se one s najviše slušatelja.
- Redak se pojavljuje kad slušatelj ostane **10 sekundi** na frekvenciji, a nestaje **30 sekundi** nakon što ga zadnji slušatelj napusti ili se ugodi drugamo.
- Svaki redak javlja što čuju njegovi dekoderi: način rada (**RADEV1** ili **RADEV2**), SNR i pozivne znakove pročitane iz javljanja (vidi [Čuti pozivni znakovi](#čuti-pozivni-znakovi)). Njegova poruka je *PhantomSDR-Plus WebSDR, receive only*, a softver *PhantomSDR-Plus* s verzijom.
- O slušateljima se ne javlja ništa: ni adrese, ni imena, ni broj.
- U popisu **FreeDV Reporter** u prozoru RADE vlastiti redovi ove stanice istaknuti su svijetloplavo, s oznakom *this receiver* pokraj pozivnog znaka (čitači zaslona također kažu *this receiver*) i dolaze prvi, iznad stanica koje odašilju. Radio sysopa s istim pozivnim znakom nije označen.

**Uključivanje.** Zadano je **isključeno**. Na **Dashboardu** admin panela, u kartici **SYSTEM HEALTH**, označite **FreeDV Reporter, receive only** ispod redaka RADE; redak ispod tada kaže *on as SV1ABC KM17VX - listed while listeners decode RADE* ili koje su frekvencije prikazane. Uklanjanjem oznake svi redci nestaju za nekoliko sekundi. Postavka se čuva u `admin_config.json` (`"freedv_reporter": true`).

**Što treba:**

- `siteCallsign` (ili pozivni znak u `siteSysop`) i `siteGridSquare` u `frontend/site_information.json`; lokator se šalje sa 6 znakova.
- RADE sidecar (`rade_helper.py`, vidi [Upravljanje sidecarom](#upravljanje-sidecarom)): on drži veze s qso.freedv.org, pa postaja treba odlazni https pristup.
- Za pozivne znakove RADE V2, dekoder V2 izgrađen sa zakrpom za pozivne znakove: `./update_rade.sh` (ili **⬆ SOFTWARE UPDATE… → Update…**) je dodaje. Pozivni znakovi RADE V1 ne trebaju ništa više.

Kad se redak otvori, `rade.log` piše `[FreeDV Reporter] listed as SV1ABC, receive only, on 14.2360 MHz`.

---

## NORA V2

**NORA V2** je neuronski digitalni glas autora Pietera Ibelingsa, N4IP ([github.com/ibelinp/nora-vocoder](https://github.com/ibelinp/nora-vocoder), licenca MIT). Prenosi govor u manje od 1 kHz na USB-u, otprilike 1,1 do 1,9 kHz iznad prikazane frekvencije, i nastavlja dekodirati i kod slabih signala. Za razliku od RADE-a dekodira se **u pregledniku slušatelja**: stranica učitava autorov dekoder, preveden za web, s njegovim težinama (oko 7 MB, učitava se jednom i zatim ga preglednik čuva). Postaja za njega ne mora ništa instalirati, i dekodira bez RADE sidecara.

- **Pokretanje.** Pritisnite **NORA**, treći od šest gumba uz naslov **Mode** (nakon **PACE**, ispred **MOND**, **RADE2** i **RADE1**, i u skočnom prozoru **Modes**), ili odaberite **Nora v2** u popisu **Decoder**, nakon DRM. Na `/mobile` to je čip **NORA**. Drugi od pet gumba prelazi izravno na taj dekoder; bilo koji drugi način rada isključuje NORA.
- **Ugađanje.** Ugodite frekvenciju postaje (na 40 m, 7,177 MHz). Dekoder pronalazi postaju do oko 150 Hz pomaka.
- **Ploča** pokazuje *Decoder OK* kad je dekoder učitan i *Frame Sync* dok čuje NORA signal, s omjerom signal/šum, pomakom frekvencije i čutim pozivnim znakovima (zadnjih pet, s lokatorom, SNR-om i vremenom UTC). Čitači zaslona javljaju kad je signal pronađen ili izgubljen i čitaju svaki pozivni znak.
- **Zvuk.** Dok NORA radi, jedini zvuk je dekodirani govor: vlastiti zvuk prijemnika je utišan, kao kod RADE-a. Od antene do uha NORA dodaje oko 0,6 s.
- **Zvuk bez gubitaka.** Svaki dekoder digitalnog govora (RADE V1, RADE V2, NORA V2, Mondrian i PACE V1) dobiva FLAC bez gubitaka, nikad Opus. Dok jedan radi, stranica javlja poslužitelju da ne prima Opus, a poslužitelj tog slušatelja drži na FLAC-u, i na postaji čiji je `audio_compression` `"opus"`; C-QUAM ga u međuvremenu ne može prebaciti na Opus. Kad dekoder stane, slušatelj se vraća na postavku postaje. Ništa se ne podešava.

### NORA Map

**NORA Map** na ploči NORA otvara popis uživo postaja s [NORA karte](https://hamdv.rfcake.com) (hamdv.rfcake.com, vodi je autor NORA-e) na pojasu na koji ste ugođeni: pozivni znak, lokator, frekvencija, odašilju li, njihov način rada i koga su zadnjeg čuli. **RADE too**, uključen prema zadanim postavkama, dodaje RADE postaje koje karta prikazuje. Kliknite frekvenciju postaje da biste je ugodili: NORA postaja zadržava NORA, RADE postaja pokreće svoj RADE dekoder. **open in tab** otvara samu kartu. Proxy postaje dohvaća popis za sve slušatelje zajedno, svakih 10 sekundi (`/nora-map.json`).

### NORA karta, samo prijem

Kao na FreeDV Reporteru (pogledajte [FreeDV Reporter, samo prijem](#freedv-reporter-samo-prijem)), postaja se može prikazati na NORA karti kao postaja **samo za prijem**: jedan redak za svaku frekvenciju na kojoj slušatelji koriste NORA V2 (slušatelji unutar 300 Hz dijele redak, najviše 4 retka), s načinom rada **NORAV2**, omjerom signal/šum i čutim pozivnim znakovima. Redak se pojavi kad slušatelj ostane 10 sekundi na frekvenciji i nestane 30 sekundi nakon što ode zadnji. O slušateljima se ništa ne javlja. U popisu **NORA Map** vlastiti retci postaje istaknuti su oznakom *this receiver* i dolaze prvi, a ploča NORA kaže slušatelju da se ono što dekoder čuje prikazuje na karti.

**Uključivanje.** Prema zadanim postavkama je **isključeno** i odvojeno od FreeDV Reportera: NORA se nikad ne šalje FreeDV Reporteru, a uključivanje FreeDV Reportera ne stavlja postaju na NORA kartu. Na **Dashboardu** admin ploče, pod **SYSTEM HEALTH**, uključite **NORA map (hamdv.rfcake.com), receive only**; redak ispod kaže *on as SV1ABC KM17VX - listed while listeners decode NORA V2* ili koje su frekvencije prikazane. Postavka se čuva u `admin_config.json` (`"nora_reporter": true`).

**Što treba:** `siteCallsign` i `siteGridSquare`, kao za FreeDV Reporter, i pokrenut RADE sidecar. Preglednik javlja sidecaru što njegov dekoder čuje, a sidecar javlja samo slušatelje koje vlastiti popis slušatelja postaje pokazuje na NORA V2. Slušatelj kojemu je NORA već radio kad je uključeno ponovno pritisne **NORA**. Kad se redak otvori, `rade.log` piše `[NORA map] listed as SV1ABC, receive only, on 7.1770 MHz`.

---

## Mondrian

**Mondrian** je širi neuronski digitalni glas istog autora, Pietera Ibelingsa, N4IP ([github.com/ibelinp/mondrian-vocoder](https://github.com/ibelinp/mondrian-vocoder), licenca MIT): signal širok 2,3 kHz na USB-u, od 350 do 2650 Hz iznad prikazane frekvencije, koji zvuči bolje od NORA-e kad ima mjesta i dobar signal. Kao NORA V2 dekodira se **u pregledniku slušatelja**, s autorovim težinama **Mondrian Lite** (3,2 MB, učitavaju se jednom i zatim ih preglednik čuva). Lite prima isti signal kao puni Mondrian, od punih i Lite postaja jednako, s četvrtinom računanja, pa stiže na običnim računalima i telefonima; pune težine od 15 MB radile su na brzom računalu samo oko tri puta brže od stvarnog vremena. Postaja za njega ne mora ništa instalirati.

- **Pokretanje.** Pritisnite **MOND**, četvrti od šest gumba uz naslov **Mode** (nakon **PACE** i **NORA**, i u skočnom prozoru **Modes**), ili odaberite **Mondrian** u popisu **Decoder**, nakon Nora v2. Na `/mobile` to je čip **MOND**. Način rada ispod frekvencije glasi **MOND** (USB, 150–2850 Hz).
- **Ugađanje.** Ugodite frekvenciju postaje; dekoder pronalazi postaju do oko 200 Hz pomaka.
- **Ploča** je prozor NORA-e, s naslovom *Mondrian*, s istim pokazivačima, omjerom signal/šum, pomakom i čutim pozivnim znakovima. Mondrian, NORA i RADE ne mogu dekodirati jedan drugoga: obje strane moraju koristiti isti način rada.
- **NORA Map i prikaz na karti.** Popis **NORA Map** prikazuje i Mondrian postaje, a klik na jednu pokreće Mondrian. Uz uključeno **NORA map (hamdv.rfcake.com), receive only**, postaja se prikazuje i za slušatelje koji dekodiraju Mondrian, s načinom rada **MONDRIAN1**. Mondrian se nikad ne šalje FreeDV Reporteru.
- **Nosioci i pucketanje (1. siječnja 2027.).** Dekoder je autorova verzija od 1. siječnja 2027.: pronalazi stalne nosioce na signalu (radiodifuzna postaja, netko tko ugađa) i uklanja do četiri odjednom, a ograničava i pucketanje statike. U testu s dva jaka nosioca na Mondrian signalu stari se dekoder sinkronizirao samo petinu do trećinu vremena i nije pročitao pozivni znak; novi je zadržao cijeli govor i pozivni znak. Signal i težine nisu promijenjeni, pa stare i nove postaje rade zajedno.

---

## PACE V1

**PACE V1** je najnoviji neuronski način rada za digitalni glas istog autora, Pietera Ibelingsa, N4IP ([github.com/ibelinp/pace-vocoder](https://github.com/ibelinp/pace-vocoder), MIT licenca), napravljen za slabe signale: jedan nosilac širok samo 600 Hz, od 1200 do 1800 Hz iznad frekvencije skale na USB-u. U autorovim testovima većina riječi prolazi i na −8 dB, gdje NORA V2 i RADE V2 gube mnoge; na jakim signalima NORA V2 zvuči malo bolje i ima manje kašnjenje. Kao NORA V2, dekodira se **u pregledniku slušatelja**, s autorovim težinama (6,9 MB, učitavaju se jednom, a zatim ih preglednik čuva). Postaja za to ne treba ništa instalirati.

- **Pokretanje.** Pritisnite **PACE**, drugi od šest gumba uz naslov **Mode** (nakon **AUTO**, ispred **NORA**, i u skočnom prozoru **Modes**), ili odaberite **PACE v1** u popisu **Decoder**, ispred Nora v2. Na `/mobile` to je čip **PACE**. Način rada ispod frekvencije glasi **PACE** (USB, 1100–1900 Hz).
- **Ugađanje.** Ugodite frekvenciju skale postaje; dekoder pronalazi postaju do oko 50 Hz pomaka, pa ugađajte pažljivije nego za NORA-u.
- **Ploča** je prozor NORA-e, s naslovom *PACE V1*, s istim lampicama, SNR-om, pomakom i čutim pozivnim znakovima (PACE šalje pozivni znak na početku i na kraju javljanja i u stankama). Autor mjeri oko 0,84 s od usta do uha. PACE, NORA, Mondrian i RADE ne mogu dekodirati jedan drugoga: obje strane moraju koristiti isti način rada.
- **NORA Map i prikaz na karti.** Popis **NORA Map** prikazuje i postaje PACE, a klik na jednu pokreće PACE. Kad je uključeno **NORA map (hamdv.rfcake.com), receive only**, postaja se prikazuje i za slušatelje koji dekodiraju PACE, s načinom rada **PACEV1**. PACE se nikad ne šalje na FreeDV Reporter.
- **Verzija 1.0.4 (1. siječnja 2027.).** Manje prekida nakon izgubljenog zvuka (zvučna kartica ili zauzeto računalo koje izgubi ili doda nekoliko milisekundi), u jakim jekama i kad prijamni filtar zareže u signal. Autor traži prijamni filtar koji propušta barem 1100 do 1900 Hz; gumb **PACE** postavlja upravo to, pa ako propusni opseg sužavate ručno, ne idite unutar njega. Signal i težine nisu promijenjeni.

---

## AUTO

**AUTO** za vas pronalazi način digitalnog glasa. To je prvi od šest gumba uz naslov **Mode** (ispred **PACE**, i u skočnom prozoru **Modes**); na `/mobile` to je čip **AUTO** ispred **PACE**. Dok je uključen, stranica gleda postaje prijavljene blizu frekvencije i sama pokreće pravi dekoder.

- **Gdje gleda.** Na **NORA map** (hamdv.rfcake.com) i u **FreeDV Reporter**; `/mobile` koristi samo NORA map. Postaja se računa kad je prijavljena unutar 300 Hz od frekvencije i kad je njezin redak na karti osvježen u zadnjih 15 minuta. AUTO gleda svakih 10 sekundi i ponovno odmah nakon svakog ugađanja.
- **Koju postaju prati.** Najprije postaju koja upravo odašilje, zatim onu koja je odašiljala najnovije, zatim radio postavljen na neki način rada (pobjeđuje redak osvježen posljednji), zatim ono što ondje dekodira neki slušatelj. Vlastiti redak ovog prijamnika „samo prijam” se preskače. Kad postaje promijene način rada, AUTO slijedi otprilike 10–15 sekundi nakon što karta pokaže promjenu.
- **Što radi.** Pokreće dekoder tog načina rada (PACE V1, NORA V2, Mondrian, RADE V2 ili RADE V1 na bočnom pojasu koji postaja prijavljuje) s njegovim načinom rada i propusnim pojasom te ugađa na frekvenciju koju postaja prijavljuje. Ako ručno ugodite unutar 300 Hz od postaje, AUTO vraća frekvenciju na nju otprilike sekundu nakon što prestanete okretati; dalje od toga prati ono što je ondje prijavljeno.
- **Ništa nije prijavljeno.** Dekoder koji radi ostaje, a gumb postaje narančast. Prijamnik se prebacuje na USB, bočni pojas svih načina digitalnog glasa (ispod 10 MHz uobičajeni LSB pojasa ostavio bi USB postaju izvan filtra).
- **Postaja malo izvan frekvencije.** PACE, NORA V2 i Mondrian mjere odstupanje postaje. Od 20 Hz naviše AUTO za to emitiranje pomiče samo prijamnik na postaju: ugađanje i prikazana frekvencija ostaju gdje jesu, a prijamnik se vraća na ugađanje čim emitiranje završi. Manja odstupanja ispravljaju sami dekoderi. RADE V2 postaju pomaknutu za jedan nosilac (oko 62 Hz), na koju se RADE V2 ne može zaključati, prima 62 Hz dalje dok se ne zaključa i do kraja njezina emitiranja. RADE V1, kao i zaključani RADE V2, sami ispravljaju svoje odstupanje.
- **Načini rada koje ova stranica ne dekodira** (ESCHER, 700D) navode se u tekstu koji se pojavi iznad gumba, a dekoder ostaje kakav jest.
- **Isključivanje.** Ponovno pritisnite **AUTO**: dekoder nastavlja raditi, a ako je AUTO postavio USB, vraća se način rada pojasa. Ako sami pritisnete neki od gumba za glas, AUTO se također isključuje.
- **Tekst iznad gumba i čitači zaslona.** Tekst iznad gumba navodi postaju, gdje je prijavljena i eventualni pomak prijama; čitači zaslona čuju svaki izbor, svako ugađanje i svaki pomak, s pozivnim znakom sricanim slovo po slovo.

---

## Provjera i otklanjanje pogrešaka

### Radi li sidecar?

```bash
ps aux | grep rade_helper | grep -v grep
ss -tlnp | grep 9012
```

### Praćenje aktivnosti uživo

```bash
tail -f ~/PhantomSDR-Plus/rade.log
```

Kada se preglednik spoji:
```
[RADE] client connected: x.x.x.x:XXXXX
[RADE] x.x.x.x:XXXXX  sps=12000 sideband=LSB
[RADE] x.x.x.x:XXXXX spawning pipeline (torch_threads=1)
```

### Konzola preglednika (F12)

```
[RADE] ▶ ENABLED LSB @ 12000 Hz → helper ws://localhost:9000/rade
```
Dobro — WebSocket je otvoren. Vrijednost u Hz odgovara `audioOutputSps` vašeg poslužitelja (obično 8000–12000 Hz).

```
[RADE] sidecar socket error
```
Sidecar nije dostupan — provjerite radi li (`ss -tlnp | grep 9012`) i radi li `proxy.py`.

---

## Varijable okruženja

| Varijabla | Zadano | Opis |
|---|---|---|
| `RADE_HELPER_PORT` | `9012` | TCP port na kojem sluša sidecar |
| `RADE_HELPER_HOST` | `0.0.0.0` | Adresa vezanja (`127.0.0.1` iza proxyja) |
| `RADAE_DIR` | `~/radae` | Korijen repozitorija radae |
| `RADE_MODEL` | `RADAE_DIR/model19_check3/checkpoints/checkpoint_epoch_100.pth` | Težine modela |
| `LPCNET_DEMO` | `RADAE_DIR/build/src/lpcnet_demo` | Binarna datoteka lpcnet_demo |
| `RADE_AUXDATA` | `1` | Postavite na `0` da se `radae_rxe.py` proslijedi `--noauxdata` |
| `RADE_TORCH_THREADS` | `1` | PyTorch/OpenBLAS dretve po instanci `radae_rxe.py` — ograničava potrošnju CPU-a |
| `RADE_PIN_CORES` | `1` | Veže svaki lanac dekodiranja uz vlastiti skup jezgri; `0` isključuje vezanje |
| `RADE_CORES_PER_CLIENT` | `2` | Jezgri dodijeljenih po klijentu kada je vezanje uključeno |
| `RADE_C_DIR` | `~/rade_c` | Korijen rade_c (RADE V2) |
| `RADE_C_RX` | `RADE_C_DIR/build/src/rade_rx_iq` (`radae_rx`) | Prijamni program rade_c |
| `RADE_C_LPCNET` | `RADE_C_DIR/build/src/lpcnet_demo` | Vlastiti lpcnet_demo rade_c-a |
| `RADE_V2_MIN_SNR` | `-2` | Ispod ovog SNR-a (dB) zvuk V2 se utišava |
| `RADE_V2_WEAK_SNR` | `-6` | Do ovog SNR-a (dB) V2 i dalje svira dok signal izgleda kao pravi V2; postavite ga na `RADE_V2_MIN_SNR` ili više da to isključite |
| `RADE_V2_TARGET_DB` | `-16` | Razina prema kojoj se dovodi govor V2, u dBFS (`0` = isključeno) |

---

## Rješavanje problema

### Crvena traka — „Sidecar not reachable"

```bash
# Is sidecar running?
ps aux | grep rade_helper | grep -v grep

# Start it manually for testing
python3 ~/PhantomSDR-Plus/rade_helper.py &
```

---

### `lpcnet_demo: No such file or directory`

Izgradnja radae nije dovršena. Izgradite ponovno:

```bash
cd ~/radae/build
cmake .. && make -j$(nproc)
ls src/lpcnet_demo     # should exist now
```

---

### Žuti pokazatelj — „Searching for signal" — nikad se ne sinkronizira

- Provjerite bočni pojas: RADEU (USB) na svim pojasevima; RADEL samo ako postaja odašilje na LSB-u (njezin unos u FreeDV Reporteru pokazuje LSB)
- Provjerite na [qso.freedv.org](https://qso.freedv.org) odašilje li neka postaja u tom trenutku
- RADE v1 koristi 30 nosilaca u 1500 Hz širine — u slapu se pojavljuje kao zbijena skupina
- Predvidite do 1,5 sekunde za uspostavu
- RADE2: ako ploča piše *V2 signal ~62 Hz off*, pritisnite njezin gumb **▲ / ▼ 62 Hz** (ili se pomaknite za oko 62 Hz)

---

### Više istodobnih korisnika

Svaka veza preglednika pokreće vlastiti neovisni par `radae_rxe.py` + `lpcnet_demo`, pa se svaki korisnik može slobodno ugoditi na drugu frekvenciju.

Prema zadanom, `radae_rxe.py` koristi **sve dostupne CPU jezgre** za matrične operacije PyTorcha, uzrokujući potrošnju CPU-a od ~900 % po instanci. `rade_helper.py` to ograničava s dvije optimizacije:

1. `OMP_NUM_THREADS=1` (i odgovarajuće MKL/OpenBLAS varijable) — ograničava PyTorch na 1 dretvu
2. Funkcije pretvorbe zvuka vektorizirane numpyjem — uklanjaju trošak Python petlji

Rezultat: svaka instanca troši otprilike **8–10 %** jedne jezgre, dovoljno za dekodiranje RADE-a u stvarnom vremenu. Ako čujete ispade zvuka, povećajte na 2 dretve:

```bash
RADE_TORCH_THREADS=2 ./start-rx888mk2.sh     # or your receiver's launcher
# standalone: RADE_TORCH_THREADS=2 ./rade.sh restart
```

| Istodobnih korisnika RADE-a | Približno opterećenje CPU-a |
|---|---|
| 1 | ~9 % |
| 5 | ~45 % |
| 10 | ~90 % |
| 20 | ~180 % |

Na i5-12450H (12 dretvi), gdje spectrumserver troši ~42 %, a rx888_stream ~11 %, imate otprilike **1000 % rezerve** — dovoljno za **20 i više istodobnih** korisnika RADE-a prije nego što CPU postane problem.

---

## Ažuriranje RADE v1

**Za ažuriranje RADE-a ponovno pokrenite `./install_rade.sh`.** Dohvaća najnovije radae i rade_c, ponovno ih gradi i ponovno pokreće sidecar; sam prijemnik ne treba ponovno pokretati. Samo za RADE V2 dekoder dovoljan je `./update_rade.sh` (ili **⬆ SOFTWARE UPDATE… → Update…** u administratorskoj ploči): ništa ne pita i ne treba sudo.

---

*Razvijeno i testirano na PhantomSDR-Plusu (fork sv1btl/PhantomSDR-Plus) s RX-888 MK2 na Ubuntuu 24.04. Poslužitelj u C++-u nije mijenjan.*

*RADE razvijaju David Rowe VK5DGR i FreeDV tim.* *Vidi [freedv.org/radio-autoencoder](https://freedv.org/radio-autoencoder).*

---

### Potpuna deinstalacija i čista ponovna instalacija

Evo potpunog uklanjanja prije ponovnog pokretanja install_rade.sh:
1. Zaustavite sidecar cd ~/PhantomSDR-Plus && ./rade.sh stop
2. Uklonite repozitorij radae i izgradnju rm -rf ~/radae
3. Uklonite torch (instaliran u korisničkom direktoriju) pip3 uninstall -y torch rm -rf ~/.local/lib/python3.11/site-packages/torch*
4. Uklonite Python pakete iz apta (neobavezno — preskočite ako ih koristi nešto drugo) sudo apt-get remove -y python3-numpy python3-scipy python3-matplotlib python3-websockets sudo apt-get autoremove -y
5. Provjerite je li sve uklonjeno python3 -c "import torch" 2>&1        # should say ModuleNotFoundError ls ~/radae 2>&1                        # should say No such file or directory
6. Čista instalacija chmod +x ~/PhantomSDR-Plus/install_rade.sh ~/PhantomSDR-Plus/install_rade.sh
