# PhantomSDR-Plus — Vodič

Ovaj vodič okuplja u jednom dokumentu za ispis ono što sysopu i slušatelju najviše treba: kako instalirati, postaviti i pokrenuti stanicu, kako koristiti administratorsku ploču, kako slušati putem stranice prijemnika i njezinih dekodera, i što učiniti kad nešto ne radi. Svaka tema završava poveznicom na potpuno poglavlje na GitHubu, gdje su sve pojedinosti.

Primjeri koriste portove koje predlaže `install.sh`: **9000** za javnu stranicu, **9001** za glavni prijemnik, **9002** i dalje za dodatne prijemnike, **9010** za administratorsku ploču. Vaša stanica može koristiti druge.

## 1. Što je PhantomSDR-Plus

PhantomSDR-Plus pretvara računalo s SDR prijemnikom u javni **WebSDR**: mnogo slušatelja, svaki u svom pregledniku, neovisno ugađa isti prijemnik, uz vodopad uživo, zvuk u svim uobičajenim vrstama rada i više od trideset dekodera unutar stranice. Slušatelj ne mora ništa instalirati; dovoljan je preglednik na računalu, tabletu ili mobitelu.

Stanica radi na Linuxu. Program prijemnika (`spectrumserver`) uzima uzorke iz SDR-a, izračunava vodopad za sve i demodulira zvuk za svakog slušatelja zasebno. Oko njega su mali web proxy (`proxy.py`) koji cijeloj stanici daje jedan javni port, administratorska ploča za upravljanje na daljinu i neobavezni pomoćnici za FreeDV RADE, DRM, statistiku i slanje spotova.

### Podržani prijemnici

| Prijemnik | Uobičajena uporaba | Napomene |
|---|---|---|
| RX-888 MkII | KV 0–30 MHz, cijelo područje odjednom | Izravno uzorkovanje; najteži slučaj za procesor |
| RTL-SDR (i Blog V4) | VHF/UHF, na primjer 2 m ili FM područje | Oko 2–3 MHz širine |
| SDRplay RSP1A | KV ili VHF | Preko SoapySDR-a |
| Airspy HF+ | KV i dio VHF-a | Preko SoapySDR-a |
| HackRF One | širokopojasno | |
| RigExpert Fobos | KV (izravno uzorkovanje) ili VHF/UHF | Preko SoapySDR-a |

Jedno računalo može pokretati više prijemnika, svaki sa svojim gumbom u zaglavlju stranice, a dva računala mogu dijeliti jednu javnu adresu (poglavlje 7).

### Što vam treba

| | Najmanje | Preporučeno |
|---|---|---|
| Operativni sustav | Ubuntu 22.04 / 24.04 / 26.04, Debian 12 / 13, Fedora, Arch ili openSUSE Tumbleweed, 64-bitni | Ubuntu 24.04 LTS |
| Procesor | dvojezgreni, 2 GHz ili više | četverojezgreni ili bolji (Ryzen 5 2600, Intel i5-6500T ili bolji) |
| Memorija | 4 GB | 8 GB ili više |
| Disk | 10 GB slobodno | 20 GB ili više na SSD-u |
| Grafika | — | kartica AMD ili NVIDIA s OpenCL-om, koja preuzima FFT s procesora |
| Mreža | 100 Mbit/s | 1 Gbit/s |

Svaki slušatelj prima neprekidan tok zvuka i vodopada, pa brzina slanja (upload) vaše internetske veze određuje koliko slušatelja stanica može podnijeti. Za https:// treba vam i DNS ime; besplatno dinamičko DNS ime je dovoljno.

Potpuno poglavlje: [Upute za instalaciju](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/INSTALLATION.md)

## 2. Instalacija

### Pokretanje instalacijskog programa

```bash
cd ~
git clone https://github.com/sv1btl/PhantomSDR-Plus
cd PhantomSDR-Plus
bash install.sh
```

Uzmite skriptu za svoj sustav; sve rade isti posao i izgledaju isto:

| Sustav | Skripta |
|---|---|
| Ubuntu, Debian | `install.sh` |
| Fedora | `install_fedora.sh` |
| Arch | `install_arch.sh` |
| openSUSE Tumbleweed | `install_opensuse.sh` |

Ništa ne treba pripremati ručno: nema popisa ovisnosti, Node.js-a ni OpenCL paketa. Instalacijski program najprije postavi svoja pitanja, jednom zatraži sudo lozinku i zatim radi sam: od dvadesetak minuta do znatno više od sat vremena, ovisno o računalu i o tome instalira li se RADE (njegovo preuzimanje je dugi dio). Na kraju pokreće prijemnik i ispisuje adresu koju koriste slušatelji. Svako pokretanje piše izvještaj, `install.txt`, s ishodom svakog koraka.

> **PhantomSDR-Plus već radi?** Ne instalirajte ponovno, nego ažurirajte (poglavlje 8). Ako ipak pokrenete instalacijski program, najprije nudi zaustavljanje stanice koja radi.

### Pitanja o stanici

Instalacijski program počinje s `configure-station.sh`, koji postavlja pet skupina pitanja. ENTER prihvaća vrijednost u uglatim zagradama.

| # | Pitanje | Napomene |
|---|---|---|
| 1 | Koji prijemnik | Priključeni se prepoznaje i predlaže. Za RTL-SDR pita i je li to Blog V4. |
| 2 | Što primati | Gotovi izbori za svaki prijemnik (na primjer *HF 0–30 MHz* za RX888, *2 m* za RTL-SDR), ili vlastita središnja frekvencija i brzina uzorkovanja. |
| 3 | Vaša stanica | Pozivni znak, ime, e-pošta, QTH lokator, grad i država, antena, računalo, ITU regija (predložena iz lokatora). |
| 4 | Internet | Vaša javna adresa (IP ili DNS ime), treba li prijemnik upisati na sdr-list.xyz i na kartu websdr.org, i treba li ga posluživati i preko https://. Ovdje upišite ime ili IP, ne port. |
| 5 | Portovi i dodaci | Administratorska ploča, FreeDV RADE, DRM, statistika, WebSDR relej, pokretanje pri podizanju sustava, i javni port. |

Odgovori se spremaju u `station.conf`, a iz njega čarobnjak piše sve što se mora slagati: `config-<prijemnik>.toml` prijemnika, `frontend/site_information.json` i postavke releja. Skripte za pokretanje same čitaju frekvenciju i brzinu uzorkovanja iz `station.conf`, pa ih nikad ne treba uređivati. Da biste kasnije nešto promijenili, ponovite ista pitanja; ENTER zadržava svaki odgovor, a na instaliranoj stanici promjena stiže svugdje gdje je potrebna:

```bash
bash configure-station.sh          # pitaj ponovno
bash configure-station.sh --show   # prikaži trenutne odgovore
```

### Što radi instalacijski program

| Korak | Što se događa |
|---|---|
| 1 | Nudi zaustavljanje PhantomSDR-Plus servisa koji već rade (samo na računalu koje ih ima) |
| 2 | Prepoznaje distribuciju, postavlja pitanja o stanici i traži sudo lozinku, jednom |
| 3–6 | Instalira sve ovisnosti za izgradnju, s Node.js 22 preko nvm-a ako sustavni nedostaje ili je prestar |
| 7 | Gradi program prijemnika (backend) |
| 8 | Gradi upravljački program vašeg prijemnika, s njegovim udev pravilom, kako poslužitelju nikad ne bi trebao sudo za uređaj |
| 9 | Piše `.toml` prijemnika i `site_information.json` iz vaših odgovora |
| 10–11 | Gradi stranicu za računalo i stranicu `/mobile` |
| 12 | Instalira OpenCL za grafički hardver koji pronađe |
| 13 | Instalira administratorsku ploču (ili, bez nje, samo proxy na javnom portu) |
| 14–16 | Instalira WebSDR relej, FreeDV RADE, DRM i poslužitelj statistike, ako ste ih odabrali |
| 17–19 | Dodaje emulaciju KiwiSDR klijenta i ponovno gradi backend |
| 20 | Bira akcelerator za FFT, OpenCL samo kad uređaj stvarno odgovara, inače procesor, i postavlja pokretanje pri podizanju sustava i https:// ako ste ih odabrali |
| 21–22 | Pokreće prijemnik i ispisuje sažetak: adresu, port koji treba proslijediti i svaki korak s ishodom |

### Jedan port na routeru

Sve što slušatelji koriste prolazi kroz jedan javni port, pa se samo on prosljeđuje na routeru:

| Port | Što | Otvoriti na routeru |
|---|---|---|
| 9000 | stranica prijemnika (`proxy.py`), koja nosi i `/admin`, `/rade`, `/drm`, `/stats` i `/relay` | **da, samo ovaj** |
| 9001 | glavni prijemnik (spectrumserver) | ne |
| 9002+ | dodatni prijemnici na istom računalu | ne |
| 9010 | administratorska ploča | ne |
| 9011 | poslužitelj statistike | ne |
| 9012 | FreeDV RADE dekoder | ne |
| 9013 | WebSDR relej za diverzitet | ne |
| 9014 | gdje Caddy predaje https posjetitelje `proxy.py`-u | ne |
| 9015 | DRM dekoder | ne |

Port koji je već zauzet preskače se za sljedeći slobodni. Javni port mora biti 1024 ili veći. Za https:// proslijedite i portove 443 i 80 (poglavlje 7).

### Dodaci koje nudi instalacijski program

- Dekodiranje digitalnog glasa **FreeDV RADE**, V1 i V2 (`install_rade.sh`, koji se može pokrenuti i kasnije).
- Digitalno kratkovalno emitiranje **DRM**, dekodirano na poslužitelju (`setup-drm.sh`).
- **Autorun spot reporter**: dekodiranje FT8/FT4/JS8/WSPR u pozadini s izvještajima na PSK Reporter i WSPRnet (poglavlje 6).
- **Poslužitelj statistike** za javnu stranicu statistike, i **WebSDR relej** za prijem u diverzitetu s WebSDR-ovima.
- **Pokretanje pri podizanju sustava**, i **https://** s besplatnim certifikatom.

### Što računalo treba

| | Najmanje | Preporučeno | Za RX888 na 0–30 MHz s mnogo slušatelja |
|---|---|---|---|
| CPU | dvije jezgre, 2 GHz | četiri jezgre (Ryzen 5 2600, Intel i5-6500T ili bolje) | šest jezgri ili više |
| Memorija | 4 GB | 8 GB | 16 GB |
| Disk | 10 GB slobodno | 20 GB na SSD-u | NVMe SSD |
| Grafika | — | AMD ili NVIDIA s OpenCL-om | zasebna GPU s OpenCL-om ili CUDA-om |
| Mreža | 100 Mbit/s | 1 Gbit/s | 1 Gbit/s ili bolje |

Ubuntu 24.04 LTS preporučeni je sustav; podržani su i Ubuntu 22.04 i 26.04, Debian 12 i 13, najnovija Fedora, Arch i openSUSE Tumbleweed (ne Leap). Slanje (upload) vaše internetske veze važnije je od primanja: svaki slušatelj uzima tok zvuka i vodopada.

### Napomene za svaki prijamnik

Instalacijska skripta postavlja upravljački program za prijamnik koji odaberete. Na već instaliranoj postaji isti posao sama obavlja vlastita skripta za postavljanje prijamnika; svaka instalira upravljački program, dodaje udev pravilo i grupu `plugdev`, kako prijamniku nikad ne bi trebao `sudo`. **Jednom se odjavite i ponovno prijavite** nakon toga, da grupa počne vrijediti. Skripte se mogu ponovno pokrenuti u bilo kojem trenutku za ažuriranje upravljačkog programa.

| Prijamnik | Skripta za postavljanje | Skripta za pokretanje | Provjera da je vidljiv |
|---|---|---|---|
| RX888 MkII | gradi ga instalacijska skripta; `./setup-rx888-udev.sh` za pravila | `start-rx888mk2.sh` | zapisnik pokazuje `rx888_stream running` |
| RTL-SDR (`RTL_V4=y` za Blog V4) | `./setup-rtlsdr.sh` | `start-rtl.sh` | `rtl_test` |
| SDRplay RSP1A | `./setup-rsp1a.sh` | `start-rsp1a.sh` | `SoapySDRUtil --find="driver=soapyMiri"` |
| RigExpert Fobos SDR | `./setup-fobos.sh` | `start-fobos-hf.sh` (KV) ili `start-fobos.sh` (RF) | `SoapySDRUtil --find="driver=fobos"` |
| Airspy HF+ | `./setup-airspyhf.sh` | `start-airspyhf.sh` | `SoapySDRUtil --find="driver=airspyhf"` |
| HackRF One | `./setup-hackrf.sh` | `start-hackrf.sh` | `hackrf_info` |

- **RX888 MkII.** Nakon instalacije pravila jednom izvucite i ponovno uključite uređaj. Izravno uzorkuje 0–30 MHz na 60 MSPS, najteži slučaj za računalo: grafička kartica s OpenCL-om snažno se preporučuje.
- **RTL-SDR.** Ako nije pronađen, možda ga drži DVB-T upravljački program jezgre (`lsusb | grep Realtek` pokazuje je li uključen); skripta za postavljanje stavlja taj upravljački program na crnu listu.
- **SDRplay RSP1A.** Skripta za postavljanje instalira upravljački program otvorenog koda i stavlja na crnu listu upravljačke programe jezgre `msi2500` i `msi001`, koji bi inače zauzeli uređaj. Postaja već postavljena s vlastitim API-jem tvrtke SDRplay zadržava ga: `start-rsp1a.sh` bira sam, a `grep "RSP1A driver" logwebsdr.txt` pokazuje koji je koristio.
- **RigExpert Fobos.** Prenosi jedan put odjednom: `start-fobos-hf.sh` za KV ulaze, 0–25 MHz izravnim uzorkovanjem, i `start-fobos.sh` za 25–6000 MHz; pokretanje jednog zaustavlja drugi. KV put težak je kao RX888, a njegova konfiguracija koristi OpenCL; na računalu bez njega postavite `accelerator = "none"`.
- **Airspy HF+** prenosi 912 kHz IQ-a.
- **HackRF One** prenosi jedan prozor odjednom: središte i brzina uzorkovanja u retku `RX_ARGS` skripte `start-hackrf.sh` moraju odgovarati vrijednostima `frequency` i `sps` u `config-hackrf.toml`, a konfiguracija treba `format = "s8"`.

Dodatni prijamnici na istom računalu (na primjer RX888 za KV i RTL-SDR za 2 m) dodaju se s `add-receiver.sh` (poglavlje 7).

### Kad instalacijska skripta stane

Instalacijska skripta ispisuje svaki korak s njegovom ocjenom i upisuje izvješće u `install.txt`. Kad korak ne uspije, pročitajte retke iznad njegove ocjene: paket koji nedostaje ili preuzimanje kojem je isteklo vrijeme uobičajen je uzrok; ispravite to i ponovno pokrenite instalacijsku skriptu. Odgovori na pitanja o postaji spremaju se u `station.conf`, a `.toml` prijamnika i podaci o postaji pišu se iz njih, pa promjena tih stvari pripada `bash configure-station.sh`.

Potpuno poglavlje: [Upute za instalaciju](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/INSTALLATION.md)

## 3. Postavke

Na stanici instaliranoj s pitanjima o stanici, sve iz ovog poglavlja već je napisano iz vaših odgovora. Mijenjajte to s `bash configure-station.sh` gdje je moguće; donje datoteke uređujte samo za ono što čarobnjak ne pokriva.

### Datoteka postavki prijemnika

Svaki prijemnik ima `config-<prijemnik>.toml` (na primjer `config-rx888mk2.toml` ili `config-rtl.toml`). Postavke koje ćete najvjerojatnije dirati:

| Odjeljak i ključ | Značenje |
|---|---|
| `[server] port` | vlastiti port prijemnika (9001 iza proxyja) |
| `[server] otherusers` | 1 prikazuje ostale slušatelje na vodopadu, 0 ih skriva |
| `[server] iq` | `true` nudi slušateljima način rada IQ |
| `[server] threads` | dretve poslužitelja |
| `[websdr] register_online` | upis prijemnika na sdr-list.xyz |
| `[websdr] name`, `antenna`, `grid_locator`, `hostname` | što prikazuje upis u imeniku |
| `[input] sps` | brzina uzorkovanja: određuje koliko je prijemnik širok |
| `[input] frequency` | osnovna (središnja) frekvencija u Hz |
| `[input] fft_size` | veličina FFT-a; veća daje finiju razlučivost vodopada |
| `[input] accelerator` | `"opencl"`, `"cuda"` ili `"none"` |
| `[input] audio_compression` | `"opus"` ili `"flac"` |
| `[input] analog_smeter_offset` | jedina kalibracija S-metra, za oba instrumenta |
| `[input.defaults] frequency`, `modulation` | gdje novi slušatelj počinje, i u kojoj vrsti rada |
| `[input.defaults] volume` | položaj klizača glasnoće (0–100) za novog slušatelja |
| `[limits]` | ograničenja veza po adresi (poglavlje 13) |
| `[activity]` | oznake aktivnosti: `enabled = false`, ili područja koja se prate |
| `[kiwi_emulation] enabled` | `true` dopušta spajanje KiwiSDR programa (poglavlje 12) |

Brzina uzorkovanja i veličina FFT-a idu zajedno:

| Pokrivenost | `sps` | `fft_size` |
|---|---|---|
| 2 MHz | 2048000 | 131072 |
| 3.2 MHz | 3200000 | 131072 |
| 10 MHz | 10000000 | 1048576 |
| 30 MHz | 30000000 | 2097152 |
| 60 MHz | 60000000 | 4194304 |

Promijenjeni `.toml` djeluje kad se prijemnik ponovno pokrene.

### Dva primjera

RTL-SDR na području 2 m:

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

RX-888 MkII na KV-u, 0–30 MHz izravnim uzorkovanjem:

```toml
[input]
sps = 60000000            # 0-30 MHz
fft_size = 4194304
frequency = 0             # RX-888 uzorkuje od 0 Hz
signal = "real"           # izravno uzorkovanje daje realni tok, ne IQ
accelerator = "opencl"    # "none" ako nema OpenCL uređaja
audio_compression = "flac"

[input.driver]
name = "stdin"
format = "s16"

[input.defaults]
frequency = 7120000
modulation = "LSB"
```

Držite `fft_size` na 4194304 ili više pri 60 MSPS: manji FFT kvari dekodiranje RADE-a. 8388608 udvostručuje razlučivost vodopada, a s njom i trošak procesora i memorije.

### Upravljački programi prijemnika

Instalacijski program instalira upravljački program odabranog prijemnika. Da biste dodali ili ponovno instalirali jedan na već instaliranoj stanici, pokrenite njegovu skriptu kao običan korisnik (sama poziva sudo):

| Prijemnik | Skripta upravljačkog programa | Skripta za pokretanje | Postavke |
|---|---|---|---|
| RX-888 MkII | `./setup-rx888-udev.sh` (instalacijski program gradi `rx888_stream`) | `start-rx888mk2.sh` | `config-rx888mk2.toml` |
| RTL-SDR | `./setup-rtlsdr.sh` (`RTL_V4=y` za Blog V4) | `start-rtl.sh` | `config-rtl.toml` |
| SDRplay RSP1A | `./setup-rsp1a.sh` | `start-rsp1a.sh` | `config-rsp1a.toml` |
| Airspy HF+ | `./setup-airspyhf.sh` | `start-airspyhf.sh` | `config-airspyhf.toml` |
| RigExpert Fobos | `./setup-fobos.sh` | `start-fobos-hf.sh` (KV, 0–25 MHz) / `start-fobos.sh` (25–6000 MHz) | `config-fobos-hf.toml` / `config-fobos.toml` |
| HackRF One | `./setup-hackrf.sh` | `start-hackrf.sh` | `config-hackrf.toml` |

