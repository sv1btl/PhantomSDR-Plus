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

Potpuno poglavlje: [Dva računala, jedna adresa](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/TWO_COMPUTERS.md)

### https://

S https:// preglednik prikazuje lokot, a stranica dobiva bolji put zvuka (AudioWorklet preglednika treba sigurnu stranicu). Trebaju vam DNS ime i portovi 443 i 80 proslijeđeni na stanicu, uz 9000. Odaberite https u pitanjima o stanici, ili na stanici koja već radi:

```bash
bash setup-https.sh
bash setup-https.sh --status
```

Instalira Caddy, koji dobiva besplatni Let's Encrypt certifikat i sam ga obnavlja, i predaje posjetitelje `proxy.py`-u na portu 9014. Http adresa i dalje radi za websdr.org, Kiwi klijente i partnere koji imaju samo http. Stanica koja već ima vlastiti reverse proxy (nginx, Nginx Proxy Manager, Apache, Traefik) umjesto toga dobiva vodič s `bash configure-station.sh --proxy-guide`: proslijedite cijelu stranicu na `http://<ovo računalo>:9014/`.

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

### Tipkovnica i čitači zaslona

Stranica radi s NVDA, JAWS, Narrator, VoiceOver, TalkBack, Orca i ChromeVox; svaka kontrola ima izgovoreno ime, a skočni prozori preuzimaju i vraćaju fokus. Prečaci koji rade svugdje: **Alt + Shift + F** izgovara frekvenciju, vrstu rada i širinu pojasa; **Alt + Shift + S** jačinu signala, SNR i vrh; **Alt + Shift + R** naglas čita tekst dekodera; **Alt + Shift + C** čita nove poruke razgovora; **Alt + Ctrl** otvara brojčanu tipkovnicu; **Alt + Shift + D** otvara odspajanje i tajmer za spavanje; **Alt + Shift + H** izgovara prečace. Tipke **l**, **u**, **a**, **q** i **f** mijenjaju vrstu rada.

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

### DRM

**DRM** (Digital Radio Mondiale) je digitalno emitiranje na kratkim i srednjim valovima. Dekodira se na poslužitelju stanice, pa svira u svakom pregledniku, uključujući xHE-AAC.

1. Pritisnite **DRM**. Vrsta rada pokazuje DRM, a propusni pojas pokriva cijeli kanal od 10 kHz.
2. Odaberite emitiranje u izborniku i kliknite **⇒ Tune**, ili sami ugodite središte DRM kanala.
3. Pratite lampice: čim **Audio** postane zelen, čuje se zvuk.

Izbornik prikazuje raspored DRM Reception Projecta, osvježavan svaki sat, s emitiranjima usmjerenima prema ovoj stanici na vrhu. Ploča prikazuje lampice sinkronizacije (Signal, Time, Frame, FAC, SDC, Audio), **WMER** (od oko 10 dB zvuk se dekodira), MER, SNR, način otpornosti, širinu pojasa, QAM, zaštitu i kodek, te ime, jezik i tekstnu poruku postaje. Dok je DRM uključen, vlastiti zvuk prijemnika je utišan. Sysop gradi dekoder s `./setup-drm.sh` i na Dashboardu postavlja koliko DRM slušatelja može dekodirati istodobno (1–20).

Potpuno poglavlje: [Dekoderi](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/DECODERS.md)

## 12. Prijem u diverzitetu, KiwiSDR softver, upravljanje primopredajnikom

### Prijem u diverzitetu

Spojite svoj prijemnik s drugim prijemnikom negdje drugdje i slušajte onaj koji u tom trenutku ima bolji signal. Kad jedna lokacija upadne u feding, druga obično nije. To je odabir, s kratkim pretapanjem pri svakoj promjeni, a glasnoća glasa se izjednačava da promjena ne skače.

1. Otvorite ploču **Receive Diversity** ispod prozora dekodera.
2. Odaberite vrstu drugog prijemnika: **PhantomSDR+** (`host:9000`), **KiwiSDR** (`host:8073`), **UberSDR** (njegov uobičajeni web port) ili **WebSDR** (`host:8901`).
3. Upišite njegovu adresu, ili odaberite spremljenu, i pritisnite **Start**.
4. Ugađajte svoj prijemnik kao i inače; drugi slijedi frekvenciju, vrstu rada i propusni pojas.

Sve radi u pregledniku slušatelja; samo WebSDR kao partner treba WebSDR relej stanice. Slušate jednu do tri sekunde iza stvarnog vremena, a dekoderi i dalje koriste lokalni prijemnik. Ono što dobivate je kontinuitet na putu s fedingom, i često manje lokalnog šuma, ne jači signal.

Potpuno poglavlje: [Prijem u diverzitetu](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/RECEIVE_DIVERSITY.md)

### KiwiSDR softver

S `[kiwi_emulation] enabled = true` u postavkama prijemnika, softver pisan za KiwiSDR (AetherSDR, kiwiclient, kiwirecorder i drugi) spaja se izravno na stanicu, na istom portu, sa stvarnim ugađanjem, vodopadom, S-metrom i IQ-om. Isključeno je dok ga ne uključite.

Potpuno poglavlje: [Emulacija KiwiSDR klijenta](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/hr/Aether_config.md)

### Upravljanje primopredajnikom

Držite svoj primopredajnik i prijemnik na istoj frekvenciji, vrsti rada i širini filtra: okrenite kotač uređaja i vodopad slijedi; kliknite na signal i uređaj se ugađa ondje; prijemnik se može utišati dok emitirate. Pomiče samo vašu vlastitu sesiju slušanja. Tri načina:

- **Desktop PhantomSDR+**, desktop aplikacija za Linux i Windows, s izbornikom **Rig**: ugrađena podrška za uređaje Icom, Yaesu, Kenwood, Elecraft, FlexRadio i QRP Labs, više od 300 uređaja preko Hamliba, rigctld-a ili flrig-a, i Icom LAN/WiFi. Inačica 7.0 upravlja i s 24 starija uređaja Icom, Kenwood i Yaesu preko CI-V ili CAT kabela, i prikazuje vodopad i S-metar samog uređaja gdje ih šalje.
- Gumb **TCI-CAT** na stranici prijemnika: **TCI** za ExpertSDR, AetherSDR, Thetis ili bilo koji Hamlib uređaj preko priloženog mosta, ili **Direct USB** izravno na uređaj preko njegova USB kabela (Chrome, Edge, Opera ili Firefox 151+, na https:// stranici), s **CAT Sync**, **Split** i **Mute on TX**.
- **CATsync Tool**, zaseban program za Windows koji sinkronizira frekvenciju i vrstu rada.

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