Svaka skripta instalira udev pravilo i dodaje vas u grupu `plugdev`, kako prijemniku nikad ne bi trebao sudo: **jednom se odjavite i ponovno prijavite**, i ponovno priključite uređaj. Provjerite vidi li se s `rtl_test` (RTL-SDR), `hackrf_info` (HackRF) ili `SoapySDRUtil --find="driver=soapyMiri"` (RSP1A; `driver=fobos`, `driver=airspyhf` za ostale).

- RSP1A koristi upravljački program otvorenog koda libmirisdr-5 i ne treba nikakav pozadinski servis; SDRplayev API i dalje radi, a `start-rsp1a.sh` uzima onaj koji je instaliran.
- Fobos šalje samo jedan put odjednom; pokretanje jedne od njegove dvije skripte zaustavlja drugu. Njegove KV postavke očekuju OpenCL; bez OpenCL uređaja ondje stavite `accelerator="none"`.
- HackRF piše uzorke s predznakom, pa njegove postavke trebaju `format="s8"`.
- Kod prijemnika koji se ugađaju (RTL-SDR, Fobos RF, HackRF), frekvencija i brzina uzorkovanja u skripti za pokretanje moraju odgovarati `frequency=` i `sps=` u postavkama; pitanja o stanici drže ih usklađenima.

### Podaci o stanici

`frontend/site_information.json` sadrži ono što stranica prikazuje o stanici: `siteSysop` (ime i pozivni znak), `siteSysopEmailAddress`, `siteGridSquare`, `siteCity`, `siteHardware`, `siteReceiver`, `siteAntenna`, `siteNote`, `siteIP` (javna adresa s portom), `siteSDRBaseFrequency` i `siteSDRBandwidth`, `siteRegion` (IARU regija: 1 Europa, Afrika, Bliski istok i sjeverna Azija; 2 Amerike; 3 Azija i Pacifik) i `siteChatEnabled`. Administratorska ploča to uređuje na svojoj stranici **Site Info**; nakon promjene stranica se ponovno gradi s `./recompile.sh --frontend`.

### Oznake frekvencija

`markers.json` sadrži vaše vlastite oznake na vodopadu: repetitore, svjetionike, omiljene postaje. Najlakše ih je uređivati na stranici **Markers** administratorske ploče, koja svakoj oznaci daje i boju. Oznaka čija je vrsta rada digitalna, kao `FT8`, `NAVTEX` ili `DRM`, pokreće taj dekoder kad se klikne. Popisi emitiranja HFCC i EiBi dodaju se i ažuriraju sami; imena postaja koja ne želite mogu ići na crnu listu.

### Plan područja

`frontend/src/bands-config.js` određuje gumbe područja: granice svakog područja, njegovu zadanu frekvenciju i vrstu rada, svjetlinu (Min) i kontrast (Max) vodopada, i vrstu rada svakog odsječka, tako da ugađanje u CW ili LSB odsječak samo promijeni vrstu rada. Nakon promjene ponovno izgradite stranicu s `./recompile.sh --frontend`.

### Skripta za pokretanje

Svaka vrsta prijemnika ima skriptu za pokretanje (`start-rx888mk2.sh`, `start-rtl.sh`, `start-rsp1a.sh`, `start-airspyhf.sh`, `start-fobos.sh`, …). Ona je istovremeno pokretač i watchdog. Na stanici postavljenoj pitanjima o stanici uzima frekvenciju i brzinu uzorkovanja iz `station.conf`; inače se uređuje samo njezin blok **RECEIVER CONFIGURATION** na početku (na primjer `RX_ARGS="-f 145000000 -s 2048000 -"` za RTL-SDR). Parametri prijemnika mogu se zadati i pri pokretanju, `RX_ARGS="…" ./start-rtl.sh` (`RX888_ARGS` za RX888), a stranica **Receivers** administratorske ploče drži pojačanje u `main.env`, koji svaka skripta za pokretanje čita posljednji.

Potpuno poglavlje: [Upute za instalaciju](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/INSTALLATION.md)

## 4. Rad stanice

### Pokretanje i zaustavljanje

```bash
./start-rx888mk2.sh     # ili start-rtl.sh, start-rsp1a.sh, start-airspyhf.sh, …
./stop-websdr.sh        # zaustavlja prijemnike
```

Skripta za pokretanje vodi prijemnik u pozadini pod watchdogom koji ga ponovno pokreće ako stane, zato **Ctrl+C ga ne zaustavlja**: koristite `./stop-websdr.sh`. Na stanici s više prijemnika `start-all.sh` pokreće sve, a `./stop-websdr.sh <ime>` zaustavlja jedan.

### Provjera rada

1. Pratite dnevnik i pričekajte `Server started normally`:

```bash
tail -f logwebsdr.txt
```

2. Otvorite `http://localhost:9000` na stanici, zatim `http://YOUR_SERVER_IP:9000` s drugog uređaja u mreži, pa javnu adresu izvana (mobitel na mobilnim podacima dobar je test prosljeđivanja na routeru).
3. Kliknite na jak signal: zvuk treba krenuti, a vodopad se kretati.
4. Neko vrijeme pratite opterećenje procesora s `htop` ili na Dashboardu ploče; RX888 na 0–30 MHz bez OpenCL-a je najteži slučaj.

### Pokretanje pri podizanju sustava

```bash
bash setup-autostart.sh            # skripta za pokretanje iz station.conf
bash setup-autostart.sh --remove   # više ne pokretati pri podizanju sustava
```

Prijemnik se tada pokreće s računalom bez prijave korisnika, i uredno se zaustavlja pri gašenju.

### Ponovna izgradnja

Nakon promjene izvornog koda, plana područja ili podataka o stanici, ponovno izgradite s:

```bash
./recompile.sh --both       # ili --backend / --frontend
```

### Dnevnici

| Datoteka | Što sadrži |
|---|---|
| `logwebsdr.txt` | dnevnik glavnog prijemnika (`logwebsdr-<ime>.txt` za ostale) |
| `crash.log` | rušenja, i što je napravila toplinska zaštita |
| `install.txt` | izvještaj posljednjeg pokretanja instalacijskog programa |
| `logs/` | administratorska ploča, proxy, RADE, autorun i drugi pomoćnici |

Svi se mogu čitati, pratiti i prazniti sa stranice **Logs** administratorske ploče.

### Što se događa pri pokretanju

Skripta za pokretanje pokreće prijamnik pod njegovim watchdogom, a zatim pomoćnike koji mu pripadaju: RADE pomoćnika za RADE dekodere i, gdje je instaliran, DRM pomoćnika. SDR pokušava do tri puta prije nego što odustane, a zapisnik kaže koji je upravljački program s kojim postavkama radio. Prijamnik koji stane watchdog ponovno pokreće, pa pad slušatelje stoji jedno ponovno učitavanje. `./stop-websdr.sh` zaustavlja i watchdog, pa se ništa ne vraća samo; na postaji s više prijamnika `./stop-websdr.sh <name>` zaustavlja samo taj. U administrativnoj ploči **Settings** ima **▶ START** i **■ STOP** za zadanu skriptu za pokretanje, a stranica **Receivers** zaustavlja ili pokreće svaki prijamnik; **System Health** na Dashboardu pokazuje svaki prijamnik u eteru ili ne, s vremenom rada.

Testni prijamnik koji ne smije ometati postaju u radu treba vlastito ime instance (`PHANTOMSDR_INSTANCE=<name>` ispred naredbe), kako bi njegov chat i pomoćnici ostali odvojeni od onih prijamnika uživo.

### Kad se ne pokreće

- Najprije pročitajte `logwebsdr.txt`: zadnji redci gotovo uvijek navode uzrok.
- Pogreške OpenCL-a: postavite `accelerator = "none"` u `.toml` prijamnika da provjerite ostatak postaje, a zatim instalirajte OpenCL upravljački program za svoju grafičku karticu.
- SDR nije pronađen: izvucite ga i ponovno uključite, a USB 3 uređaj spojite na USB 3 port.
- Stranica se otvara na postaji, ali ne izvana: provjerite prosljeđivanje porta 9000 na usmjerniku i vatrozid računala; `./setup_admin.sh --firewall` ga otvara na Fedori i openSUSE-u.

Potpuno poglavlje: [Upute za instalaciju](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/INSTALLATION.md)

## 5. Administratorska ploča

### Otvaranje

Instalacijski program postavlja ploču kad odgovorite potvrdno; inače pokrenite `./setup_admin.sh`. Otvorite:

```
http://YOUR_SERVER_IP:9000/admin
```

Prva lozinka je **`admin`**. Pri prvoj prijavi čarobnjak od jednog koraka traži novu lozinku: odmah je promijenite. Ploča i proxy rade kao systemd servisi `phantomsdr-admin` i `phantomsdr-proxy`, pa se pokreću pri podizanju sustava i vraćaju nakon rušenja:

```bash
sudo systemctl restart phantomsdr-admin
sudo systemctl status phantomsdr-admin phantomsdr-proxy
```

Prije prvog ažuriranja s ploče jednom pokrenite u terminalu, kao svoj korisnik, `./setup_admin.sh --sudoers`: dopušta ploči zaustavljanje i pokretanje servisa stanice, i ništa drugo.

### Stranice

| Stranica | Što radi |
|---|---|
| **Dashboard** | Stanje poslužitelja, procesor i memorija, glavni procesi, nedavni dnevnik, terminal; **System Health**; **UPDATES**; kartice **DRM** i **Receive Diversity** |
| **Receivers** | Svaki prijemnik, što pokriva, njegovo pojačanje i je li u eteru; promjena postavki, pokretanje, zaustavljanje, preimenovanje, brisanje, dodavanje novog |
| **Config** | Pregled i uređivanje datoteka `.toml`, `.sh` i `.json` stanice |
| **Site Info** | Ime, lokacija i opis stanice |
| **Markers** | Vaše oznake frekvencija s bojama, stanje HFCC-a i EiBi-ja, trenutno ažuriranje, crna lista |
| **Spot Reporting** | Autorun dekoder FT8/FT4/JS8/WSPR (poglavlje 6) |
| **Logs** | Čitanje i praćenje bilo kojeg dnevnika; **Clear Logs** ih prazni |
| **Chat** | Dnevnik razgovora; brisanje pojedinih poruka ili svega, bez ponovnog pokretanja |
| **Graphs** | Frekvencija, opterećenje i temperatura procesora te slušatelji, od 15 minuta do 24 sata |
| **Users** | Svaki slušatelj; Kick, Ban, blokiranje mreža, Time Limiter, karta |
| **Visitors** | Privatna statistika posjetitelja za 1 do 31 dan |
| **Waterfall Message** | Tekst za jedan prijemnik ili sve, kao natpis, pokretni tekst ili upisan u vodopad |
| **Settings** | Lozinka, mape, portovi, gumbi za pokretanje i zaustavljanje, **HTTPS**, **Thermal Guard**, **Alerts**, **Backup & restore**, izgled |

Izbornik **THEME** na gornjoj traci bira Phosphor green, Amber display, Metal panel, Modern dark, Light ili Auto (svijetlo danju, tamno noću). Ispod 768 piksela ploča prelazi na raspored za mobitel s donjom trakom (**DASH**, **RX**, **USERS**, **GRAPHS**, **LOGS**, **☰ MENU**).

### Users: kick, ban i Time Limiter

Stranica **Users** prikazuje svakog slušatelja: ime ili pozivni znak, lokaciju, adresu, frekvenciju, vrstu rada, dekoder, vrijeme spajanja i koliko je dugo neaktivan, s kartom. **Kick** odspaja slušatelja; **Ban ▾** odbija njegovu adresu na 8, 16 ili 24 sata. Može se blokirati i cijela mreža, po AS broju ili imenu davatelja, protiv navale s mnogo adresa; takva blokada ostaje dok je ne uklonite.

Kartica **TIME LIMITER** odspaja slušatelje koji su prestali koristiti stranicu: **Off** (zadano), 15, 30, 60 ili 120 minuta. Korištenje je klik, tipka, dodir, kotačić miša ili CAT kontrola; samo slušanje, dekoder koji radi sam ili miš koji se samo pomiče ne računaju se. Slušatelj se upozorava minutu ranije (*„Are you still there?"* s **I'm here**) i nakon toga može pritisnuti **Connect again**: nitko nije blokiran. Slušatelji na računalu stanice ili u njezinoj lokalnoj mreži nikad se ne odspajaju.

### Receivers

Svaki prijemnik ima **✎ CHANGE SETTINGS**, **■ STOP** / **▶ START** i, za dodatni prijemnik, **DELETE**. Za dodatni prijemnik koji se ugađa, obrazac mijenja središnju frekvenciju i širinu pojasa i ponovno pokreće samo taj prijemnik. Za svaki prijemnik postavlja početnu frekvenciju i vrstu rada, pojačanje (VGA, prigušenje i PGA za RX888; RF pojačanje ili auto za RTL-SDR), početnu glasnoću, IQ postavke, oznake aktivnosti i ime na njegovu gumbu. Stare datoteke najprije idu u `admin-backups/`. **ADD NEW RECEIVER** postavlja pitanja iz `add-receiver.sh` i daje jednu naredbu za terminal.

### Settings

- **PORTS** navodi svaki port koji stanica koristi, sa zelenim ● za one u uporabi, i koje treba proslijediti na routeru.
- **▶ START** i **■ STOP** pokreću spremljene skripte za pokretanje i zaustavljanje (obje odspajaju sve slušatelje).
- **HTTPS** provjerava https postavke, ili vas vodi kroz uključivanje.
- **THERMAL GUARD** postavlja način rada toplinske zaštite (poglavlje 13).
- **Alerts** šalju e-poštu i/ili Telegram poruku kad prijemnik izađe iz etera, vrati se ili se ponovno pokrene, kad toplinska zaštita promijeni stupanj, ili kad `crash.log` dobije novi zapis. Za Telegram napravite bota s @BotFather, pritisnite Start u njemu, uzmite svoj chat ID od @userinfobot, zalijepite oboje i pritisnite **✉ SEND TEST**.
- **Backup & restore** preuzima zip s vlastitim postavkama stanice (datoteke `.toml`, `station.conf`, podaci o stanici, plan područja, oznake, slanje spotova, blokade i datoteke dodatnih prijemnika), i kasnije ga vraća, pri čemu se svaka zamijenjena datoteka najprije sprema u `admin-backups/`. Administratorska lozinka i tajne upozorenja nikad nisu unutra.

### Markers, poruka na vodopadu, grafovi i posjetitelji

- **Markers**: **YOUR MARKERS** je tablica frekvencije (kHz), imena, vrste rada i boje; vrsta rada dekodera kao `FT8` čini da oznaka pokreće taj dekoder. **SAVE** najprije provjerava svaki redak. **STATUS** prikazuje izdanja HFCC-a i EiBi-ja i koliko je oznaka na vodopadu; **UPDATE NOW** ih odmah preuzima (inače svakih 30 minuta, EiBi jednom dnevno). **BLACKLIST** sadrži imena HFCC postaja koje ne želite, a **PREVIEW** prije spremanja pokazuje što bi uklonila. Dodatni prijemnik ima vlastite oznake, odabrane s popisa pokraj polja za pretraživanje.
- **Waterfall Message**: odaberite prijemnik (ili **All receivers**), upišite do 200 znakova, odaberite boju i **DISPLAY**: natpis iznad vodopada, tekst koji prelazi preko njega, tekst upisan u sliku vodopada (ponovno svake minute), ili natpis s jednim od druga dva. **BROADCAST** ga prikazuje unutar 5 sekundi; **CLEAR** ga uklanja. Ostaje i nakon ponovnog pokretanja dok ga ne obrišete; prikazuje ga i /mobile, a čitači zaslona ga najavljuju.
- **Graphs**: frekvencija procesora, opterećenje, temperatura (s oznakama na 70 i 80 °C) i slušatelji na jednoj vremenskoj osi, od 15 minuta do 24 sata; prijeđite mišem da očitate sva četiri u jednom trenutku.
- **Visitors**: za danas, 7, 14 ili 31 dan: posjetitelji, sesije, sati slušanja, najviše istodobnih, po danu, najprometniji UTC sati, države, dekoderi i adrese s najviše istodobnih sesija, svaka s **BAN ▾**.

### System Health i UPDATES

Na Dashboardu **System Health** prikazuje svaki prijemnik u eteru ili izvan njega s vremenom rada, jesu li RADE V1 i V2 spremni, slobodan prostor na disku i veličinu dnevnika, nedavna upozorenja i posljednji zapis u `crash.log`. Jednom dnevno ploča pita GitHub postoji li noviji PhantomSDR-Plus ili noviji RADE V2 dekoder. **⬆ SOFTWARE UPDATE…** otvara prozor Software Update:

| Gumb | Što radi |
|---|---|
| **Update Now…** | pokazuje što bi se promijenilo, a zatim **Install Update** ažurira stanicu (`./update.sh --apply --yes`) s trakom napretka; slušatelji se odspajaju na nekoliko minuta |
| **Update…** (RADE V2 dekoder) | preuzima i gradi najnoviji FreeDV-ov RADE V2 dekoder; prijemnici nastavljaju raditi |
| **Go Back…** (povratak na prethodnu verziju) | navodi točke vraćanja s verzijom i datumom; stanica se vraća u stanje prije odabranog ažuriranja |
| **Go Back…** (prethodni RADE V2 dekoder) | vraća RADE V2 dekoder koji je zamijenilo posljednje RADE ažuriranje |

Dnevnik posla ostaje na stranici, koja se sama ponovno spaja dok se ploča ponovno pokreće.

### Upozorenja podrobno

Nadzor unutar administrativne ploče provjerava postaju svakih 30 sekundi. Svaki događaj ima svoj kvadratić:

| Događaj | Kada se šalje |
|---|---|
| **off the air** | prijamnik se nije javio oko minutu (dvije provjere zaredom) |
| **back on air** | ponovno se javlja |
| **restarted** | javlja se kao novi proces: ponovno pokrenut od watchdoga, skripte za pokretanje ili toplinske zaštite |
| **thermal guard** | toplinska zaštita mijenja stupanj (normal, warn, throttle, stopped) |
| **crash.log** | `crash.log` nekog prijamnika dobije novi unos; poruka nosi njegove zadnje retke |

Isto upozorenje šalje se najviše jednom u 5 minuta. Prva provjera nakon pokretanja ploče samo upoznaje trenutno stanje, pa ponovno pokretanje ploče ne šalje ništa. Za **e-mail** upišite SMTP poslužitelj svog pružatelja, port i sigurnost (SSL na portu 465, STARTTLS na 587), korisnika, lozinku i **TO**; **FROM** može biti puna adresa, `Ime <adresa>` ili samo ime, a tada **USER** mora biti puna adresa. **✉ SEND TEST** najprije spremi obrazac, a zatim za svaki kanal kaže je li poruka otišla ili što još nedostaje. Postavke se čuvaju u `admin_config.json`, privatnoj datoteci ploče, koja nikad nije dio sigurnosne kopije ni ažuriranja; spremljena lozinka ili token prikazuje se kao `********` i ostaje kakav jest dok ne upišete novi.

### Sigurnosna kopija i vraćanje podrobno

**DOWNLOAD BACKUP** daje zip nazvan `phantomsdr-settings-<call>-<date>.zip`. U njemu je svaki `*.toml` instalacije (konfiguracije prijamnika i `receivers.toml`), `station.conf`, `frontend/site_information.json`, `frontend/src/bands-config.js`, `markers.json`, `autorun.json` (prijava spotova), `websdr_relay.json`, `drm.json`, dva popisa zabrana, a za svaki dodatni prijamnik njegovi `config.toml`, `instance.env` i `markers.json`, uz `BACKUP-INFO.json` koji navodi datum, računalo i datoteke. Administratorska lozinka, tajne upozorenja, zapisnici i sam program nikad nisu u njemu.

**RESTORE** vraća samo datoteke s istog popisa; sve ostalo u zipu preskače se i navodi. Prije nego što se datoteka zamijeni, trenutna se kopira u `admin-backups/restore-<date-time>/`, pa se pogrešno vraćanje može poništiti ručno. Odgovor kaže što dalje: ponovno pokrenuti prijamnike nakon `.toml`, `instance.env` ili `station.conf`; ponovno izgraditi stranicu s `./recompile.sh --frontend` nakon podataka o postaji ili postavki opsega; ponovno pokrenuti `phantomsdr-websdr-relay` nakon postavki releja.

Potpuno poglavlje: [Administratorska ploča](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/ADMIN_PANEL_SETUP.md)

## 6. Slanje spotova

Stanica može sama dekodirati FT8, FT4, JS8 i WSPR, cijeli dan i noć, sluša li tko ili ne, i javljati što čuje pod vašim pozivnim znakom: FT8, FT4 i JS8 na **PSK Reporter**, WSPR na **WSPRnet**. To je autorun servis, kojim se upravlja sa stranice **Spot Reporting** ploče.

1. **Identity**: vaš pozivni znak i lokator (4 ili 6 znakova), popunjeni iz podataka o stanici.
2. **Područja i vrste rada**: označite kombinacije područja i vrste rada za dekodiranje. WSPR pokriva i 2200 m, 630 m i dodatni kanal na 80 m.
3. **Destinations**: uključite PSK Reporter i/ili WSPRnet. **Slanje je zadano isključeno**: servis može najprije dekodirati i bilježiti, tako da provjerite prije nego što se išta objavi.
4. **Max slots**: koliko utora područje/vrsta rada smije raditi istodobno; svaki utor koristi procesor i jedno mjesto slušatelja na prijemniku.
5. **Start** / **Stop**, i **Start automatically after a reboot or crash**.

Kartica **SCHEDULE** daje svakom označenom području i vrsti rada 24 kućice, jednu za svaki UTC sat, tako da na primjer 10, 12 i 15 m dekodiraju danju, a 160 i 80 m noću, dijeleći isti procesor. **Day** i **Night** popunjavaju sate prema lokalnom sunčevom vremenu na vašem lokatoru. Spremljena promjena stiže do servisa koji radi unutar 5 sekundi, bez ponovnog pokretanja; samo novi pozivni znak ili lokator traže Stop i Start.

„0 sent" u prvim minutama je normalno: PSK Reporter šalje svakih 5 minuta, a WSPRnet svake 2 minute. Dok je slanje uključeno, na vodopadu se prikazuje oznaka **REPORTING**. Uključite samo područja koja vaš prijemnik stvarno čuje, i provjerite je li lokator točan.

### Raspored podrobno

Pod **BANDS & MODES** kartica **SCHEDULE** ima redak za svaki označeni opseg i način rada, s 24 kvadratića za sate 00 do 23 UTC. Označen kvadratić znači da to mjesto u tom satu dekodira i prijavljuje; ostalim satima spava sa zatvorenom vezom prema prijamniku, pa ne troši CPU i ne zauzima mjesta slušatelja na prijamniku. Mjesto sa svim označenim satima radi cijeli dan, i tako počinje svaka postojeća konfiguracija.

- Kliknite kvadratić da ga označite ili poništite, ili povucite preko više njih. **24h** označava sve sate, **Clear** nijedan.
- **Day** i **Night** znače 06–18 i 18–06 po lokalnom *sunčanom* vremenu na vašem lokatoru (za KM17 Day je otprilike 04–15 UTC). Sunčano vrijeme vrijedi za svaku postaju i ne pomiče se s ljetnim računanjem vremena.
- Gumb opsega u retku (na primjer **→ 20m**) daje iste sate ostalim označenim načinima rada tog opsega.
- **show local time** označava stupce u vremenu vašeg preglednika; sam raspored uvijek se čuva u UTC-u.
- Redak **AT ONCE** broji mjesta koja rade u svakom satu. Crveni broj premašuje **MAX SLOTS**, a **SAVE CONFIG** odbija dok ga ne ispravite. MAX SLOTS ograničava mjesta koja rade istodobno, a ne tijekom dana, pa raspored omogućuje da više opsega dijeli isto računalo.
- Točka ispred svakog retka zelena je dok to mjesto dekodira, jantarna dok se otvara za sljedeći sat ili zatvara, a siva dok spava ili je daemon zaustavljen.

Mjesto se otvara malo prije svog prvog sata, oko 25 sekundi za FT8 i JS8 i nešto više od 2 minute za WSPR, kako bi se dekodirao prvi ciklus sata; zatvara se nekoliko sekundi nakon svog zadnjeg sata. Veza koja pukne, na primjer zato što je prijamnik ponovno pokrenut, ponovno se otvara nakon 30 sekundi.

### Samostalno pokretanje, brojači i ograničenja

Kad je **Start automatically after a reboot or crash** označeno i spremljeno, administrativna ploča pokreće daemon otprilike minutu nakon što se sama pokrene, a zatim svake minute provjerava da još radi. **STOP uvijek pobjeđuje**: nakon STOP daemon ostaje ugašen, i nakon ponovnih pokretanja, dok ne pritisnete START, a kartica stanja pokazuje `ON, held by STOP`. Daemon koji padne pet puta unutar 15 minuta ostavlja se na miru 30 minuta.

Pločice pod **SPOTS UPLOADED PER DECODER** broje spotove poslane od zadnjeg pokretanja daemona. Broj uz svaki kvadratić ukupni je zbroj tog opsega i načina rada; jantarno s točkom ispred (`·123`) znači dekodirano, ali još neposlano, što je normalno između slanja. **FREE ALL SLOTS** poništava sve, gasi oba odredišta, zaustavlja daemon i briše ukupne brojače; ne može se poništiti.

Daemon je lagan, ali stvarno ograničenje je prijamnik: RX888 na 30 MHz treba OpenCL. WSPR stoji najviše, oko 30 sekundi jedne jezgre po opsegu i mjestu, pa se na računalu s četiri jezgre držite oko šest mjesta FT8/FT4 i tri mjesta WSPR istodobno i pratite stranicu Graphs.

Potpuno poglavlje: [Administratorska ploča](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/ADMIN_PANEL_SETUP.md)

## 7. Više prijemnika, dva računala, https

### Drugi prijemnik na istom računalu

```bash
./add-receiver.sh
```

Pita koji prijemnik i što treba pokrivati, instalira njegov upravljački program, bira slobodan unutarnji port (9002 i dalje), piše njegovu vlastitu mapu `instances/<ime>/` s postavkama, dodaje ga u `receivers.toml` i pokreće ga. Stranica **Receivers** ploče nudi isto kao **ADD NEW RECEIVER**. Svaki prijemnik je potpuni zaseban poslužitelj, s vlastitim vodopadom, razgovorom, oznakama i slušateljima; `proxy.py` čita `receivers.toml` i šalje svakog posjetitelja na prijemnik koji je odabrao.

Slušatelji tada vide redak *Receivers:* u zaglavlju stranice s jednim gumbom po prijemniku. Prebacivanje se događa na istoj stranici bez ponovnog učitavanja, frekvencija koju pokriva samo drugi prijemnik sama otvara taj prijemnik, a **Show All** stavlja vodopade ostalih prijemnika ispod vlastitog.

Popis prijemnika je `receivers.toml`:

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

| Ključ | Značenje |
|---|---|
| `id` | kratko ime koje se koristi u adresi, `?rx=vhf` |
| `name` | tekst na gumbu prijemnika |
| `port` | vlastiti port prijemnika |
| `host` | gdje radi, ako nije na ovom računalu (vidi niže) |
| `default` | prijemnik za posjetitelja koji ne navede nijedan; najviše jedan |
| `launcher` | njegova skripta za pokretanje, za `start-all.sh` |
| `instance` | njegova mapa pod `instances/`; izostavlja se za glavni prijemnik |

Dodatni prijemnik pokreće se zasebno s `INSTANCE=vhf ./start-rtl.sh` i zaustavlja s `./stop-websdr.sh vhf`. Proxy ponovno čita `receivers.toml` kad se promijeni, a otvorene stranice ponovno čitaju popis svakih 15 sekundi.

**Kako proxy bira prijamnik.** Svaki je prijamnik potpun poslužitelj za sebe, s vlastitim SDR-om, konfiguracijom i unutarnjim portom; `proxy.py` čita `receivers.toml` i šalje svaki zahtjev jednom od njih. Odlučuje najprije prema `?rx=<id>` u adresi (stranica ga dodaje svemu što otvara, pa kartica ostaje na svom prijamniku), zatim prema kolačiću `rx`, zatim prema imenu hosta ako ga prijamnik navodi pod `hostnames`, a inače uzima zadani prijamnik.

**Pokretanje.** `./start-all.sh` pokreće svaki prijamnik koji ima `launcher`; postavite **Default start script** administrativne ploče na `start-all.sh`, kako bi njezin Restart i toplinska zaštita vratili svaki prijamnik, a ne samo glavni. Dok je prijamnik zaustavljen, njegov gumb nestaje sa stranice i vraća se kad prijamnik ponovno radi; kad ostane samo jedan prijamnik, redak *Receivers:* nestaje. RADE pomoćnik pripada samo glavnom prijamniku.

**Što slušatelji vide na svakom prijamniku.** Stranica na drugom prijamniku učitava njegov vlastiti `site_information.json`, pa su njegovi gumbi opsega, početna frekvencija, popis korisnika i podaci o postaji njegovi, a prozori *Connected Users* i *User Statistics* pokazuju prijamnik stranice na kojoj se nalaze. Iznad 30 MHz S-metri pokazuju VHF S-jedinice (S9 na −93 dBm, standard IARU Regije 1); vrijednost u dBm nikad se ne mijenja. Za RTL-SDR, `add-receiver.sh` upisuje početnu kalibraciju pri stalnom pojačanju, pa je provjerite poznatim signalom i ponovno kalibrirajte ako promijenite pojačanje.

**Koliko ih stane.** Softver ne postavlja ograničenje; hardver postavlja. RTL-SDR koristi oko 5–10 % jedne jezgre i oko 38 Mbit/s USB-a. Svi USB 2 uređaji dijele jednu sabirnicu od 480 Mbit/s, pa su tri ili četiri RTL-SDR-a po sabirnici siguran broj; dodajite ih jedan po jedan, a iznad dva koristite napajani hub. Drugi širokopojasni prijamnik natječe se s prvim za USB 3, CPU i GPU. Slušatelji stoje više od prijamnika: svaki uzima CPU i slanje na prijamniku koji koristi.

**Zamke.** Dva RTL-SDR Blog V4 sticka javljaju isti serijski broj: dajte svakom vlastiti s `rtl_eeprom -s <serial>`, s jednim uključenim stickom odjednom, i navedite ga u `instance.env`, inače nakon ponovnog pokretanja mogu zamijeniti prijamnike. KiwiSDR klijent uvijek stiže na zadani prijamnik, pa ostavite `[kiwi_emulation]` isključen na ostalima. Dajte svakom prijamniku vlastito ime u `[websdr]`, a iza proxyja postavite `[websdr] public_port` na port koji slušatelji koriste, inače imenik prikazuje unutarnji.

Potpuno poglavlje: [Više prijemnika](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/MULTI_RECEIVER.md)

### Dva računala iza jedne adrese

Prijemnik na drugom računalu iste mreže može dijeliti javnu adresu, preko http-a ili https-a. Ukratko:

1. Na drugom računalu, u `config-….toml` njegova prijemnika, pod `[server]`, postavite `port=9001`, `host="0.0.0.0"` i `trusted_proxy="<lokalna adresa javnog računala>"`, i ponovno pokrenite taj prijemnik.
2. Na javnom računalu dodajte u `receivers.toml` blok s `host = "<adresa drugog računala>"` i njegovim portom, zatim `sudo systemctl restart phantomsdr-proxy`.

```toml
[[receiver]]
id = "second"
name = "VHF"
host = "192.168.1.20"
port = 9001
```

Izostavite `launcher` iz tog bloka, jer ovo računalo ne pokreće taj prijemnik.

3. Na routeru proslijedite samo port javnog računala.

S `trusted_proxy` drugi prijemnik vidi stvarnu adresu i lokaciju svakog posjetitelja, pa rade njegova ograničenja po adresi i Time Limiter, a ploča javnog računala prikazuje, odspaja, blokira i vremenski ograničava slušatelje oba računala. Instalirajte istu inačicu PhantomSDR-Plus na oba; drugo računalo koje odbija ploču navodi se na stranici Users zajedno s onim što treba napraviti.

**Dobro je znati.** Svako računalo zadržava vlastitu administrativnu ploču; pokrećite, zaustavljajte i ažurirajte drugi prijamnik s njegove. Stranica **Users** javnog računala navodi slušatelje obaju računala, a njezin stupac **RX** kaže koji prijamnik svaki koristi. RADE, DRM i statistika dolaze s javnog računala za oba prijamnika, a Kiwi programi uvijek stižu na glavni prijamnik. Isključite vlastite unose drugog prijamnika u imenicima u njegovoj konfiguraciji (`register_online=false` pod `[websdr]`, `enabled=false` pod `[websdr.org]`).

| Simptom | Što provjeriti |
|---|---|
| Nedostaje gumb drugog prijamnika | proxy navodi samo prijamnike do kojih dopire: drugi prijamnik je zaustavljen, vezan je na `127.0.0.1` ili vatrozid blokira njegov port |
| Svaki slušatelj drugog prijamnika prikazuje se kao Local, ili se četvrti odbija | ondje nedostaje `trusted_proxy`, ili nije lokalna adresa javnog računala |
| Postavke su izgubljene nakon što je `configure-station.sh` pokrenut na drugom računalu | ponovno upisuje `siteIP`: vratite javnu adresu |

Potpuno poglavlje: [Dva računala, jedna adresa](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/TWO_COMPUTERS.md)

### https://

S https:// preglednik prikazuje lokot, a stranica dobiva bolji put zvuka (AudioWorklet preglednika treba sigurnu stranicu). Trebaju vam DNS ime i portovi 443 i 80 proslijeđeni na stanicu, uz 9000. Odaberite https u pitanjima o stanici, ili na stanici koja već radi:

```bash
bash setup-https.sh
bash setup-https.sh --status
```

Instalira Caddy, koji dobiva besplatni Let's Encrypt certifikat i sam ga obnavlja, i predaje posjetitelje `proxy.py`-u na portu 9014. Http adresa i dalje radi za websdr.org, Kiwi klijente i partnere koji imaju samo http. Stanica koja već ima vlastiti reverse proxy (nginx, Nginx Proxy Manager, Apache, Traefik) umjesto toga dobiva vodič s `bash configure-station.sh --proxy-guide`: proslijedite cijelu stranicu na `http://<ovo računalo>:9014/`.

**Što se mijenja za slušatelje s https-om.** Obje adrese i dalje rade: imenici i karta websdr.org i dalje navode http adresu, a povratni poziv websdr.org-a i Kiwi klijenti koriste http. Preko https-a preglednik daje stranici AudioWorklet, stabilniji put zvuka. Partneri za receive diversity koji nude samo obični http (većina postaja PhantomSDR+ i svaki KiwiSDR) ne mogu se otvoriti izravno sa sigurne stranice, pa ih stranica doseže preko vlastitog releja postaje; držite relej uključenim i provjerite ga s `https://<vaše ime>/relay/status`. Preko releja partner vidi adresu vaše postaje, pa partner s ograničenjem po adresi broji sve vaše prosljeđene slušatelje zajedno. Za upravljanje uređajem Chrome i Edge jednom traže dopuštenje za pristup uređajima na slušateljevu vlastitom računalu; odbijanje isključuje samo TCI-CAT.

**Samo u kući.** Bez DNS imena, `bash setup-https.sh --lan` pušta Caddy da izda vlastiti certifikat za lokalnu adresu računala. Preglednici upozoravaju prvi put: prihvatite ga ili pokrenite `sudo caddy trust` na računalu prijamnika i uvezite Caddyjev korijenski certifikat na ostalima.

Potpuno poglavlje: [Siguran pristup (HTTPS)](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/HTTPS.md)

## 8. Ažuriranje stanice

### S administratorske ploče

Kartica **UPDATES** na Dashboardu javlja kad GitHub ima noviju inačicu, ažurira u vlastitom prozoru s trakom napretka (**⬆ SOFTWARE UPDATE…**), prikazuje dnevnik i može se vratiti na prethodnu inačicu (poglavlje 5).

### Iz naredbenog retka

```bash
cd ~/PhantomSDR-Plus
bash update.sh
```

Preuzima objavljenu inačicu, uspoređuje je s vašom i ispisuje izvještaj, zatim pita **Update these files now?**: ENTER znači ne, i ništa se ne zapisuje. Odgovorite `y` i on:

1. zaustavlja prijemnike, ploču, proxy i relej ove instalacije,
2. sprema svaku datoteku koju će zamijeniti u arhivu s datumom u `update-backups/`,
3. zapisuje nove datoteke,
4. ponovno pokreće administratorsku ploču, proxy i relay, kako bi prozor za ažuriranje na ploči mogao pratiti ostatak,
5. ponovno gradi samo ono što se promijenilo: poslužitelj, web stranicu ili oboje,
6. ponovno pokreće točno ono što je zaustavio, svaki prijemnik kao sebe.

Tri vrste datoteka obrađuju se različito:

| Datoteke | Što se događa |
|---|---|
| `station.conf`, `config-….toml` prijemnika, `markers.json`, `admin_config.json`, `autorun.json`, `frontend/site_information.json`, `frequencylist/`, povijest razgovora, dnevnici | **nikad se ne diraju** |
| skripte za pokretanje, `stop-websdr.sh`, instalacijski programi, `recompile.sh`, `proxy.py`, `admin_server.py`, `frontend/src/bands-config.js` i druge datoteke koje sysop može uređivati | ažuriraju se ako ih nikad niste uređivali; **pita** ako jeste |
| sve ostalo | ažurira se |

Za datoteku koju ste uređivali birate **[K]eep mine** (zadrži svoju), **[u]pstream** (novu; vaša ide u sigurnosnu kopiju) ili **[b]oth** (nova se piše pokraj vaše kao `.new`). Datoteka koja odgovara bilo kojoj ranijoj objavljenoj inačici jednostavno je starija i ažurira se bez pitanja. Ništa se nikad ne briše.

### Poništavanje ažuriranja, i druge mogućnosti

```bash
./update.sh --restore LAST        # natrag na inačicu prije posljednjeg ažuriranja
./update.sh --check               # samo izvještaj, za cron (izlaz 10 = čeka ažuriranje)
./update.sh --apply --yes         # nikad ne pita; svaka uređena datoteka se zadržava
./update.sh --from FILE|DIR       # iz preuzetog .zip/.tar.gz ili mape, bez mreže
./update.sh --ref v6.6.0          # oznaka, grana ili commit umjesto trenutne inačice
```

Stara instalacija bez `update.sh` preuzima ga jednom:

```bash
curl -fLO https://raw.githubusercontent.com/sv1btl/PhantomSDR-Plus/main/update.sh
```

Ako se ponovna izgradnja vrlo stare instalacije zaustavi s pogreškom prevoditelja ili meson-a, trebaju joj novije sustavne biblioteke: ponovno pokrenite `./install.sh`; vaše postavke ostaju. RADE dekoderi ažuriraju se s `./install_rade.sh` (ili `./update_rade.sh` samo za V2).

Potpuno poglavlje: [Upute za instalaciju](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/INSTALLATION.md)

## 9. Slušanje — stranica prijemnika

### Prvi koraci

Otvorite adresu stanice u pregledniku, pritisnite gumb za početak i **kliknite na signal** na vodopadu: prijemnik se ugađa ondje i zvuk počinje. Upišite frekvenciju, ili koristite gumbe područja. Vodopad prikazuje frekvenciju vodoravno, a vrijeme prema dolje; tamnoplava je šum, zelena i žuta slabi do srednji signali, narančasta, crvena i bijela jaki.

### Stranica

Ispod zaglavlja (ime i poveznice stanice, pretraživanje frekvencija, **Open Additional Info**) su spektar i vodopad, s planom područja na dnu. Ispod njih tri ploče: **Audio & Buffer** (glasnoća, squelch, AGC, filtri šuma, vrste rada, područja) lijevo; prikaz frekvencije, S-metar, fino ugađanje, IF filtri, koraci ugađanja i **Decoders** u sredini; **Waterfall Controls** (Min/Max, zoom, paleta boja, Auto Adj., 3D, zabilješke) desno. U prozoru širine 640 do 1379 piksela cijela se stranica za računalo smanjuje da stane; uži prozori slažu ploče jednu ispod druge.

### Ugađanje

| Kako | Što radi |
|---|---|
| **Klik** na vodopad | ugađa ondje; **povlačenje** pomiče prikaz |
| **Kotačić miša** iznad vodopada | zumira; s **Ctrl** ili **Shift** ugađa |
| **Upis frekvencije** | kliknite na crno polje frekvencije: otvara se brojčana tipkovnica; upišite i pritisnite **kHz** ili **MHz** (na tipkovnici Enter znači kHz, `M` MHz) |
| **Znamenke** prikaza frekvencije | stavite miš na znamenku; kotačić ili lijevi klik je povećava, desni klik smanjuje, prema njezinoj vlastitoj mjesnoj vrijednosti |
| **Strelice** | Gore/Dolje ±10 Hz, Lijevo/Desno ±100 Hz; sa **Shift** ±1 kHz / ±10 kHz, s **Ctrl** ±100 kHz / ±500 kHz |
| **Gumbi područja** | prikazuju cijelo područje s vlastitom svjetlinom i kontrastom, i vraćaju se na posljednju frekvenciju koju ste ondje koristili; drugi klik ide na zadanu frekvenciju područja |

Upisana frekvencija donosi svoje područje kao što bi to učinio njegov gumb, a vrsta rada slijedi plan područja. Frekvencija koju pokriva samo drugi prijemnik stanice otvara taj prijemnik, već ugođen. **Escape** zatvara svaki otvoreni skočni prozor.

### Skener

U retku **Fine Tuning**, **◀ ▶** pretražuju prema dolje ili gore i zaustavljaju se na prvom kanalu koji se podigne odabrani broj dB iznad šuma područja; **■** zaustavlja; **⊘** isključuje kanal (birdie ili stalni nosilac). Njegove postavke: **Range** (područje, ili točno ono što prikazuje vodopad), **Scan** (svaki kanal, ili preskakanje praznih čitanjem spektra), **Stop at** (dB iznad šuma; gledajte vrijednost uživo na gumbu da je odaberete), **Resume after** i **Max stay**. Korak slijedi vrstu rada: 1 kHz u SSB-u, 0,1 kHz u CW-u, 5 kHz u AM-u, 9 ili 10 kHz na srednjim valovima.

Tekst ispred strelica pokazuje što skener radi: `Scanner` u mirovanju, frekvenciju do koje je stigao dok skenira, `◉ 3s` dok odbrojava do nastavka, `◉ 30·22s` dok je kanal još zauzet i `◉ hold` kad će ostati na mjestu. Gumb praga (na primjer `30 dB · 4 ▾`) pokraj praga pokazuje trenutno izmjerenu razinu i otvara postavke:

| Postavka | Što radi |
|---|---|
| **Range** | *Scan Band* prolazi opsegom u kojem skeniranje počinje; *Scan Visible* prolazi točno onim što pokazuje vodopad i prati ga ako zumirate ili povlačite |
| **Scan** | *Every channel* redom ugađa i sluša svaki kanal; *Skip empty* čita spektar i skače izravno na signale |
| **Stop at** | koliko iznad razine šuma opsega kanal mora biti da se skeniranje zaustavi, u dB; razina se stalno prati, pa jedna postavka vrijedi danju i noću |
| **Resume after** | koliko dugo kanal mora ostati tih prije nego što skeniranje nastavi; stanke u govoru ga ne poništavaju; *Hold* ostaje dok ne pritisnete gumb |
| **Max stay** | nastavlja nakon tog vremena čak i ako je signal još ondje, kako stalni nosilac ne bi zauvijek zadržao skeniranje |

Prazan kanal ne pokazuje 0 dB: malo pratite vrijednost uživo i postavite prag iznad nje. Korak prati način rada, 1 kHz u SSB-u, 0,1 kHz u CW-u, 5 kHz u AM-u, 9 ili 10 kHz na srednjim valovima i 9 kHz na dugim, a zaustavljanja padaju na mrežu kanala. Na rubu svog raspona skeniranje se okreće i nastavlja. Postavke i isključeni kanali pamte se u vašem pregledniku.

### Vrste rada

| Vrsta rada | Za |
|---|---|
| **AM** | AM emitiranje, zrakoplovstvo; drugi pritisak na AM daje **SAM**, sinkroni AM zaključan na nosilac |
| **QUAM** | C-QUAM AM stereo; oznaka postaje zelena kad se pronađe stereo pilot |
| **USB**, **LSB** | radioamaterski glas (USB iznad 10 MHz, LSB ispod) i digitalne vrste rada (USB) |
| **CW**, **CW-L** | Morseov kod, na gornjoj ili donjoj strani |
| **FM** | uski FM: VHF repetitori i glas, kanali od 12,5 kHz iznad 30 MHz |
| **WBFM** | širokopojasno FM emitiranje |
| **IQ** | sirovi signal (12 kHz, ili 24/48 kHz gdje stanica to dopušta), za snimanje ili drugi softver, s neobaveznim demodulatorima |
| **AUTO**, **PACE**, **NORA**, **MOND**, **RADE2**, **RADE1** | digitalni glas: PACE V1, NORA V2, Mondrian i FreeDV RADE (poglavlje 11) |

Širinu pojasa mijenjate povlačenjem rubova propusnog pojasa na vodopadu, ili u prozoru **IF Filters**. Izbor digitalne vrste rada postavlja odjednom i bočni pojas i propusni pojas.

### Postavke zvuka

- **AGC**: **Auto** (zadano), **Fast** (bez zadržavanja, oporavlja se za oko 0,3 s), **Medium** (zadržava 0,25 s, oporavlja se za oko 1,2 s) ili **Slow** (zadržava 1 s, oporavlja se za oko 3 s). Svi daju istu glasnoću; razlikuju se po tome koliko se brzo pojačanje vraća kad signal oslabi. U AM-u AGC prati nosilac, u FM-u je pojačanje stalno. Dok je dekoder otvoren, AGC ostaje na Slow.
- **NR**: smanjenje šuma za stalno šuštanje, oko 10–12 dB manje šuma između riječi; CW tonovi su zaštićeni.
- **NB**: potiskivač impulsa za klikove, pucketanje, smetnje paljenja i električnih vodova; filtri brujanja 50/60 Hz idu uz njega.
- **NS**: sporo, ravnomjerno potiskivanje šuštanja područja u USB, LSB i AM.
- **AN**: automatski notch: uklanja zviždanja i nosioce, više njih odjednom, čak i kad klize.
- **SQL**: squelch. U FM-u se uključuje sam, 2 dB iznad šuma kanala.
- **CTCSS**: squelch po tonu za FM, s *Any tone* i 49 standardnih tonova; njegov redak *Heard:* prikazuje ton na kanalu.
- **AI**: RNNoise uklanjanje šuma iz glasa u vašem vlastitom pregledniku za glas u USB, LSB, AM i SAM, s klizačem jačine: oko 10 dB manje šuštanja na 50 %, do oko 20 dB na 100 %.

Filtri se slobodno kombiniraju i nikad ne dolaze do dekodera. NR i NS dodaju po oko 40 ms kašnjenja, AI oko 50 ms.

- **Buffer**: ako se zvuk prekida, podignite međuspremnik za jedan korak (1 do 6); na dobroj žičnoj vezi držite ga nisko za manje kašnjenja.
- **Glasnoća**: klizač se pamti; **Mute** utišava stranicu.

### S-metar

Analogni ili digitalni instrument prikazuje S-jedinice i dBm, sa SNR-om i razinom šuma (NF). Klik na analogni instrument mijenja njegov izgled (tamni metal, svijetlosivi ili vintage jantar). Prozor **Peak** prikazuje najjaču razinu posljednjeg trenutka; na analognom instrumentu druga svijetloplava kazaljka drži svaki vrh jednu sekundu, a na digitalnom ostaje upaljen odsječak vrha, bijel do S9 i crven iznad. Držanje vrha je zadano uključeno; klik na **Peak** ga isključuje. Iznad 30 MHz instrument slijedi VHF ljestvicu IARU Regije 1 (S9 = −93 dBm umjesto −73 dBm).

### Vodopad

- **Zoom**: klizač od ×1 (cijeli prijemnik) do ×20 (nekoliko kHz); **In**, **Out**, **Max**, **Min**. **To Band** prikazuje cijelo područje u kojem ste, s 5 kHz ruba.
- **Min** i **Max**: svjetlina i kontrast; **Auto Adj.** ih postavlja umjesto vas prema šumu u cijelom prikazu, tako da se slabi signali ističu.
- **3D**: spektar kao reljef posljednjih sekundi; klik za ugađanje, povlačenje i zoom kao i inače; **⚙** postavlja kut i dubinu.
- **Oznake aktivnosti**: prekidač u kutu spektra označava SSB (zeleno), CW (žuto) i digitalne (magenta) signale u radioamaterskim područjima; klik na jedan ugađa ga.
- **Oznake**: oznake stanice (žute, ili u bojama sysopa) i raspored emitiranja HFCC; klik ugađa i, kod digitalne vrste rada, pokreće njezin dekoder.
- **Linija pokazivača**: isprekidana žuta linija prati miš na spektru i vodopadu, s frekvencijom u MHz.

### Analizator zvuka i izvještaji

**Show** otvara analizator zvuka koji slušate, s dB mrežom, držanjem vrha, frekvencijom označenom cijan bojom i oznakama za preporučene širine pojasa (SSB 300–2700 Hz, ESSB 50–4000 Hz, CW, AM). Ispod njega, u USB i LSB, **izvještaj o SSB zvuku** ocjenjuje stanicu koja govori kroz 20 sekundi: tonsku ravnotežu prema referenci koju odaberete, kompresiju, mrežno brujanje, ostatak nosioca, suprotni bočni pojas i zauzetu širinu, svako sa zelenom, jantarnom ili crvenom točkom. U AM, C-QUAM i FM izvještaj ocjenjuje dubinu modulacije, ravnotežu bočnih pojasa, devijaciju, pomak i zauzetu širinu na RF spektru.

### Još na stranici

- **Vaše ime ili pozivni znak**: do 10 znakova, pokraj **Open Additional Info**; prikazuje se ostalim slušateljima, u vašim recima razgovora i na vašoj oznaci na vodopadu. Ostavite prazno da ostanete anonimni. IP adresa slušatelja nikad se ne prikazuje drugima.
- **Users**: tko sluša, odakle, na kojoj frekvenciji, vrsti rada i dekoderu; **Tune** vas stavlja na ono što ta osoba čuje. Prati se i digitalni glas (PACE, NORA, Mondrian, RADE).
- **Chat**: s ostalim slušateljima; **↪ Reply** odgovara na poruku, a frekvencija u poruci je poveznica koja ugađa ondje.
- **Bookmarks**: spremite frekvencije s imenom i oznakom koja se vidi na vodopadu; izvezite ih i uvezite kao datoteku da ih podijelite.
- **EiBi**: pretražuje svjetski raspored emitiranja EiBi po postaji, jeziku, ciljnom području, području, frekvenciji i vremenu; klik na redak ugađa ga, a digitalne vrste rada pokreću svoj dekoder.
- **Propagation**: uvjeti na područjima od 160 m do 6 m za lokaciju ovog prijemnika, iz podataka ionosondi uživo i sunčevih podataka, na globusu.
- **Snimanje**: **Audio**, ili **Video** sa spektrom i vodopadom; **Plotter** crta jačinu signala kao neprekidan graf i sprema ga kao sliku.
- **Svijetla tema**: gumb sunce/mjesec prebacuje između svijetle i tamne stranice.
- **Odspajanje**: gumb ⏻ nakon gumba sunce/mjesec (u zaglavlju na `/mobile`) odmah napušta prijemnik i oslobađa vaše mjesto, ili postavlja tajmer za spavanje od 15, 30, 60 ili 90 minuta; **Connect again** vas vraća.
- **Receivers**: na stanici s više prijemnika, po jedan gumb za svaki, i **Show All** za njihove trake uživo.

### Na mobitelu

- **`/mobile`**: pojednostavljena stranica bez vodopada, s otprilike pola podataka: upis frekvencije, koraci, vrste rada, S-metar, područja, zabilješke, korisnici i razgovor.
- **Proširen prikaz**: cijela stranica u rasporedu za mobitel, s vodopadom; ugođena frekvencija ostaje u sredini, a povlačenje prstom po vodopadu okreće frekvenciju kao gumb.

Frekvencija i vrsta rada prate vas između dva prikaza i u adresnoj traci, pa ponovno učitavanje ili podijeljena poveznica vraća na isti signal.

Između njih prelazite gumbima na dnu `/mobile` (**Mobile extended view**, **Full desktop view**) i gumbom **Simplified mobile** u proširenom rasporedu. U proširenom prikazu dodir, upisane znamenke, gumb opsega ili poveznica pomiču prikaz tako da nova frekvencija bude u sredini, pri zumu koji ste odabrali. Adresna traka prati vaše ugađanje, pa ponovno učitavanje stranice, oznaka ili slanje poveznice nekome vraćaju na točno tu frekvenciju; frekvencija izvan raspona prijamnika povlači se na najbliži rub, pa vas stara poveznica nikad ne ostavlja izvan opsega.

Način rada prati plan opsega na obje stranice: ugodite u segment označen AM, LSB, USB ili CW i prijamnik prelazi u taj način. Način koji odaberete ručno ostaje dok se krećete unutar istog segmenta, a izvan definiranih opsega vaš način ostaje nepromijenjen. Dekoder digitalnog govora koji radi zadržava prijamnik, pa ga ugađanje ne prekida. Kad prikaz u koji prelazite nema odgovarajući način za vaš, bira ga plan opsega; SAM na pojednostavljenoj stranici postaje AM sa sinkronim detektorom u proširenom prikazu, i obrnuto.

`/mobile` ima kartice **Audio**, **Bands**, **Marks** (oznake), **Users**, **Chat** i **Div** (receive diversity), gumb **⏻ Disconnect** s mjeračem vremena za spavanje, a na postaji s više prijamnika drugi red gumba prijamnika u gornjoj traci. Na sporoj mobilnoj vezi dodajte `?diag=1` adresi da vidite kašnjenje i stanje međuspremnika.

### Tipkovnica i čitači zaslona

Stranica radi s NVDA, JAWS, Narrator, VoiceOver, TalkBack, Orca i ChromeVox; svaka kontrola ima izgovoreno ime, a skočni prozori preuzimaju i vraćaju fokus. Prečaci koji rade svugdje: **Alt + Shift + F** izgovara frekvenciju, vrstu rada i širinu pojasa; **Alt + Shift + S** jačinu signala, SNR i vrh; **Alt + Shift + R** naglas čita tekst dekodera; **Alt + Shift + C** čita nove poruke razgovora; **Alt + Ctrl** otvara brojčanu tipkovnicu; **Alt + Shift + D** otvara odspajanje i tajmer za spavanje; **Alt + Shift + H** izgovara prečace. Tipke **l**, **u**, **a**, **q** i **f** mijenjaju vrstu rada.

**Sve tipke za ugađanje.** Strelice ugađaju s bilo kojeg mjesta na stranici:

| Tipke | Gore / Dolje | Lijevo / Desno |
|---|---|---|
| sama strelica | ±10 Hz | ±100 Hz |
| **Shift** + strelica | ±1 kHz | ±10 kHz |
| **Ctrl** (ili **Cmd**) + strelica | ±100 kHz | ±500 kHz |
| **Shift + Ctrl** + strelica | ±1 MHz | ±10 MHz |

**Desni Ctrl** odbacuje decimalni dio i ugađa na cijeli kHz jednak ili ispod frekvencije. U polju chata, i kad god klizač, popis ili tekstno polje ima fokus, strelice djeluju na tu kontrolu. Na prikazu frekvencije postavite miš na znamenku i zavrtite kotačić, ili lijevim klikom povećajte, a desnim smanjite, za mjesnu vrijednost te znamenke. Kotačić miša nad vodopadom zumira; s **Ctrl** ili **Shift** ugađa, a sa **Shift + Ctrl** skače na najbliži cijeli kHz. **Escape** zatvara otvoreni skočni prozor, najprije gornji.

**Brojčana tipkovnica.** Klik u crni okvir frekvencije, izvan znamenki i analognog instrumenta, otvara je. Upišite frekvenciju na njezinim tipkama ili na tipkovnici (`.` ili `,` za decimalni zarez) i pritisnite **kHz** ili **MHz**; na tipkovnici Enter znači kHz, a `M` MHz. Tako `7100` + kHz ugađa na 7,100 MHz, a `14.2` + MHz na 14,200 MHz. **C** briše, **⌫** uklanja zadnju znamenku, a Escape zatvara tipkovnicu bez ugađanja.

**Što čitač zaslona kaže sam.** Dvije sklopke čitanja (dekoderi i chat) ostaju isključene dok ih ne uključite, a preglednik ih pamti. Nakon ugađanja strelicama ili promjene načina rada nova frekvencija i način rada izgovaraju se čim tipke stanu. Jednom i sami izgovaraju se: pozivni znak koji pročita RADE dekoder, savjet RADE V2 da se pojavio gumb **Tune up / Tune down 62 Hz** te upozorenje o neaktivnosti (pritisnite bilo koju tipku da ostanete spojeni). U QUAM-u gumb načina rada kaže kad je pronađen stereo pilot, u SAM-u kad je zaključan. S NVDA ili JAWS jednoslovne tipke načina rada trebaju način fokusa (NVDA + razmaknica). Na Macu je Alt tipka **Option**. Na telefonu koristite `/mobile`: njegove kontrole izgovaraju svoja imena i koja je odabrana, a nove poruke chata čitaju se dok je kartica Chat otvorena.

### Kontrole šuma podrobno

**NR**, **NB**, **NS** i **AN** odvojene su sklopke, svaka za drugu vrstu šuma, i mogu se slobodno kombinirati. Nijedna ne dopire do dekodera, pa ih podešavajte samo po sluhu.

- **NR** procjenjuje šum u svakom dijelu zvučnog spektra i stišava te dijelove, a ostavlja ono što se diže iznad šuma. Stalni tonovi poput CW tona ili nosioca prepoznaju se kao signal i zadržavaju. Obično šum između riječi padne za 10 do 12 dB, dok jak govor gubi znatno manje od 1 dB.
- **NB** prati ovojnicu zvuka i utišava samo uzorke koji skoče daleko iznad nje, otprilike jednu milisekundu po prasku, uz meko utišavanje i vraćanje kako samo zatamnjivanje ne bi kliknulo. Filtri brujanja mreže od 50 Hz i 60 Hz prate ovaj gumb.
- **NS** nekoliko sekundi mjeri vlastitu razinu šuma opsega i na sve što leži na toj razini primjenjuje stalno smanjenje, dublje na visokim zvučnim frekvencijama nego na niskim. Gdje NR reagira iz trenutka u trenutak, NS je spor i ujednačen: smanjuje šištanje bez "podvodnog" zvuka jakog smanjenja šuma. Radi samo u USB, LSB i AM i ponovno mjeri nakon svakog ugađanja ili promjene načina rada.
- **AN** sam pronalazi i uklanja stalne tonove, nekoliko odjednom, i drži u zarezu i ton koji pluta. U CW-u je zaobiđen, jer je tamo željeni signal i sam stalni ton.

NR i NS dodaju svaki oko 40 ms kašnjenja (zajedno oko 80 ms); NB i AN ne dodaju ništa.

**SQL** ima tri postavke: **Off** (uvijek svira), **Auto** (sam postavlja prag) i ručnu, s klizačem. U FM-u se sam uključuje 2 dB iznad šuma kanala; ako je postaja već na frekvenciji, ostaje otvoren dok kanal ne utihne i tek tada postavlja prag, kako ne bi odrezao ništa od onoga što slušate. Drugi način rada ponovno ga gasi, osim ako ste u međuvremenu pritisnuli SQ ili pomaknuli njegov klizač. Dok je SQ ugašen, njegov prag prikazuje se sivo.

**AI** koristi RNNoise, malu neuronsku mrežu uvježbanu na govoru, potpuno u vašem pregledniku: ništa se nikamo ne šalje i prijamnik nema dodatnog posla. Prvi klik učitava modul (oko 1,3 MB), a gumb pulsira dok se učitava. Klizač određuje koliko snažno radi dok netko govori (50 % zadano); između riječi sam radi jače. Oznaka AI ispod frekvencije svijetli cijan dok radi i napola je zatamnjena u načinima rada gdje ne djeluje (CW, FM, podatkovni načini i C-QUAM). Na slabim postajama, ispod oko +6 dB SNR-a, izglađuje svoje odluke kako govor ne bi zvučao "vodenasto"; ako vrlo slab signal i dalje zvuči obrađeno, smanjite klizač.

### Međuspremnik i kašnjenje

Zvuk stiže u preglednik u malim paketima od oko 35 ms, a preglednik drži malu zalihu kako zakašnjeli paket ne bi ostavio prazninu. Ta zaliha je **međuspremnik** (buffer) i ona je najveći dio kašnjenja između prijamnika i vašeg zvučnika. Gumb sa znakom mreže podiže međuspremnik za jedan korak po kliku i postaje zelen iznad najnižeg koraka; klizač pokraj njega bira korak od 1 do 6. Najniži korak odgovara žičnoj vezi; telefoni počinju na koraku 2, a na kućnom Wi-Fiju kašnjenje je obično oko 100 do 150 ms. Da vidite kako se vaša veza ponaša, otvorite stranicu s `?diag=1` dodanim adresi: `/mobile` tada pokazuje kašnjenje, nepravilnost veze i stanje međuspremnika, a stranica za računalo svakih deset sekundi piše isti redak u konzolu preglednika (F12).

### Načini rada podrobno

- **SAM.** Drugi pritisak na **AM** daje sinkroni AM; oznaka postaje žuta. Redak poput `SAM +3.2 Hz · 97%` pokazuje koliko je nosilac postaje udaljen od skale i koliko je detektor dobro zaključan: žuto od 85 %, sivo ispod 60 %. Postaja na svojoj nazivnoj frekvenciji pokazuje unutar nekoliko desetinki herca; veći broj je vlastito odstupanje postaje. Treći pritisak vraća obični AM.
- **QUAM.** Stereo počinje oko dvije sekunde nakon ugađanja, kad je pilot postaje od 25 Hz prisutan i čist. Dva dekodera rade jedan uz drugi, jedan za najbolje razdvajanje dok je nosilac stabilan i jedan otporniji dok slabi, a prijamnik sam prelazi s jednog na drugi; pilot se filtrira iz zvuka. Zvuk dobiva blago isticanje visokih od oko 2 dB od 2 kHz naviše, a iznad oko 3,7 kHz visoki sviraju mono, jer je ondje stereo razlika srednjevalne postaje uglavnom šum. U AM-u i QUAM-u klizač glasnoće prestaje pojačavati oko 60 %: radiodifuzni zvuk već je komprimiran i tu dostiže punu razinu. C-QUAM je jedini način rada koji se prenosi Opusom (stereo, 320 kbit/s, podešen za glazbu); svaki drugi dolazi kao FLAC bez gubitaka.
- **FM** se otvara širok 10 kHz ispod 30 MHz, a iznad toga na kanalu od 12,5 kHz; prijamnik koji šalje zvuk od 12 kHz demodulira 11,96 kHz tog kanala, u što stane cijeli FM signal od 12,5 kHz.
- **CW** se otvara širok 250 Hz. Prozor **IF Filters** ima gumbe **100 Hz** i **250 Hz**; na 100 Hz signal mora biti ugođen unutar oko ±50 Hz. **CW-L** uzima ton ispod nosioca; stranica za računalo nema gumb za to, ali `/mobile` ima, a poveznica ga može navesti. Poveznice pisane za KiwiSDR ili UberSDR također rade: `modulation=CWU` otvara se u CW-u, a `modulation=CWL` u CW-L.

### IQ: snimanje i demodulatori

**IQ** šalje 12 kHz opsega sa središtem na skali, I lijevo i Q desno, kako ga svira KiwiSDR. Zvuči kao šištanje, jer je to signal prije svake demodulacije. Uvijek se šalje bez gubitaka (FLAC), jer bi Opus uništio fazu između dvaju kanala. Razina prati opseg: šum ostaje oko −45 dBFS, a jaka postaja dovodi se na oko −20 dBFS. NR, NB, NS, AN, AI i squelch ne djeluju, a odabir IQ-a gasi svaki dekoder koji radi. **Audio** pod *Recording Options* ga snima; **Download IQ** zatim sprema WAV datoteku (16-bitni stereo) s imenom na primjer `PhantomSDR_20261026_031500Z_6030000Hz_IQ.wav`, koju HDSDR, SDR#, SDRuno i SDR++ otvaraju već ugođenu.

Gdje postaja to nudi, **Width** ima i **24 kHz** i **48 kHz**: 24 kHz obuhvaća široke DRM načine ili postaju s obje susjedne, 48 kHz skupinu radiodifuznih postaja ili cijeli CW podopseg. Širi IQ stoji postaju više slanja (oko 0,7 Mbit/s na 24 kHz i 1,4 Mbit/s na 48 kHz, prema 0,35 Mbit/s na 12 kHz), pa postaja odlučuje koliko ga slušatelja može imati istodobno; kad su sva mjesta zauzeta, ostajete na 12 kHz, a stranica ponovno pita svakih 30 sekundi.

Ploča **IQ Demodulators** pokreće do šest prijamnika na I/Q-u u vašem pregledniku, bez ponovnog ugađanja prijamnika. Svaki redak ima svoj način rada (USB, LSB, CW, AM, DSB, FM), svoju frekvenciju s gumbima od 100 Hz i 10 Hz, traku razine, **M** za utišavanje i gumb za uklanjanje; odabrani redak ima i **Width**, **Volume** i **Pan**. **DSB** sam prati nosilac, pa DSB s potisnutim nosiocem i AM ostaju čisti i stabilni. Primjer: DX postaja koja radi split, s jednim LSB demodulatorom na DX-u postavljenim lijevo i jednim na pozivateljima nekoliko kHz više postavljenim desno.

### Alati vodopada podrobno

- **Zoom** ima 20 koraka; svaki sužava pogled oko skale istim faktorom, do nekoliko kHz. **To Band** i gumbi opsega pomiču i klizač, pa sljedeći pomak nastavlja zumirati od pogleda na opseg.
- **Auto Adj.** pretvara razinu šuma preko vidljivog raspona u ujednačenu tamnu pozadinu, i ondje gdje se šum razlikuje od jednog dijela raspona do drugog, i rasteže sve iznad nje. Dok je uključen, klizači Min i Max zaključani su i pokazuju izmjerenu razinu šuma i vrh, a dB ljestvica spektra skrivena je, jer su njegove visine tada prilagođene razine. SERVICES, HF FAX i NAVTEX uključuju ga dok rade.
- **3D.** Klik na stariji redak ugađa na frekvenciju tog retka, a frekvencija pod mišem tada daje i starost retka (na primjer `7.074.000 · −6 s`). Oznake lijevo pokazuju koliko je sekundi redak star, one desno koliko dB iznad Min dopire vrh. **⚙** podešava **Angle** i **Depth**, **Reset** vraća zadane vrijednosti. Pogled treba WebGL2; video snimka napravljena dok je otvoren snima 3D pogled.
- **Oznake aktivnosti** pojavljuju se na rasponu od 3,5 MHz ili manje. Signali ispod oko 10 dB SNR-a (osim slabog SSB-a), sve što je šire od jednog kanala i nosilac koji se 10 minuta ne prekine izostavljaju se, a široki digitalni načini poput RADE-a mogu se prikazati kao SSB. Sysop ih može isključiti ili odabrati opsege, po prijamniku pod **Receivers → ✎ CHANGE SETTINGS**.

### Zvučni analizator podrobno

Frekvencijska os analizatora prati način rada: 0–4,5 kHz u SSB-u, 0–2 kHz u CW-u, 0–5,5 kHz u AM-u i FM-u, obrnuto u LSB-u kako bi se čitala u istom smjeru kao vodopad. Cijan crta označava skalu (u CW-u ton od 600 Hz), a pod mišem pokazuje i zvučnu frekvenciju i frekvenciju u eteru. U AM-u i FM-u pokazuje postaju kao na vodopadu, s nosiocem u sredini. Redak ispod spektra daje zauzetu širinu (metoda −26 dB) s ocjenom: zeleno unutar norme, jantarno široko, crveno za vjerojatan splatter. Dok je analizator otvoren, stranica drži drugu, skrivenu vezu vodopada sa središtem na postaji, kako bi svako mjerenje radilo pri svakom zumu; ona stoji oko 12–14 KB/s, nekih 45 MB na sat, pa zatvorite analizator na vezi s ograničenim prometom. Gumb **Mute** u njegovu zaglavlju utišava prijamnik dok analiza traje, korisno za provjeru vlastite emisije. U SSB izvješću **Store A** čuva prosječni oblik glasa kao isprekidanu krivulju za usporedbu nakon što druga postaja nešto promijeni, a **Generate a listening report** preuzima HTML datoteku s ocjenama, slikom spektra i zadnjih 20 sekundi zvuka. Mjerenja su okvirna: feding, filtar i AGC utječu na njih, pa radije koristite Slow AGC.

### Chat i oznake podrobno

U chatu **↪ Reply** pokraj vremena poruke odgovara na nju: redak iznad polja za unos pokazuje na što odgovarate (Esc odustaje), a odgovor se pojavljuje uvučen ispod poruke, s kratkim citatom. Poslužitelj čuva zadnjih 20 poruka. Frekvencija u poruci je poveznica koja ugađa onamo u načinu rada navedenom uz nju i uokviruje opseg kao **To Band**.

**Oznaka** (bookmark) ima ime i neobaveznu kratku naljepnicu. Na vodopadu se pojavljuje kao tanak cijan okvir sa žutim tekstom, iznad oznaka postaje, a njezin klik ima prednost: ugađa i postavlja način rada, točno kao oznaka postaje. Olovka uređuje oznaku, koš je briše, **Export** sprema popis kao JSON datoteku, a **Import** učitava jednu, pa se popis može dijeliti ili prenijeti na bilo koji drugi prijamnik PhantomSDR-Plus.

### Stranica propagacije

**Propagation**, pod **Open Additional Info**, ocjenjuje svaki opseg od 160 m do 6 m kao Good, Fair, Poor ili Closed za pet udaljenosti: do 300 km, 300–1000 km, 1000–2000 km, 2000–3000 km i DX iznad 3000 km. Ocjene dolaze od najbližih ionosonda (foF2 i MUF), položaja Sunca te sunčevih i geomagnetskih podataka (sunčev tok, Kp, X-zrake, sunčev vjetar). Karta je globus sa središtem na postaji: povucite da ga zavrtite, povucite desnom tipkom ili s Ctrl da ga nagnete, a **2D / 3D** prelazi na ravnu kartu. Za svaki otvoreni opseg isprekidani prsten pokazuje gdje završava njegova zona tišine, a puni njegov najveći domet; klik na opseg pokazuje njegovo vlastito otvoreno područje. Globus pokazuje i krivulje MUF i foF2, dan i noć sa sivom crtom te svaku ionosondu koja javlja. Treba WebGL2 i osvježava se svakih 10 minuta. To je procjena za putove s ovog prijamnika, a ne zapis onoga što se čuje.

Potpuno poglavlje: [Korisnički vodič](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/USER_GUIDE.md)

## 10. Dekoderi

### Pokretanje dekodera

Svaki dekoder radi u pregledniku slušatelja (DRM i RADE na poslužitelju), pa svaki slušatelj može dekodirati drugi signal. Pokrenite jedan njegovim gumbom u retku **Decoders**, ili postavite **Decoder** na **ON** i odaberite s popisa. Njegova ploča otvara se ispod kontrola; ponovni pritisak na njegov gumb, ili **— Select decoder —**, zaustavlja ga. Istodobno radi samo jedan dekoder; QRSS hvatač može raditi pokraj njega.

| Gumb | Dekodira |
|---|---|
| **FT8**, **FT4**, **FT2** | digitalne vrste rada za slabe signale, ciklusi od 15 / 7,5 / 3,75 sekundi |
| **JS8** | poruke s tipkovnice JS8Call-a |
| **WSPR** | svjetionike rasprostiranja slabih signala, utori od 2 minute |
| **CW** | Morseov kod, s **CW Browser**-om za sve signale odjednom |
| **FLDIGI** | ALE 2G HAM, RTTY, PSK31/63/125, QPSK, Olivia, Contestia, FST4W, MFSK16/32/64, MSK144, DominoEX, THOR, THROB, Hellschreiber, MT63, Packet i APRS |
| **SSTV** | slike televizije sporog skeniranja |
| **FAX** | meteorološke karte HF faksa |
| **NAVTEX** | pomorske sigurnosne poruke |
| **SERVICES** | HFDL poruke zrakoplova, pomorski i meteorološki RTTY, DSC, vremenske signale, Selcall, ALE, vojne modeme |
| **DRM** | digitalno emitiranje (poglavlje 11) |

Dekoder koji radi zadržava vrstu rada i propusni pojas koji mu trebaju dok ponovno ugađate. Klik na oznaku frekvencije s digitalnom vrstom rada također pokreće njezin dekoder. **Decoder ID**, iznad gumba, sluša otprilike pola minute i imenuje vrstu rada nepoznatog signala s pokazateljem pouzdanosti i mjerenjima na kojima se temelji; **Use** pokreće pravi dekoder. Prepoznaje FT8, FT4, JS8, WSPR, CW, NAVTEX/SITOR-B, RTTY, meteorološki RTTY, PSK31, Olivia, HF faks, SSTV i DSC.

### FT8, FT4, FT2 i JS8

| Područje | FT8 | FT4 | JS8 |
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

Frekvencije u MHz, USB prikaz. FT2 je nekoliko kHz iznad FT4 (na primjer 7.052–7.062 i 14.084 MHz). Svaki ciklus donosi novu skupinu poruka; duga poruka otvara se cijela klikom na njezin redak, a **Farthest** prikazuje najveću dekodiranu udaljenost. Ove su vrste rada strogo vremenski usklađene: držite sat računala sinkroniziranim, inače dekodiranje ne uspijeva.

### WSPR

Frekvencije prikaza (USB): 1.8366, 3.5686, 7.0386, 10.1387, 14.0956, 18.1046 i 21.0946 MHz. Odabir WSPR-a postavlja USB i propusni pojas 1350–1650 Hz. Traka prikazuje utor od 2 minute: cijan dok skuplja, jantarno dok dekodira, prazno dok čeka sljedeću parnu minutu.

### CW i QRSS

CW je na dnu svakog radioamaterskog područja (7.000–7.040, 14.000–14.070, 21.000–21.080 MHz). Pokretanje dekodera prebacuje na CW; prekidač **Browser — all signals** dekodira odjednom svaki CW signal između 200 i 3000 Hz, jedan po retku. **QRSS** hvatač prikazuje vrlo spore CW svjetionike kao sliku kroz nekoliko minuta; njegov popis **Band** ugađa poznate prozore, najprometniji je 10.140 MHz na 30 m.

| Područje | Središte prozora (kHz) |
|---|---|
| 2200 m | 137.70 |
| 630 m | 476.10 |
| 160 m | 1837.90 |
| 80 m | 3569.90 (Knights: 3500.85) |
| 60 m | 5288.55 |
| 40 m | 7039.90 (Knights: 7000.85) |
| 30 m | 10140.00, najprometniji |
| 20 m | 14096.90 |
| 17 m | 18105.90 |
| 15 m | 21095.90 |
| 12 m | 24925.90 |
| 10 m | 28125.70 |
| 6 m | 50294.30 |

### FLDIGI

Jedan prozor za mnoge vrste rada s tipkovnice: odaberite **Variant** (Amateur RTTY, PSK31·63·125, Olivia/Contestia, FST4W, MFSK, MSK144, DominoEX, THOR, THROB, Hellschreiber, MT63, ALE 2G HAM, Packet, APRS), zatim **Mode** ili brzinu ako varijanta ima više. Gdje ima frekvencije poziva, odaberite jednu u **Known frequency** i pritisnite **Tune**; inače pronađite signal na vodopadu i koristite **⟳ Auto-tune Center**. Amateur RTTY, PSK i Olivia imaju **Browsere** koji odjednom dekodiraju svaki signal u propusnom pojasu. Packet na 300 Bd je USB ispod 30 MHz; 1200 Bd je FM iznad, a APRS prikazuje stanice na karti uživo.

| Varijanta | Središte | Brzina | Napomene |
|---|---|---|---|
| Amateur RTTY | 1000 Hz | 45,45 Bd, pomak 170 Hz | ITA2; **RTTY Browser** |
| PSK31·63·125 (BPSK/QPSK) | 1000 Hz | 31,25 / 62,5 / 125 Bd | Varicode; **PSK Browser** |
| Olivia / Contestia | 1000 Hz | ovisno o načinu (tonovi / širina) | snažan FEC; **Olivia Browser** |
| FST4W | 1500 Hz | T/R 120–1800 s | svjetionici slabih signala |
| MFSK16·32·64 | 1500 Hz | ovisno o načinu | **MFSK Browser** |
| MSK144 | 1500 Hz | T/R 15 / 30 s | meteorsko raspršenje |
| DominoEX, THOR | 1500 Hz | ovisno o načinu | inkrementalni FSK |
| THROB | 1500 Hz | 1, 2 ili 4 Bd | parovi tonova |
| Hellschreiber | 1500 Hz | ovisno o načinu | crta se kao slika |
| MT63 | 750, 1000 ili 1500 Hz | MT63-500, -1000 ili -2000, kratko ili dugo preplitanje | otporan; MT63-1000 long je najčešći |
| ALE 2G HAM | 1625 Hz | 125 Bd | HFLINK kanali |
| Packet / APRS | tonovi 1200/2200 Hz, ili 1700 Hz na 300 Bd | 1200 ili 300 Bd | AX.25; APRS s kartom |

Ako RTTY tekst izlazi nečitljiv, najprije pokušajte **Invert mark / space**: radioamaterski RTTY i Maritime FSK ostavljaju ga neoznačenim, meteorološki RTTY i Naval RTTY trebaju ga označenog (njihove predpostavke to rade).

### SSTV, HF faks i NAVTEX

- **SSTV**: slike na 14.230 MHz (glavna frekvencija poziva), 14.233, 21.340, 28.680, i 7.171 i 3.845 MHz u LSB. Bočni pojas bira se za vas (LSB ispod 10 MHz, USB iznad); ostavite **Mode** na **Auto** za Martin, Scottie i Robot.

| Način | Slika | Trajanje |
|---|---|---|
| Martin M1 / M2 | 320×256 u boji | 114 s / 58 s |
| Scottie S1 / S2 | 320×256 u boji | 110 s / 71 s |
| Scottie DX | 320×256 u boji | 269 s |
| Robot 36 / 72 | 320×240 u boji | 36 s / 72 s |

- **HF FAX**: odaberite stanicu (više od 20 u svijetu, kao DDH3/DDK3 Njemačka, SVJ4 Grčka, JMH Japan) i frekvenciju, i pritisnite **▶ Tune**; tablica **Next Transmissions** odbrojava do sljedećih emitiranja, jantarno unutar 3 minute i crveno unutar 30 sekundi.
- **NAVTEX**: 518 kHz (međunarodni, na engleskom), 490 kHz (nacionalni) i pet HF kanala (4209.5, 6314, 8416.5, 12579, 16806.5 kHz); pritisnite **⇒ Tune & Set IF**.

### SERVICES

Jedan prozor za uslužne službe, s popisom **Service**:

- **HFDL**: poruke između zrakoplova i zemaljskih stanica: položaji, ACARS tekst, prijave. Odaberite zemaljsku stanicu i frekvenciju, pritisnite **⇒ Tune & Set IF** i pričekajte squittere od 32 sekunde. Svaki redak povezuje zrakoplov s FlightAwareom, a **Map** prikazuje zrakoplove koji su javili položaj. Iz Europe se danju dobro čuju: 17967 i 21955 kHz.
- **Maritime FSK / SITOR**, **Weather RTTY** (njemačka meteorološka služba, DWD, na 4583, 7646 i 10100.8 kHz) i **Naval RTTY**.
- **DSC** (pozivi brodova), **Time Signals** (DCF77, MSF, RWM, WWV, WWVH), **HF Selcall**, **ALE 2G**, **AQC-ALE**, **FSK vrste rada** SITOR-A, ARQ-E i ARQ-E3, **STANAG 4285**, **MIL-STD-188-110A** i **3G ALE**.

| Služba | Što dobivate |
|---|---|
| Maritime FSK / SITOR | promet obalnih stanica i sigurnosne poruke: 2174.5 kHz, NAVTEX 518/490 kHz i HF SITOR kanali (4210 do 26100.5 kHz) |
| Weather RTTY | prognoze DWD-a na engleskom (4583, 7646, 10100.8 kHz) i njemačkom (11039, 14467.3, 147.3 kHz), sa sljedećim emitiranjima |
| Naval RTTY (PBB CARB) | emitiranje dostupnosti kanala Kraljevske nizozemske mornarice, 18 frekvencija od 2474 do 20098 kHz |
| DSC | digitalni selektivni pozivi brodova: pogibelj, hitnost, sigurnost i redovni pozivi, s položajima |
| Time Signals | datum i vrijeme s DCF77 (77.5 kHz) i MSF (60 kHz), WWV/WWVH (2.5–25 MHz) s DUT1, RWM (4996, 9996, 14996 kHz) samo vremenska sinkronizacija; jedna do dvije minute na dobrom signalu |
| HF Selcall | selektivni pozivi Codana, Barretta i drugih kopnenih i pomorskih mreža (CCIR 493-4) |
| ALE 2G, AQC-ALE, 3G ALE | automatsko uspostavljanje veze HF mreža |
| SITOR-A, ARQ-E, ARQ-E3 | uslužne FSK vrste rada |
| STANAG 4285, MIL-STD-188-110A | vojni modemi serijskog tona; STANAG 4285 sam pronalazi brzinu i preplitanje |

Svaka služba postavlja vlastitu vrstu rada i filtar, i ima vlastiti popis poznatih frekvencija s **⇒ Tune & Set IF**.

### Savjeti

- Ugodite frekvenciju koju predlaže ploča dekodera, u prikazanoj vrsti rada; većina digitalnih vrsta rada koristi USB.
- NR, NB, NS, AN i AI nikad ne dolaze do dekodera, a dekoderi nastavljaju raditi dok je stranica utišana, pa možete utišati zvučnik i ostaviti dekoder ili QRSS hvatanje da skuplja.
- **Alt + Shift + R** naglas čita dekodirani tekst.

### Decoder ID podrobno

**Decoder ID** je zadano isključen i ne stoji ništa dok je isključen. Pritisnite **On** i ostavite signal ugođen: oko pola minute pokazuje *Listening…* s trakom napretka, jer njegova vremenska mjerenja trebaju dva puna FT8 ciklusa, a zatim imenuje način rada s postotkom pouzdanosti, zeleno iznad 75 %, jantarno iznad 50 %, narančasto ispod. Narančasti odgovor shvatite kao naznaku. Pokraj njega stoji što je izmjereno: zauzeta širina, razmak tonova, brzina simbola, trajanje praska, UTC mreža kojoj odgovara i omjer signala i šuma. **Use** pokreće dekoder i priprema prijamnik za njega; za načine rada prozora FLDIGI i SERVICES bira i pravu inačicu (RTTY, PSK31 ili Olivia; Weather RTTY; DSC). Sljedeći kandidati slijede nakon **or**; klik isprobava jednoga. Mala oznaka znači da je ugođena frekvencija poznata pozivna frekvencija za taj način rada, što se uračunalo u poredak. Decoder ID nikad sam ne mijenja dekoder i sam se gasi čim se dekoder pokrene.

### QRSS grabber podrobno

Grabber ima vlastiti odjeljak **QRSS** pokraj Spectrograma. **Show** ga otvara; odaberite prozor u **Band** i pritisnite **Tune**, koji ugađa onamo, prebacuje prijamnik na CW i postavlja propusni opseg upravo dovoljno širok za isječak koji gledate, pa skala pokazuje pravu QRSS frekvenciju. **Speed** odgovara trajanju točke svjetionika; **Centre** (100–3000 Hz) i **Span** (20, 50, 100 ili 200 Hz, otvara se na 100 Hz) biraju isječak; **Gain** (−10 do +40 dB) posvjetljuje slabe tragove; **Color** nudi Rainbow, Green i Grayscale; **Clear** briše sliku. Statusni redak ispod daje korištenu razlučivost (na primjer `0.183 Hz/bin · 5.5 s window`) i brzinu stupaca.

Kako čitati: stalan nosilac crta ravnu crtu; spori Morse crta ga kao kratke i duge crtice, koje se čitaju slijeva nadesno; zakrivljeni ili plutajući tragovi oscilator su svjetionika koji se zagrijava ili hladi, često po čemu redoviti promatrači prepoznaju postaju; okomite pruge preko cijelog isječka prasci su statike ili lokalni šum. Budite strpljivi: na QRSS 30 jedan stupac traje 5,5 sekundi, pa pozivnom znaku može trebati deset minuta ili više da prijeđe zaslon. Širok raspon pri sporoj brzini najteža je kombinacija za vaše računalo; na skromnom radije odaberite 50 Hz.

### HF FAX podrobno

Većina fax postaja koristi zadane vrijednosti označene s ★: **LPM** 120 (redaka u minuti), **IOC** 576 (indeks suradnje) i **Shift** 800 Hz; mijenjajte ih samo za postaju za koju se zna da koristi druge. Dvije žaruljice ispod slike pokazuju tonove početka i kraja: **300 Hz phasing** svijetli cijan na početku karte, **450 Hz stop** crveno na njezinu kraju, a **[PHASING]** u zaglavlju znači da se dekoder zaključao na novu kartu. Slika se pomiče prema gore, pa je najnoviji redak uvijek na dnu.

### Dobre navike s dekoderima

- FT8, FT4, FT2, JS8 i WSPR ovise o satu vašeg računala, a ne postaje: držite ga usklađenim s internetskim vremenom (NTP). Sat koji griješi par sekundi dovoljan je da dekodiranje stane.
- Dekoderi nastavljaju raditi dok je stranica utišana ili pod squelchom, a kontrole šuma nikad do njih ne dopiru. Jedini prikaz koji prati ono što čujete je zvučni analizator, koji je namijenjen prikazu filtriranog zvuka.
- Istodobno radi samo jedan dekoder, ali QRSS grabber može raditi uz njega.
- Dekoder koji radi zadržava svoj način rada i propusni opseg dok ugađate; kad ga isključite, način rada i propusni opseg vraćaju se na zadanu vrijednost plana opsega za tu frekvenciju.
- Kad mnogo slušatelja dekodira istodobno, na postaji se ništa ne usporava: dekoderi rade u pregledniku svakog slušatelja (DRM i RADE na poslužitelju).

### Čitanje izlaza dekodera

**FT8, FT4 i FT2.** Svaki ciklus donosi skupinu poruka. Tipična, `CQ DX AA1BB FN31`, CQ je poziv AA1BB iz kvadrata FN31 koji traži udaljene postaje. Duga poruka završava s "…": klik na njezin redak otvara je cijelu, drugi klik je zatvara. Polje **Farthest** pokazuje najveću udaljenost dekodiranu u ovoj sesiji, u kilometrima.

**JS8** ima dva popisa. *Poruke koje još stižu* stoje na vrhu zeleno s trepćućim kursorom: JS8 poruka može trajati četiri ciklusa, cijelu minutu pri brzini Normal, pa se rečenica gradi ondje. *Dovršene poruke* pune glavni popis sa zvučnom frekvencijom, SNR-om (u referentnoj širini od 2500 Hz) i tekstom, s pozivnim znakovima zeleno. `SV1BTL KM17: HB` je heartbeat, postaja koja javlja da je u eteru; `KN4CRD: K0OG SNR -05` usmjerena je poruka, KN4CRD javlja K0OG-u da ga čuje s −5 dB. Poruka zatamnjena i u kurzivu istekla je prije nego što je stigao njezin zadnji dio: tekst je stvaran, ali može biti odrezan. JS8 ima pet brzina (Slow 30 s, Normal 15 s, Fast 10 s, Turbo 6 s, Ultra 4 s); gotovo sva aktivnost je na Normal, a JS8 je mnogo tiši od FT8, pa mu dajte pet ili deset minuta na 7,078 ili 14,078 MHz prije nego zaključite da nešto ne valja. Ostavite **Sync offset** na **Auto**.

**WSPR.** Svaki spot pokazuje parnu UTC minutu, pozivni znak, kvadrat odašiljača, njegovu snagu u dBm, točnu zvučnu frekvenciju unutar WSPR propusnog opsega i SNR. Prvo mjesto počinje u sljedećoj parnoj UTC minuti, pa je kratko čekanje nakon uključivanja normalno, a sat računala mora biti unutar otprilike jedne sekunde od UTC-a.

**CW.** Zaglavlje ploče daje ton signala u Hz i procijenjenu brzinu, na primjer `≈ 700 Hz · 22 WPM`, ili *scanning…* dok signal nije pronađen. Na praznom kanalu ništa se ne ispisuje, jer sam šum ne daje jasnu razliku između pritisnutog i otpuštenog ključa. Prepisuju se brzine od oko 8 do 40 WPM, uključujući Farnsworth slanje, a signal koji oslabi i vrati se nastavlja se čitati. Klizač **Pitch** postavlja ton od 500 do 800 Hz (600 Hz dok ga ne promijenite), **Save** upisuje tekst u datoteku. Dekoder voli jedan čist signal; jaki obližnji signali mogu ga zbuniti. **CW Browser** dok radi drži prijamnik na USB-u s filtrom 200–3000 Hz i vraća vam vaš način rada i filtar kad ga isključite.

**NAVTEX.** Svaka poruka uokvirena je s `ZCZC` i `NNNN`. Četiri znaka nakon `ZCZC` daju slovo postaje, temu (`A` su navigacijska upozorenja) i redni broj, pa je `ZCZC MA12` poruka 12 postaje M, navigacijsko upozorenje. Tablica rasporeda pokazuje slovo svake postaje, njezinu sljedeću emisiju i odbrojavanje, jantarno unutar 2 minute i crveno unutar 30 sekundi. Na 518 i 490 kHz domet je obično 200 do 400 nautičkih milja; KV kanali dosežu mnogo dalje.

**SSTV.** Statusni redak kaže što dekoder radi:

| Stanje | Značenje |
|---|---|
| `Waiting for VIS / AUTO lock` | sluša; još ništa nije prepoznato |
| `Martin M1? verifying sync…` | kandidat se provjerava na sljedećim redcima |
| `Martin M1 lock (VIS)` | zaključan prema zaglavlju slike |
| `Martin M1 lock (AUTO)` | zaključan prema ritmu sinkronizacijskih impulsa |
| `Martin M1 lock (MANUAL)` | pokrenut s **⏺ Force** |
| `Candidate rejected (no sync)` | kandidat nije prošao; normalno na šumu |
| `— sync lost, resetting` | signal je nestao usred slike |
| `Frame complete` | primljena je cijela slika |

Ispravno ugođena slika ima sinkronizacijske impulse na 1200 Hz, a sadržaj između 1500 Hz (crno) i 2300 Hz (bijelo). Ako vidite sliku na vodopadu, ali se dekoder ne zaključava (neobičan način, slab signal, propušteno zaglavlje), ručno odaberite način i pritisnite **⏺ Force**: slika počinje na vaš klik i ipak se prilagodi stvarnom sinkronizacijskom impulsu ako ga pronađe. Ručna promjena bočnog pojasa briše sliku i počinje iznova.

Potpuno poglavlje: [Dekoderi](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/DECODERS.md)

## 11. RADE i DRM

### FreeDV RADE

**RADE** je digitalni glas FreeDV-a: jasan govor iz slabih HF signala u oko 1,5 kHz. Obje inačice dekodira na poslužitelju stanice mali pomoćnik koji instalira `install_rade.sh` (instalacijski program ga nudi):

- **RADE2**: RADE V2, stabilna vrsta rada FreeDV-a 3.0 i novijih, uvijek USB. Nastavlja svirati do oko −6 dB SNR-a.
- **RADE1**: RADE V1; prvi pritisak u USB, zadano na svim područjima, kao u FreeDV-u; drugi u LSB, za stanicu koja još tako emitira; treći ga isključuje.

Pritisnite gumb i ugodite stanicu na njezinu USB frekvenciju (na 40 m, 7.174 MHz). Ploča prikazuje kad je dekoder sinkroniziran i omjer signala i šuma. Kod V2 pojavljuje se uputa **Tune up / Tune down 62 Hz** kad je frekvencija pomaknuta za jedan nosilac. Svaki drugi gumb vrste rada isključuje RADE. Popis **FreeDV Reporter** prikazuje stanice koje su sada u eteru; klik na jednu ugađa ondje i sam bira pravu inačicu RADE-a. Govor V1 i V2 izlazi na istoj razini. Ploča prikazuje i pozivne znakove pročitane iz javljanja (*Heard ZNAK · SNR · vrijeme UTC*).

Sysop održava dekodere ažurnima s `./install_rade.sh`, `./update_rade.sh` (samo V2) ili gumbom **SOFTWARE UPDATE** na Dashboardu; System Health prikazuje jesu li V1 i V2 spremni. Kad je **FreeDV Reporter, receive only** označen pod System Health, postaja je na qso.freedv.org prikazana kao postaja samo za prijem: jedan redak za svaku frekvenciju na kojoj slušatelji dekodiraju RADE, najviše 4, s čutim pozivnim znakovima.

Potpuno poglavlje: [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RADE_README.md)

### NORA V2

**NORA V2** je neuronski digitalni glas autora Pietera Ibelingsa, N4IP: govor iz slabih KV signala u manje od 1 kHz na USB-u. Dekodira se u vašem vlastitom pregledniku, ne na poslužitelju, pa postaja za njega ne mora ništa instalirati.

Pritisnite **NORA** uz naslov Mode (ili odaberite **Nora v2** u popisu Decoder, nakon DRM) i ugodite frekvenciju postaje (na 40 m, 7,177 MHz); dekoder je pronalazi do oko 150 Hz pomaka. Prvi put preglednik učitava dekoder (oko 7 MB, čuva se za sljedeće posjete). Ploča pokazuje kad je dekoder u sinkronizaciji, omjer signal/šum i čute pozivne znakove. **NORA Map** prikazuje NORA postaje koje su sada u eteru, s hamdv.rfcake.com; **RADE too**, uključen prema zadanim postavkama, dodaje RADE postaje, a klik na frekvenciju ugađa onamo i pokreće pravi dekoder.

Uz uključeno **NORA map (hamdv.rfcake.com), receive only** pod System Health, postaja se prikazuje na toj karti kao postaja samo za prijem dok slušatelji dekodiraju NORA V2, kao na FreeDV Reporteru. Prema zadanim postavkama je isključeno i odvojeno od FreeDV Reportera.

Potpuno poglavlje: [RADE README — NORA V2](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RADE_README.md#nora-v2)

### Mondrian

**Mondrian**, istog autora, je širi način rada: 2,3 kHz na USB-u (350–2650 Hz), s boljim zvukom kad ima mjesta i dobar signal. Pritisnite **MOND** uz **NORA** (ili odaberite **Mondrian** u popisu Decoder) i ugodite frekvenciju postaje; dekoder je pronalazi do oko 200 Hz pomaka. Dekodira se u vašem pregledniku s težinama Mondrian Lite (3,2 MB, učitavaju se jednom) i dijeli prozor NORA-e, popis **NORA Map** i prikaz na karti.

Potpuno poglavlje: [RADE README — Mondrian](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RADE_README.md#mondrian)

### PACE V1

**PACE V1**, istog autora, način je rada za slabe signale: jedan nosilac širok samo 600 Hz na USB-u (1200–1800 Hz), s kojim u autorovim testovima većina riječi još prolazi na −8 dB. Pritisnite **PACE**, drugi gumb uz naslov Mode, nakon AUTO (ili odaberite **PACE v1** u popisu Decoder), i pažljivo ugodite frekvenciju postaje; dekoder je pronalazi do oko 50 Hz pomaka. Dekodira se u vašem pregledniku s autorovim težinama (6,9 MB, učitavaju se jednom) i dijeli prozor NORA-e, popis **NORA Map** i prikaz na karti (način rada PACEV1).

Potpuno poglavlje: [RADE README — PACE V1](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RADE_README.md#pace-v1)

### AUTO

**AUTO**, prvi gumb uz naslov Mode (i na `/mobile`), sam pokreće pravi dekoder digitalnog glasa. Gleda postaje koje NORA map i FreeDV Reporter prijavljuju unutar 300 Hz od frekvencije (retci osvježeni u zadnjih 15 minuta; `/mobile` koristi samo NORA map), daje prednost postaji koja upravo ili najnovije odašilje, pokreće njezin dekoder i ugađa na postaju. Ručno ugađanje unutar 300 Hz vraća se na postaju; kad ništa nije prijavljeno, prijamnik se prebacuje na USB, a gumb postaje narančast. Postaju malo izvan frekvencije prima ondje gdje jest, samo za to emitiranje: prikazana frekvencija se ne pomiče. Ponovno pritisnite **AUTO** da ga isključite; dekoder nastavlja raditi.

Potpuno poglavlje: [RADE README — AUTO](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RADE_README.md#auto)

### Odabir načina digitalnog govora

| Način | Širina na USB-u | Dekodira se | Pronalazi se izvan ugađanja | Najbolji za |
|---|---|---|---|---|
| **RADE V1** | oko 1500 Hz (filtar 700–2200 Hz) | na poslužitelju | zaključava se za oko 1,5 s | FreeDV postaje većine operatera |
| **RADE V2** | oko 800 Hz (filtar 1040–1930 Hz) | na poslužitelju | oko ±30 Hz; jedan nosilac pored, ploča daje savjet od 62 Hz | slabe signale, do oko −6 dB SNR-a |
| **NORA V2** | oko 800 Hz (1100–1900 Hz) | u pregledniku | oko ±150 Hz | uzak, otporan govor |
| **Mondrian** | 2,3 kHz (350–2650 Hz) | u pregledniku | oko ±200 Hz | najbolji zvuk, kad ima mjesta i dobrog signala |
| **PACE V1** | 600 Hz (1200–1800 Hz) | u pregledniku | oko ±50 Hz | najslabije signale, većina riječi još na −8 dB |

Svi se primaju na gornjem bočnom pojasu; samo RADE V1 postaja koja još emitira na LSB-u treba drugi pritisak na **RADE1**. Kad ne znate način, **AUTO** ga pronalazi iz popisa postaja.

### Zvuk bez gubitaka za svaki govorni dekoder

Dekoderi digitalnog govora trebaju signal točno onakav kakav je primljen. Svi dobivaju FLAC zvuk bez gubitaka, nikad Opus: dok radi govorni dekoder (RADE V1, RADE V2, NORA V2, Mondrian ili PACE V1), stranica javlja poslužitelju da ne prima Opus, a poslužitelj tog slušatelja drži na FLAC-u, i na postaji čiji je `audio_compression` postavljen na `"opus"`, a C-QUAM ga u međuvremenu ne može prebaciti na Opus. Kad dekoder stane, slušatelj se vraća na postavku postaje. Sysop ništa ne treba podesiti.

### Dekoderi od 1. siječnja 2027.

Autor PACE-a i Mondriana, Pieter Ibelings (N4IP), poboljšao je oba prijamnika 1. siječnja 2027., a ova postaja koristi nove verzije. Signal, težine i način na koji ih stranica koristi nisu promijenjeni, pa stare i nove postaje rade zajedno, a preglednici sami dohvaćaju nove dekodere.

- **PACE V1 1.0.4** ima manje prekida nakon izgubljenog zvuka (zvučna kartica ili zauzeto računalo koje izgubi ili doda nekoliko milisekundi), u jakim jekama i kad prijamni filtar zareže u signal. Autor traži filtar koji propušta barem 1100 do 1900 Hz; gumb **PACE** postavlja upravo taj propusni opseg, pa ako ga sužavate ručno, ne idite unutar njega.
- **Mondrian** sada pronalazi stalne nosioce na signalu (radiodifuzna postaja, netko tko ugađa) i uklanja do četiri odjednom, a ograničava i praske statike. U testu s dva jaka nosioca na Mondrian signalu stari se prijamnik zaključavao samo petinu do trećinu vremena i nije pročitao pozivni znak; novi je zadržao cijeli govor i pozivni znak.

### RADE ploča i pozivni znakovi

| Žaruljica | Značenje |
|---|---|
| crvena, *Connecting to sidecar…* | RADE pomoćnik postaje nije dostupan (port 9012) ili ne radi |
| žuta, *Searching for signal…* | pomoćnik je spojen, ali još nije pronađen RADE okvir |
| žuta, *V2 signal ~62 Hz off — tune up / down* | samo RADE V2: postaja je jedan nosilac pored; gumb **▲ / ▼ 62 Hz** ponovno ugađa |
| zelena, *Synced · SNR x.x dB* | dekodira: govor svira |

FreeDV šalje pozivni znak operatera u svakom javljanju: RADE V1 na kraju javljanja, RADE V2 svakih nekoliko sekundi tijekom njega. Pozivni znak prikazuje se samo kad se dekodira bez pogreške, pa na slabom signalu ili uz feding neka javljanja ne donesu nijedan. S RADE V2 svako javljanje počinje 2 do 3 sekunde kasnije, jer V2 zadržava signal dok se zaključava, a zatim svira početak javljanja. Ispod oko −2 dB SNR-a zvuk V2 je utišan, osim ako zadnje dvije sekunde izgledaju kao pravi V2; tada svira do oko −6 dB. Tako se izobličeni zvuk drži podalje od prometnih LSB govornih frekvencija slušanih na USB-u. Kad isključite govorni dekoder, način rada i propusni opseg vraćaju se na zadanu vrijednost plana opsega.

### Kad digitalni govor ostane tih

1. Provjerite da netko emitira: **FreeDV Reporter** i **NORA Map** pokazuju tko je sada u eteru, a **AUTO** sam odlazi onamo.
2. Provjerite bočni pojas: svaki ovdašnji način rada je USB; samo stara RADE V1 postaja možda treba RADE1 na LSB-u.
3. Ugodite dovoljno blizu: PACE unutar oko 50 Hz, RADE V2 unutar oko 30 Hz (ili pritisnite gumb od 62 Hz koji nudi), NORA V2 unutar oko 150 Hz.
4. Dajte mu vremena: RADE V1 treba do 1,5 sekundi da se zaključa, RADE V2 2 do 3 sekunde, a dekoderi u pregledniku prvi put trebaju svoje datoteke (oko 7 MB za NORA V2 i PACE, 3,2 MB za Mondrian).
5. Mondrian treba svojih punih 2,3 kHz i dobar signal; na slabom pokušajte PACE ili RADE V2 ako ih postaja nudi.
6. Crvena RADE žaruljica stvar je sysopa: System Health pokazuje jesu li RADE V1 i V2 spremni, a ponovno pokretanje prijamnika pokreće i RADE pomoćnika.

### DRM

**DRM** (Digital Radio Mondiale) je digitalno emitiranje na kratkim i srednjim valovima. Dekodira se na poslužitelju stanice, pa svira u svakom pregledniku, uključujući xHE-AAC.

1. Pritisnite **DRM**. Vrsta rada pokazuje DRM, a propusni pojas pokriva cijeli kanal od 10 kHz.
2. Odaberite emitiranje u izborniku i kliknite **⇒ Tune**, ili sami ugodite središte DRM kanala.
3. Pratite lampice: čim **Audio** postane zelen, čuje se zvuk.

Izbornik prikazuje raspored DRM Reception Projecta, osvježavan svaki sat, s emitiranjima usmjerenima prema ovoj stanici na vrhu. Ploča prikazuje lampice sinkronizacije (Signal, Time, Frame, FAC, SDC, Audio), **WMER** (od oko 10 dB zvuk se dekodira), MER, SNR, način otpornosti, širinu pojasa, QAM, zaštitu i kodek, te ime, jezik i tekstnu poruku postaje. Dok je DRM uključen, vlastiti zvuk prijemnika je utišan. Sysop gradi dekoder s `./setup-drm.sh` i na Dashboardu postavlja koliko DRM slušatelja može dekodirati istodobno (1–20).

| Žaruljica ili vrijednost | Značenje |
|---|---|
| **Signal, Time, Frame, FAC, SDC, Audio** | žaruljice sinkronizacije: zelena OK, jantarna pogreška podataka, crvena CRC pogreška, siva nije prisutno; zvuk izlazi kad je **Audio** zelen |
| **WMER** | vrijednost koja predviđa dekodiranje: od oko 10 dB zvuk se dekodira |
| **MER, SNR** | omjer pogreške modulacije i omjer signala i šuma, u dB |
| **Mode, BW, QAM, Prot** | način otpornosti (A–E), širina kanala, konstelacija i razine zaštite |
| **Codec** | AAC, AAC+SBR ili xHE-AAC, kako ga postaja signalizira |

Na slabom signalu ili uz feding oštećeni okvir zamire u kratku jeku i tišinu umjesto u nalet šuma, a dekoder se sam ponovno zaključava kad se signal vrati. "No decoder on the server for …" znači da ova postaja ne može dekodirati taj kodek. Za sysope: `./setup-drm.sh` gradi dekoder (instalacijske skripte ga pokreću, a `update.sh` ga nudi), pomoćnik se pokreće i zaustavlja s prijamnikom, a `DRM_ENABLED=0` ispred skripte za pokretanje ga isključuje.

Potpuno poglavlje: [Dekoderi](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/DECODERS.md)

## 12. Prijem u diverzitetu, KiwiSDR softver, upravljanje primopredajnikom

### Prijem u diverzitetu

Spojite svoj prijemnik s drugim prijemnikom negdje drugdje i slušajte onaj koji u tom trenutku ima bolji signal. Kad jedna lokacija upadne u feding, druga obično nije. To je odabir, s kratkim pretapanjem pri svakoj promjeni, a glasnoća glasa se izjednačava da promjena ne skače.

1. Otvorite ploču **Receive Diversity** ispod prozora dekodera.
2. Odaberite vrstu drugog prijemnika: **PhantomSDR+** (`host:9000`), **KiwiSDR** (`host:8073`), **UberSDR** (njegov uobičajeni web port) ili **WebSDR** (`host:8901`).
3. Upišite njegovu adresu, ili odaberite spremljenu, i pritisnite **Start**.
4. Ugađajte svoj prijemnik kao i inače; drugi slijedi frekvenciju, vrstu rada i propusni pojas.

Sve radi u pregledniku slušatelja; samo WebSDR kao partner treba WebSDR relej stanice. Slušate jednu do tri sekunde iza stvarnog vremena, a dekoderi i dalje koriste lokalni prijemnik. Ono što dobivate je kontinuitet na putu s fedingom, i često manje lokalnog šuma, ne jači signal.

**Čitanje ploče.** Pokraj naslova jedna riječ kaže gdje ste: `off` (sivo), `Please wait…` (jantarno: spaja se, ili je spojeno i još poravnava), `Ready` (zeleno: povezano, zaključano i prati bolju lokaciju) ili vlastita pogreška drugog prijamnika crveno, što znači da nije uspio i neće se sam oporaviti. Jantarno znači čekajte dalje, crveno znači pročitajte poruku. Obojena točka pokazuje koju lokaciju čujete: zelena za vaš prijamnik, cijan za drugi. Mala tablica ispod daje:

| Redak | Značenje |
|---|---|
| **link** | veza s drugim prijamnikom; `ready` je ono što želite, neuspjeh pokazuje tekst pogreške drugog poslužitelja |
| **aligned** | izmjereno kašnjenje između dvaju tokova kad se zaključaju zajedno, ili `searching` |
| **corr** | koliko se dva toka slažu, ima smisla nakon poravnanja |
| **remote audio** | zvuk koji stiže s drugog prijamnika; `none` jantarno znači da se ništa ne dekodira |
| **SNR local / remote** | dvije vrijednosti omjera signala i šuma koje se uspoređuju |
| **switches** | koliko je puta promijenio lokaciju |

Poravnanje traje oko 15 sekundi i to je normalno: dva toka uparuju se po ovojnicama zvuka, a drugo mjerenje mora se složiti s prvim prije nego što se rezultatu vjeruje. Treba signal na oba kraja; ispod oko 10 dB SNR-a na jednoj lokaciji ostaje na `searching`, a opseg sa samim šumom nikad se ne poravna.

**Remote SNR trim.** Ovaj klizač naginje izbor između dviju lokacija; ništa drugo ne mijenja. Ugodite oba na stalan signal, pričekajte `aligned` i pola minute pratite dvije SNR vrijednosti. **+15** nameće udaljenu lokaciju, a **−15** vašu: poslušajte svaku, jer samo tako čujete jednu lokaciju samu. Ako udaljena pokazuje, recimo, 5 dB manje, a zvuči jednako dobro, postavite **+5**. Stalno prebacivanje znači da je postavka preblizu izjednačenju. Počnite od 0 za drugi PhantomSDR-Plus i malo iznad 0 za KiwiSDR ili UberSDR; ako trebate više od oko ±8 dB, jedan je prijamnik za taj put stvarno lošiji.

**Spremljeni prijamnici.** Svaku adresu koju koristite pamti vaš preglednik, u popisu za svaku vrstu prijamnika; gumb **☰** ga otvara. Unosi se mogu imenovati, premještati i uklanjati; **export** i **import** spremaju popise kao datoteku, a **QR** ih prikazuje kao kod koji kamera telefona prenosi u karticu **Div** na `/mobile`.

**Kad ne radi.** Ako `link` nikad ne napusti *connecting*, adresa ili port su pogrešni (UberSDR koristi svoj uobičajeni web port). Tekst nakon pogreške dolazi od drugog prijamnika: pun poslužitelj, odbijena sesija ili prijamnik koji ne prima vanjske klijente; neki KiwiSDR-ovi traže lozinku. Ako zvuk stiže, ali se nikad ne poravna, dva prijamnika ne čuju isto: pokušajte s jakom radiodifuznom postajom. Diversity nije koherentan (bez fazanja i poništavanja), radi samo s dva prijamnika, a u stereo načinu poput C-QUAM-a zvuk prolazi nedirnut.

Potpuno poglavlje: [Prijem u diverzitetu](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RECEIVE_DIVERSITY.md)

### KiwiSDR softver

S `[kiwi_emulation] enabled = true` u postavkama prijemnika, softver pisan za KiwiSDR (AetherSDR, kiwiclient, kiwirecorder i drugi) spaja se izravno na stanicu, na istom portu, sa stvarnim ugađanjem, vodopadom, S-metrom i IQ-om. Isključeno je dok ga ne uključite.

Usmjerite klijent na istu adresu i port koje koriste slušatelji, bez putanje. Na primjer, s kiwirecorderom:

```bash
python3 kiwirecorder.py -s your.receiver.example -p 9000 -f 7100 -m lsb --tlimit=30
python3 kiwirecorder.py -s your.receiver.example -p 9000 -f 6030 -m iq --tlimit=30
```

Kiwi klijent zvuči tanje od web stranice, jer stranica ponovno gradi zvuk u pregledniku (basovi, prisutnost, kompresor i klizač glasnoće). `audio_gain = 55.0` pod `[kiwi_emulation]` zatvara razliku samo za Kiwi klijente; počnite od 55 do 60 dB i birajte po sluhu. Kiwi S-metar stupanj po stupanj reproducira vlastiti instrument stranice, pa klijent i stranica pokazuju isti signal istom jačinom.

Potpuno poglavlje: [Emulacija KiwiSDR klijenta](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/Aether_config.md)

### Upravljanje primopredajnikom

Držite svoj primopredajnik i prijemnik na istoj frekvenciji, vrsti rada i širini filtra: okrenite kotač uređaja i vodopad slijedi; kliknite na signal i uređaj se ugađa ondje; prijemnik se može utišati dok emitirate. Pomiče samo vašu vlastitu sesiju slušanja. Tri načina:

- **Desktop PhantomSDR+**, desktop aplikacija za Linux i Windows, s izbornikom **Rig**: ugrađena podrška za uređaje Icom, Yaesu, Kenwood, Elecraft, FlexRadio i QRP Labs, više od 300 uređaja preko Hamliba, rigctld-a ili flrig-a, i Icom LAN/WiFi. Inačica 7.0 upravlja i s 24 starija uređaja Icom, Kenwood i Yaesu preko CI-V ili CAT kabela, i prikazuje vodopad i S-metar samog uređaja gdje ih šalje.
- Gumb **TCI-CAT** na stranici prijemnika: **TCI** za ExpertSDR, AetherSDR, Thetis ili bilo koji Hamlib uređaj preko priloženog mosta, ili **Direct USB** izravno na uređaj preko njegova USB kabela (Chrome, Edge, Opera ili Firefox 151+, na https:// stranici), s **CAT Sync**, **Split** i **Mute on TX**.
- **CATsync Tool**, zaseban program za Windows koji sinkronizira frekvenciju i vrstu rada.

Na stranici prijamnika **Direct USB** može i uključiti i isključiti uređaj, a s Icomom koji šalje svoj scope (IC-7300 i drugi) sklopka **Rig scope** prikazuje taj scope kao traku vodopada ispod prijamnikove, na istim frekvencijama. **Split** ostavlja uređaj gdje jest dok ugađate stranicu, a **Mute on TX** utišava stranicu dok emitirate. Širina filtra i utišavanje pri emitiranju rade i na prijamnicima KiwiSDR, WebSDR i UberSDR te na svakom prijamniku PhantomSDR-Plus od verzije 4.1.0; na starijem PhantomSDR-Plus frekvencija i način rada i dalje prate, filtar ne.

### Direct USB podrobno

**Direct USB** razgovara s uređajem preko njegova USB kabela, kroz Web Serial preglednika; na vašem računalu ništa drugo ne radi. Treba Chrome, Edge, Opera ili Firefox 151 ili noviji na stolnom računalu (Safari i preglednici na telefonu nemaju Web Serial) te stranicu `https://`, ili `http://localhost` na računalu postaje; na običnoj adresi `http://` gumb je zasivljen uz razlog. Na Linuxu vaš korisnik mora biti u grupi `dialout`.

1. Otvorite **TCI-CAT** i odaberite **Connection: Direct USB**.
2. Odaberite **Rig** (54 modela po proizvođaču, ili *Other CI-V rig* / *Other Kenwood-compatible rig*). Njegov uobičajeni **Baud** i, na Icomu, njegova adresa **CI-V** (`94` za IC-7300) se popunjavaju; uskladite ih s izbornikom samog uređaja.
3. Kliknite **Choose port…** i odaberite port uređaja; preglednik ga pamti za ovaj prijamnik.
4. Uključite **CAT Sync**: port se otvara, a stranica prelazi na frekvenciju, način rada i filtar uređaja.

| Što | Kako prati |
|---|---|
| Uređaj → stranica: frekvencija | pomiče se samo skala; zum i svjetlina ostaju, a vodopad se pomiče samo kad frekvencija izađe izvan zaslona |
| Uređaj → stranica: način rada i filtar | USB, LSB, CW, AM, FM (podatkovni načini kao USB ili LSB); propusni opseg preuzima širinu filtra uređaja. Dekoder koji radi zadržava svoje |
| Stranica → uređaj | upisivanje frekvencije, oznaka, klik na vodopad, povlačenje propusnog opsega i svaka promjena načina rada pomiču uređaj; na Icomu se bira najbliži od FIL1/FIL2/FIL3, vlastite širine uređaja nikad se ne mijenjaju |
| Nije podržano | VFO B, RIT/XIT i pomaci transvertera; **Split** samo sprječava stranicu da pomiče uređaj |

**DTR** i **RTS** ostaju isključeni: na mnogim CAT kabelima uključuju odašiljač ili resetiraju uređaj. Port se sam otvara samo dok je CAT Sync uključen, pa otvaranje prozora nikad ne uzima uređaj WSJT-X-u ili programu za dnevnik; **Disconnect** ga oslobađa za njih. Izvlačenje kabela pokazuje *Link lost*, a ponovno uključivanje ponovno spaja. S IC-705 ili IC-905 odaberite *Serial Port A (CI-V)*, s IC-7610 ili IC-9700 port *Enhanced*; ako odabrani port ne odgovara, stranica pokušava drugi. Na Windowsima stranica ne otvara IC-705, jer Icomov upravljački program zamrzava preglednik; ondje koristite TCI s Hamlib mostom ili Desktop PhantomSDR+. Yaesu uređaji i Icomi koji ne šalju scope pokazuju traku **Rig S-meter** umjesto trake scopea.

| Poruka | Što učiniti |
|---|---|
| *Could not open the port* | zatvorite drugi program koji ga drži; na Linuxu `sudo usermod -aG dialout $USER`, zatim se odjavite i ponovno prijavite |
| *The rig did not answer at any usual speed* | uređaj je isključen, ili su **CI-V** ili vrsta pogrešni; **⏻ Power on** ako je isključen |
| *The rig answers only at 19200 baud* | postavite CI-V USB Baud Rate uređaja na 115200, kako bi njegov scope radio punom brzinom |
| Skala skače naprijed-natrag | drugi program (Desktop PhantomSDR+, program za dnevnik) također usklađuje uređaj; koristite jedan po jedan |

Potpuno poglavlje: [Upravljanje primopredajnikom](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RIG_CONTROL.md)

## 13. Zaštita stanice

### Ograničenja veza

Javni prijemnik može preplaviti jedna adresa koja otvara mnogo sesija. Tri sloja ga štite:

1. **Prijemnik**: ograničenja po adresi pod `[limits]` u njegovim postavkama:

```toml
[limits]
per_ip=3            # slušatelja istodobno s jedne adrese
per_ip_sockets=0    # socketa istodobno; 0 znači per_ip * 4 + 4
per_ip_rate=40      # novih veza u minuti s jedne adrese
per_ip_ban_s=600    # sekunde odbijanja za adresu koja prijeđe brzinu
```

Sve je isključeno dok ne postavite; tri slušatelja po adresi dobar su početak. Vlastito računalo stanice nikad se ne ograničava, a iza `proxy.py`-a ograničenja broje stvarnu adresu posjetitelja.

2. **Jezgra**: `setup-firewall.sh` dodaje neobavezni nftables sloj koji odbacuje navalu prije nego što poslužitelj pročita ijedan bajt, i ne može vas zaključati izvan vašeg vlastitog računala.
3. **Preglednik**: odbijeni slušatelj saznaje zašto, a stranica ne pokušava ponovno sama.

Blokade s ploče, pojedinačnih adresa i cijelih mreža, dolaze povrh toga.

**Što vidi odbijeni slušatelj.** Prekinuta zvučna veza završava sesiju; ništa se samo ne spaja ponovno, namjerno. Slušatelj kojega odbije ograničenje (kod zatvaranja 4003) vidi *This receiver refused the connection*, razlog i napomenu da se svi koji dijele internetsku vezu računaju kao jedna adresa. Kick (kod zatvaranja 4001) jednostavno završava sesiju bez poruke: to je sysop koji završava sesiju, a ne kazna, i ponovno učitavanje vraća slušatelja. **Ban** je isti kick s odbijanjem od 8, 16 ili 24 sata.

**Vidjeti da radi.** `grep Refused spectrumserver.log` navodi odbijene adrese, najviše jedan redak po adresi svakih pet sekundi, pa poplava ne može napuniti disk. `sudo ./setup-firewall.sh --status` pokazuje pravila sloja jezgre, a `counter packets` svakog pravila broj je koji je stvarno odbacilo; sve nule znače da ništa nije blokirano.

**Odabir brojeva.** Zapamtite da se klub, škola, ured ili mobilna mreža pojavljuju kao jedna adresa, a svi iza nje dijele jednu kvotu. Ako slušatelj javi da se ne može spojiti, najprije provjerite `grep Refused`.

Potpuno poglavlje: [Ograničenja veza](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/CONNECTION_LIMITS.md)

### Toplinska zaštita

WebSDR drži procesor zaposlenim cijeli dan. Toplinska zaštita čita temperaturu procesora svake 2 sekunde i penje se ljestvama: upozorava, usporava (smanjuje takt procesora za 20 %), zaustavlja poslužitelj, i ponovno ga pokreće kad procesor ostane hladan 5 minuta. Pragovi se izvode iz vašeg vlastitog procesora.

| Način | Upozorava | Usporava | Zaustavlja | Ponovno pokreće |
|---|:--:|:--:|:--:|:--:|
| `log` (zadano) | ✓ | — | — | — |
| `throttle` | ✓ | ✓ | — | — |
| `stop` | ✓ | ✓ | ✓ | — |
| `stop+restart` | ✓ | ✓ | ✓ | ✓ |

Isporučuje se u načinu `log`, koji samo zapisuje u `crash.log` što bi učinio: ništa nije zaštićeno dok ne odaberete način. Najprije provjerite s `python3 thermal_guard.py --once`, ostavite ga u `log` nekoliko dana, zatim ga naoružajte: ploča → **Settings** → **THERMAL GUARD** → **MODE** → `stop+restart`, preporučeni način za javnu stanicu bez nadzora. Nakon dva toplinska zaustavljanja u jednom satu prestaje se sam ponovno pokretati i ostavlja poslužitelj ugašenim da ga pogledate.

**Kako odlučuje.** Zaštita vjeruje samo stvarnim senzorima CPU-a (`coretemp` na Intelu, `k10temp` ili `zenpower` na AMD-u, `cpu_thermal` na Raspberry Piju). Svaki prag postavljen je ispod kritične temperature koju objavljuje vaš vlastiti CPU:

| Vaš CPU javlja | warn (−12 °C) | throttle (−8 °C) | stop (−5 °C) | resume (−25 °C) |
|---|---|---|---|---|
| Intel, kritično 100 °C | 88 | 92 | 95 | 75 |
| AMD Ryzen, kritično 95 °C | 83 | 87 | 90 | 70 |
| Raspberry Pi, kritično 85 °C | 73 | 77 | 80 | 60 |

Na jednom vrućem očitanju ništa se ne događa: warn i throttle moraju trajati 30 sekundi, stop 60 sekundi, a ponovno pokretanje čeka 5 minuta ispod temperature resume.

**Testiranje.** Ne čekajte toplinski val da saznate radi li vaša skripta za zaustavljanje. U **Settings → THERMAL GUARD → TEST TEMPERATURE** upišite vrijednost iznad praga zaustavljanja (na primjer 97 na Intelu), spremite i pratite toplinsku karticu Dashboarda i karticu CRASH. U načinu `log` to pokazuje cijele ljestve bez ikakva rizika; u načinu `stop+restart` poslužitelj se stvarno zaustavi i vrati oko pet minuta nakon što ispraznite polje, pa to radite kad nitko ne sluša. **Ispraznite polje nakon toga**, inače zaštita i dalje čita vaš broj umjesto senzora.

**Saznati poslije.** Zaštita djeluje bez pitanja, što je i smisao na postaji bez nadzora. Svaka radnja upisuje se u `crash.log` (kartica CRASH); kartica Dashboarda pokazuje temperaturu, stupanj i zaustavljanja u zadnjem satu, stranica Graphs oblik događaja, a upozorenje vam to može odmah javiti. `grep THERMAL crash.log` kad se prijavite: prazno znači da nema ničega za znati.

Potpuno poglavlje: [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/THERMAL_GUARD.md)

### Statistika

Neobavezni poslužitelj statistike skuplja statistiku slušatelja za javnu stranicu **Statistics**; stranica **Visitors** ploče vodi privatnu statistiku za sysopa: posjetitelje, sesije, sate slušanja, najprometnije sate i države.

Potpuno poglavlje: [Poslužitelj statistike](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_hr.md)

## 14. Rješavanje problema

### Za slušatelje

| Problem | Pokušajte |
|---|---|
| Nema zvuka | Pritisnite gumb za početak; provjerite da kartica preglednika i računalo nisu utišani; kliknite na jak signal; pokušajte drugu vrstu rada; ponovno učitajte stranicu (F5). |
| Izobličen zvuk | Smanjite glasnoću, koristite pravu vrstu rada (AM signal u AM-u), suzite filtar. |
| Zvuk se prekida ili kasni | Podignite međuspremnik za jedan korak; koristite Wi-Fi ili kabel umjesto mobilnih podataka; zatvorite druge kartice. |
| Vodopad stoji | Provjerite vezu, zatvorite druge kartice, ponovno učitajte stranicu. |
| Dekoder ništa ne prikazuje | Ugodite frekvenciju koju predlaže njegova ploča, u prikazanoj vrsti rada; za FT8, FT4 i WSPR provjerite sat računala. |
| *Disconnected … without activity* | Time Limiter stanice; pritisnite **Connect again**. |
| *You disconnected* / *The sleep timer disconnected you* | Vaš vlastiti **⏻ Disconnect** ili tajmer za spavanje; pritisnite **Connect again**. |
| *This receiver refused the connection* | Ograničenje veza stanice (svi koji dijele vašu internetsku vezu broje se kao jedna adresa), ili zastarjela stranica; zatvorite druge kartice otvorene na istoj stanici i ponovno učitajte. |

### Za sysope

| Problem | Provjerite |
|---|---|
| Instalacija nije uspjela | Pročitajte `install.txt`: pokazuje koji korak nije uspio i zašto. Nakon ispravka ponovno pokrenite instalacijski program. |
| Prijemnik se ne pokreće | `tail -f logwebsdr.txt`; je li prijemnik priključen? Pokrenite `./stop-websdr.sh`, zatim ponovno skriptu za pokretanje. |
| Uređaj nije pronađen | Iskopčajte ga i ponovno ukopčajte; odjavite se i ponovno prijavite nakon instalacije (prava grupe). RTL-SDR ne smije držati DVB-T upravljački program jezgre, a RSP1A upravljački program jezgre msi2500; `logwebsdr.txt` pokazuje koji je upravljački program odabrala skripta za pokretanje. |
| Stranica se ne otvara s drugih računala | Vatrozid, i prosljeđivanje javnog porta (9000) na routeru. |
| Port je već zauzet | Drugi program ili druga kopija prijemnika: `./stop-websdr.sh`, zatim ponovno pokrenite. |
| Nema OpenCL uređaja | `clinfo` ne navodi nijedan: instalirajte OpenCL paket upravljačkog programa grafike, ili radite s `accelerator = "none"`. |
| Visoko opterećenje, zvuk se prekida svima | Koristite OpenCL; smanjite broj utora slanja spotova; provjerite toplinsku zaštitu i stranicu Graphs. |
| Administratorska ploča se ne otvara | `sudo systemctl status phantomsdr-admin phantomsdr-proxy`; ponovno ih pokrenite. |
| https ne radi | `bash setup-https.sh --status`; portovi 443 i 80 proslijeđeni, DNS ime pokazuje na vašu adresu. |
| Nešto ne valja nakon ažuriranja | `./update.sh --restore LAST`, ili **⬆ SOFTWARE UPDATE… → Go Back…** na Dashboardu. |
| Izgradnja staje nakon ažuriranja | Staroj instalaciji trebaju novije biblioteke: ponovno pokrenite `./install.sh`. |

### Više za slušatelje

| Problem | Pokušajte |
|---|---|
| **AI** pulsira i ništa se ne mijenja | Prvi put učitava svoj modul (oko 1,3 MB); pričekajte nekoliko sekundi. |
| Govor zvuči "vodenasto" s AI | Smanjite klizač AI; na vrlo slabim postajama manja jačina zadržava prirodan govor. |
| Početak riječi odsijeca se u FM-u | Smanjite prag SQ ili isključite SQ dok slušate slabu postaju. |
| Nedostaje gumb **3D** ili globus propagacije | Vaš preglednik nema WebGL2; ažurirajte ga ili uključite hardversko ubrzanje. |
| Nema gumba **IQ** | Postaja je isključila IQ za slušatelje. |
| IQ ostaje na 12 kHz | Sva mjesta za širi IQ su zauzeta; stranica ponovno pita svakih 30 sekundi. |
| Oznaka **QUAM** ne postaje zelena | Postaja je obični AM, ili signal slabi ili ga dijeli s drugom postajom; stereo počinje oko 2 sekunde nakon ugađanja. |
| RTTY tekst je iskrivljen | Pokušajte **Invert mark / space**; amaterski RTTY i Maritime FSK ostavljaju ga neoznačenim, Weather i Naval RTTY trebaju ga označenog. |
| Nema oznaka aktivnosti | Uključite ih u kutu spektra i zumirajte na 3,5 MHz ili manje; starija postaja nema oznaka. |
| Digitalni govor je tih | Pogledajte *Kad digitalni govor ostane tih* u poglavlju 11. |
| FT8, FT4 ili WSPR ne dekodiraju ništa | Uskladite sat svog računala s internetskim vremenom. |

### Više za sysope

| Problem | Provjerite |
|---|---|
| Fedora ili openSUSE: ploča ili proxy ne pokreće se pri podizanju sustava | SELinux zabranjuje systemdu otvaranje zapisnika u vašoj kućnoj mapi: `./setup_admin.sh --selinux`, zatim ponovno pokrenite obje usluge. |
| Fedora ili openSUSE: nitko izvana ne može se spojiti | firewalld odbacuje javni port: `./setup_admin.sh --firewall`. |
| Ploča ostaje *activating*, zapisnik kaže *address already in use* | Ručno pokrenuta kopija drži port: `./manage_admin.sh stop`, zatim `sudo systemctl restart phantomsdr-admin phantomsdr-proxy`. |
| Vodopad je prazan kroz proxy | `sdr_host` u `admin_config.json` mora biti `127.0.0.1`; ponovno pokrenite ploču nakon promjene. |
| **Kick** kaže *no connections* | `sudo setcap cap_net_admin+ep $(which ss)` |
| Stanje uvijek pokazuje OFFLINE | Settings → SDR Process Name mora odgovarati imenu koje pokazuje `ps`. |
| Prijava spotova se ne pokreće | Pročitajte `autorun.log`: obično nedostaje poveznica `autorun/node_modules` (`ln -sfn ../frontend/node_modules autorun/node_modules`) ili nedostaje `taskset` (paket util-linux). |
| Prijava spotova radi, ali ništa ne dekodira (`504`, `tap closed 1006`) | Zvučni odvojak ne dopire do prijamnika; zadajte ga u `autorun.json` s `"server": { "host": "127.0.0.1", "port": <vaš port> }`, zatim Stop i Start. |
| Test Telegrama: *Forbidden* | Najprije otvorite svog bota i pritisnite **Start**; koristite svoj vlastiti Id od @userinfobot, a ne botov. |
| Test e-maila: *Sender address rejected* | Upišite punu adresu u **FROM** ili neka **USER** bude puna adresa. |
| Nema upozorenja kad je prijamnik stao | Treba oko minutu (dvije provjere), upozorenje se ponavlja najviše svakih 5 minuta, a kvadratić događaja mora biti označen. |
| RADE žaruljica crvena za svakog slušatelja | `ps aux | grep rade_helper`; ponovno pokrenite prijamnik njegovom skriptom za pokretanje, koja pokreće i pomoćnika; System Health pokazuje jesu li V1 i V2 spremni. |
| `lpcnet_demo: No such file or directory` | Izgradnja RADE V1 nije dovršena: ponovno pokrenite `./install_rade.sh`. |
| Nova tema ne pojavljuje se u ploči | Ponovno pokrenite ploču, zatim ponovno učitajte stranicu s **Ctrl+F5**. |
| Stranica Visitors je prazna | Čita `logs/users_*.jsonl`; provjerite postoje li te datoteke za odabrane dane. |

Potpuna poglavlja: [Upute za instalaciju](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/INSTALLATION.md), [Korisnički vodič](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/USER_GUIDE.md)

## 15. Naredbe na prvi pogled

Pokrećite ih iz mape `PhantomSDR-Plus`.

### Instalacija i postavljanje

| Naredba | Što radi |
|---|---|
| `bash install.sh` | potpuni instalacijski program za Ubuntu/Debian (`install_fedora.sh`, `install_arch.sh`, `install_opensuse.sh` za ostale) |
| `bash configure-station.sh` | ponovno postavlja pitanja o stanici i ponovno piše svaku datoteku postavki |
| `bash configure-station.sh --show` | ispisuje trenutne odgovore |
| `bash configure-station.sh --proxy-guide` | vodič za stanicu iza vašeg vlastitog reverse proxyja |
| `./add-receiver.sh` | dodaje još jedan prijemnik |
| `./setup-rtlsdr.sh`, `./setup-rsp1a.sh`, `./setup-airspyhf.sh`, `./setup-fobos.sh`, `./setup-hackrf.sh`, `./setup-rx888-udev.sh` | instaliraju ili ponovno instaliraju upravljački program prijemnika |
| `./install_rade.sh` | instalira ili ažurira FreeDV RADE dekodere |
| `./setup-drm.sh` | gradi DRM dekoder |
| `bash setup-https.sh` | postavlja https:// s Caddyjem (`--status` ga provjerava) |
| `bash setup-autostart.sh` | pokreće prijemnik pri podizanju sustava (`--status`, `--remove`) |

### Rad

| Naredba | Što radi |
|---|---|
| `./start-rx888mk2.sh` (ili skripta za pokretanje vašeg prijemnika) | pokreće ili ponovno pokreće prijemnik s njegovim watchdogom |
| `./start-all.sh` | pokreće svaki prijemnik iz `receivers.toml` |
| `INSTANCE=vhf ./start-rtl.sh` | pokreće dodatni prijemnik postavljen u `instances/vhf/` |
| `./stop-websdr.sh` | zaustavlja svaki prijemnik (`./stop-websdr.sh vhf` samo taj) |
| `RADE_ENABLED=0 ./start-rx888mk2.sh` | pokreće bez RADE pomoćnika (`DRM_ENABLED=0` bez DRM-a) |
| `tail -f logwebsdr.txt` | prati dnevnik prijemnika |
| `./recompile.sh --both` | ponovno gradi poslužitelj i stranicu (`--backend`, `--frontend`) |

### Ažuriranje

| Naredba | Što radi |
|---|---|
| `bash update.sh` | javlja što bi se promijenilo, zatim pita |
| `./update.sh --check` | samo izvještaj (izlaz 10 = čeka ažuriranje) |
| `./update.sh --apply --yes` | ažurira bez pitanja; vaše uređene datoteke se zadržavaju |
| `./update.sh --restore LAST` | vraća inačicu prije posljednjeg ažuriranja |
| `./update.sh --from FILE` | ažurira iz preuzetog `.zip`/`.tar.gz` ili mape |
| `./update_rade.sh` | ažurira RADE V2 dekoder (`--revert` vraća prethodni) |

### Administratorska ploča i zaštita

| Naredba | Što radi |
|---|---|
| `./setup_admin.sh` | postavlja administratorsku ploču |
| `./setup_admin.sh --sudoers` | dopušta ploči ponovno pokretanje servisa stanice (jednom, prije ažuriranja s ploče) |
| `sudo systemctl restart phantomsdr-admin phantomsdr-proxy` | ponovno pokreće ploču i proxy; prijemnici nastavljaju raditi |
| `sudo journalctl -u phantomsdr-admin -f` | prati dnevnik ploče |
| `python3 thermal_guard.py --once` | prikazuje što toplinska zaštita mjeri i njezine pragove |
| `./setup-firewall.sh` | neobavezna zaštita od navale u jezgri (nftables) |
| `./waterfall.sh` | mijenja zadanu najnižu razinu vodopada |
| `./smeter_theme.sh` | bira zadani izgled S-metra |

Potpuno poglavlje: [Dodatak](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/Appendix.md)

## 16. Gdje pročitati više

Potpuna dokumentacija je na GitHubu, na sedam jezika: <https://github.com/sv1btl/PhantomSDR-Plus/tree/main/docs>

| Poglavlje | Tema |
|---|---|
| [Upute za instalaciju](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/INSTALLATION.md) | zahtjevi, instalacijski programi, postavke, prijemnici, ažuriranje, rješavanje problema |
| [Administratorska ploča](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/ADMIN_PANEL_SETUP.md) | svaka stranica ploče |
| [Korisnički vodič](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/USER_GUIDE.md) | svaka kontrola stranice prijemnika |
| [Dekoderi](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/DECODERS.md) | svaki dekoder, njegove frekvencije i postavke |
| [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RADE_README.md) | FreeDV RADE V1 i V2 |
| [Više prijemnika](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/MULTI_RECEIVER.md), [Dva računala](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/TWO_COMPUTERS.md), [HTTPS](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/HTTPS.md) | veće stanice i siguran pristup |
| [Prijem u diverzitetu](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RECEIVE_DIVERSITY.md), [Upravljanje primopredajnikom](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RIG_CONTROL.md), [Emulacija KiwiSDR](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/Aether_config.md) | slušanje s dva prijemnika, s vlastitim uređajem, s KiwiSDR softverom |
| [Ograničenja veza](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/CONNECTION_LIMITS.md), [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/THERMAL_GUARD.md), [Poslužitelj statistike](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_hr.md) | zaštita i praćenje stanice |
| [Dodatak](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/Appendix.md) | svaka naredba u jednoj tablici |
