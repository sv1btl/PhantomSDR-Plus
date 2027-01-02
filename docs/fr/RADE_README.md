# Voix numérique RADE v1 pour PhantomSDR-Plus

> **Port 9012.** Sur une station installée avec `install.sh`, le sidecar n'écoute qu'à l'intérieur de l'ordinateur, sur `PORT_RADE` (9012), et la page l'atteint en `/rade` sur le port public 9000 via `proxy.py` ; il n'y a donc rien à ouvrir sur le routeur.

**RADE** (Radio AutoencoDEr) est le mode phare de voix numérique HF de FreeDV. Il utilise un hybride apprentissage automatique / DSP (le vocodeur neuronal FARGAN) pour offrir une parole de haute qualité en HF avec des SNR descendant jusqu'à −2 dB, dans seulement 1500 Hz de largeur de bande RF — plus étroit qu'un signal BLU.

Ce document couvre l'intégration complète de la réception RADE v1 dans PhantomSDR-Plus, mise en œuvre sous la forme d'un sidecar Python (`rade_helper.py`) qui relie le navigateur à la chaîne de décodage `radae_rxe.py` + `lpcnet_demo`.

Il décode aussi **RADE V2**, la nouvelle forme d'onde de FreeDV 3.0, avec le bouton **RADE2** — voir [RADE V2 — RADE2](#rade-v2--rade2).

## L'installation — la voie courte

```bash
cd ~/PhantomSDR-Plus
./install_rade.sh
```

C'est toute l'installation. Le script installe les paquets système avec le gestionnaire de paquets présent sur la machine (apt, pacman, dnf ou zypper), se rabat sur pip pour ce qu'une distribution ne fournit pas, met à jour `websockets` si la version de la distribution est antérieure à la 11.0 exigée par le sidecar, clone et compile radae, vérifie les poids du modèle, reconstruit le frontend et démarre le sidecar. Sous Ubuntu 22.04, il passe la main à `install_rade_ubuntu22.sh`. `./install.sh` propose de l'exécuter dans le cadre de l'installation normale : sur une machine neuve, RADE est donc déjà là. Il compile aussi rade_c de FreeDV pour RADE V2 ; si cette étape échoue, RADE V1 est installé quand même.

**Ce document explique comment fonctionne RADE et comment l'utiliser.** L'installation est toujours faite par `./install_rade.sh` (ou par `./install.sh`, qui la propose).

---

## Table des matières

1. [L'installation — la voie courte](#linstallation--la-voie-courte)
2. [Fonctionnement](#fonctionnement)
3. [Vue d'ensemble de l'architecture](#vue-densemble-de-larchitecture)
4. [RADEL contre RADEU](#radel-contre-radeu)
   - [RADE V2 — RADE2](#rade-v2--rade2)
5. [Prérequis](#prérequis)
6. [Contrôle du sidecar](#contrôle-du-sidecar)
7. [Le port 9012](#le-port-9012)
8. [Utiliser RADE dans le navigateur](#utiliser-rade-dans-le-navigateur)
   - [FreeDV Reporter, réception seule](#freedv-reporter-réception-seule)
   - [NORA V2](#nora-v2)
   - [Mondrian](#mondrian)
   - [PACE V1](#pace-v1)
   - [AUTO](#auto)
9. [Vérification et débogage](#vérification-et-débogage)
10. [Variables d'environnement](#variables-denvironnement)
11. [Dépannage](#dépannage)
12. [Mettre RADE v1 à jour](#mettre-rade-v1-à-jour)

---

## Fonctionnement

RADE v1 ne peut pas s'exécuter dans le navigateur — il exige PyTorch et le vocodeur neuronal FARGAN, trop volumineux pour WASM. La solution est un processus sidecar Python (`rade_helper.py`) qui s'exécute sur le même serveur que PhantomSDR-Plus.

> **Important :** `freedv_rx` du dépôt codec2 ne prend **pas** en charge RADEV1. La chaîne de décodage RADE réside entièrement dans le dépôt distinct `radae` de David Rowe (VK5DGR). N'essayez pas d'utiliser `freedv_rx` de codec2 pour RADE.

Lorsque vous sélectionnez RADE dans le navigateur :

1. Le frontend règle la démodulation sous-jacente sur USB ou LSB — le serveur C++ démodule le signal BLU normalement.
2. Le PCM démodulé brut est prélevé dans `audio.js` **avant** toute coupure ou porte de squelch — `radae_rxe.py` a besoin d'une entrée continue pour maintenir la synchronisation de trame.
3. Chaque bloc PCM est complété par des zéros pour passer de f32 réel à f32 complexe (réel + 0.0 imaginaire) — c'est ce que `radae_rxe.py` attend sur son entrée standard.
4. Le sidecar transmet ces échantillons à `radae_rxe.py`, qui produit des paramètres de vocodeur.
5. `lpcnet_demo -fargan-synthesis` convertit ces paramètres en parole s16 à 16000 Hz.
6. Le sidecar convertit s16 → f32 et renvoie le résultat au navigateur sous forme de trames WebSocket binaires.
7. Le navigateur restitue la parole décodée via l'API Web Audio à 16000 Hz.

Le serveur C++ (`spectrumserver.cpp`) n'est absolument pas modifié.

---

## Vue d'ensemble de l'architecture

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

## RADEL contre RADEU

RADE v1 est toujours transmis en BLU. FreeDV exploite RADE **en USB sur toutes les bandes** ; RADEU est donc aussi le choix par défaut ici, RADEL restant pour une station qui émet encore en LSB. En USB, le même canal se trouve 3 kHz plus bas sur le cadran qu'en LSB (7177 kHz LSB = 7174 kHz USB) ; les marqueurs FreeDV de la cascade utilisent les fréquences USB.

| Mode  | Bande latérale | À utiliser sur les bandes                |
|-------|----------------|------------------------------------------|
| RADEU | USB            | toutes les bandes — par défaut          |
| RADEL | LSB            | seulement pour une station encore en LSB |

---

## RADE V2 — RADE2

**RADE V2** est la nouvelle forme d'onde de FreeDV 3.0 : environ 800 Hz de large au lieu de 1500 Hz, sans symboles pilotes, et environ 3 dB plus sensible à faible SNR. C'est un mode FreeDV stable. PhantomSDR-Plus la décode à côté de RADE V1 :

| Bouton | Version | Bande latérale | Filtre |
|---|---|---|---|
| **RADE2** | RADE V2 | USB sur toutes les bandes | 1040–1930 Hz |
| **RADE1** (RADEU / RADEL) | RADE V1 | USB / LSB | 700–2200 Hz |

V2 est décodée sur le serveur par le portage en C de FreeDV, **rade_c** (`rade_rx_iq --v2` et son propre `lpcnet_demo`), compilé dans son propre dossier `~/rade_c`, de sorte que l'installation V1 dans `~/radae` n'est jamais touchée. `./install_rade.sh` le télécharge et le compile (étape « rade_c (RADE V2) ») ; si cette étape échoue, il se contente d'avertir et RADE V1 est installé quand même. `rade_helper.py` utilise rade_c dès la connexion RADE2 suivante — aucun redémarrage n'est nécessaire — et sans lui RADE2 indique à l'auditeur « RADE V2 is not installed on this station yet ». Un décodage V2 coûte environ 1 % d'un cœur de CPU par auditeur (V1 : environ 70–80 %).

**À l'antenne**

- Accordez à environ **±30 Hz** de la fréquence de la station. À une porteuse près (environ 30–90 Hz), V2 ne s'accroche pas ; le panneau indique *V2 signal ~62 Hz off — tune up* (ou *down*) avec un bouton **▲ Tune up 62 Hz** / **▼ Tune down 62 Hz** qui déplace le cadran, et /mobile affiche la même chose sur sa ligne d'état RADE. L'indication n'apparaît que lorsque le décodeur la signale de façon stable pendant environ 2 secondes — jamais pour RADE V1 ni sur une voix ordinaire. Elle demande rade_c du 17 novembre 2026 ou plus récent.
- Chaque passage commence avec **2–3 s de retard** : pendant que V2 se verrouille il garde le signal, puis joue le début du passage.
- En dessous d'environ **−2 dB de SNR**, le son de V2 est coupé et le panneau affiche « Searching for signal… » — sauf si les 2 dernières secondes ressemblent à du vrai V2 (le décodeur voit son signal la plupart du temps et son estimation de fréquence reste stable) ; il joue alors jusqu'à environ **−6 dB**. Sur les fréquences de phonie LSB chargées écoutées en USB (40 m), V2 peut se verrouiller sur des voix ordinaires et jouer un son inintelligible ; celles-ci ne paraissent jamais stables et restent donc coupées. `RADE_V2_MIN_SNR` et `RADE_V2_WEAK_SNR` règlent les deux seuils.
- Entre les passages, le panneau revient à « Searching for signal… ».

**Pour mettre le décodeur à jour**, lancez `./update_rade.sh` — ou appuyez sur **⬆ SOFTWARE UPDATE… → Update…** dans le Dashboard du panneau d'administration — et les nouvelles connexions RADE2 utilisent alors la nouvelle version. Il récupère et compile le dernier rade_c de FreeDV, conserve le décodeur qui fonctionnait (et le remet si le nouveau ne compile pas) et recompile la page web ; le serveur n'est pas recompilé et aucun récepteur n'est redémarré. `./update_rade.sh --revert` (ou **⬆ SOFTWARE UPDATE… → Go Back…**) revient au décodeur que la dernière mise à jour a remplacé. La même mise à jour apporte dès maintenant les corrections de rade_c : la mise à jour du 17 novembre 2026 a ajouté l'indication d'accord et empêche V2 de s'accrocher à une station décalée d'une porteuse. `install_rade.sh` et `update_rade.sh` intègrent aussi au décodeur le propre code d'indicatifs de FreeDV (`rade_c-patches/rade-v2-text.patch`), pour que le panneau RADE et FreeDV Reporter affichent les indicatifs des stations V2. Le correctif est retiré avant la mise à jour du code de FreeDV et remis avant la compilation ; si un rade_c plus récent ne lui correspond plus, le décodeur est compilé sans lui et V2 décode toujours, sans indicatifs.

---

## Prérequis

| Élément requis | Version | Remarques |
|---|---|---|
| PhantomSDR-Plus | quelconque | avec le frontend Vite/Svelte |
| Linux | Ubuntu 24.04+ / Debian Bookworm+ | testé |
| Python | 3.8+ | pour `rade_helper.py` et `radae_rxe.py` |
| dépôt radae | dernier master | fournit `radae_rxe.py` et `lpcnet_demo` |
| cmake | 3.10+ | pour compiler `lpcnet_demo` depuis radae |
| PyTorch | 2.0+ | requis par `radae_rxe.py` |
| Node.js | 16+ | pour `npm run build` |
| websockets (Python) | 10–16+ | `pip3 install websockets` — toutes versions prises en charge |
| matplotlib | quelconque | requis par `radae_rxe.py` à l'importation |
| numpy | 1.23+ | requis ; permet aussi le rééchantillonnage |
| scipy | quelconque | facultatif, permet un rééchantillonnage précis |

---

## Contrôle du sidecar

**Vous n'avez normalement pas besoin d'un script de contrôle distinct pour RADE.** Les lanceurs du récepteur (`start-rx888mk2.sh`, `start-airspyhf.sh`, `start-rtl.sh`, `start-rsp1a.sh`, `start-fobos-hf.sh`, `start-fobos.sh`, `start-hackrf.sh`) démarrent eux-mêmes le sidecar dès que le serveur est confirmé en marche, le relancent s'il s'arrête et signalent son état dans leur résumé de fin — `✔ RADE sidecar running`, ou une note `·` expliquant pourquoi il n'a pas été activé (non installé, `RADE_ENABLED=0`, ou pas de `python3`). `./stop-websdr.sh` l'arrête en même temps que le serveur. Pour faire tourner le serveur sans RADE, démarrez-le avec `RADE_ENABLED=0`.

`rade.sh` reste fourni pour un usage autonome — faire tourner le sidecar sans le lanceur PhantomSDR-Plus, ou le tester seul :

```bash
chmod +x ~/PhantomSDR-Plus/rade.sh
cd ~/PhantomSDR-Plus
./rade.sh start      # start sidecar with self-restarting watchdog
./rade.sh stop       # stop sidecar + watchdog + all lpcnet_demo children
./rade.sh restart    # stop then start cleanly
./rade.sh status     # show running / stopped + process info
```

L'activité du sidecar est journalisée dans `~/PhantomSDR-Plus/rade.log` :

```bash
tail -f ~/PhantomSDR-Plus/rade.log
```

> **Ne mélangez pas les deux pendant que le serveur tourne.** Si le chien de garde d'un lanceur est actif, il ramène le sidecar en cinq secondes environ, si bien que `./rade.sh stop` semble avoir échoué. Pour arrêter RADE alors que le serveur tourne, démarrez le serveur avec `RADE_ENABLED=0`, ou arrêtez tout avec `./stop-websdr.sh`.

> Si vous lancez `rade.sh` de façon autonome, **utilisez toujours `./rade.sh stop`** — un simple `pkill -f rade_helper.py` ne bat pas son propre chien de garde, qui relance le processus en 3 secondes.

---

## Le port 9012

Le sidecar écoute sur le port TCP **9012**, à l'intérieur de l'ordinateur seulement. Le navigateur l'atteint via `proxy.py` en `/rade` sur le port public 9000 ; aucun autre port n'est donc à ouvrir sur le routeur ni dans un pare-feu.

```bash
# Is the sidecar listening?
ss -tlnp | grep 9012
```

---

## Utiliser RADE dans le navigateur

1. Ouvrez votre interface web PhantomSDR-Plus
2. Trouvez les stations actives sur **[qso.freedv.org](https://qso.freedv.org)**
3. Accordez-vous sur la fréquence affichée de la station
4. Dans **Decoder Options**, sélectionnez :
   - **RADE v2 · RADE2** pour RADE V2, USB sur toutes les bandes
   - **RADE v1 — RADEU (USB)** sur toutes les bandes (le choix habituel)
   - **RADE v1 — RADEL (LSB)** seulement pour une station qui émet encore en LSB
5. Cliquez sur **Decoder: ON**

### Le bouton RADE1 (une pression)

Les étapes 4 et 5 peuvent être remplacées par une seule pression. Le bouton **RADE1** le fait pour les deux bandes latérales : la première pression lance RADE V1 en USB (le bouton affiche *RADE1 U*), la deuxième le passe en LSB (*RADE1 L*), la troisième l'arrête. Il est disponible à trois endroits :

- à côté du titre **Mode** du panneau principal ;
- dans la fenêtre **Modes** ;
- dans la fenêtre **Bands**.

Une pression sélectionne le décodeur, met le décodeur sur ON, ferme la fenêtre depuis laquelle vous avez appuyé et amène le panneau RADE à l'écran. Le bouton devient bleu tant que RADE tourne. **Appuyez de nouveau sur le même bouton pour arrêter RADE** — le panneau se ferme, et le mode ainsi que la bande passante reviennent à leur valeur par défaut comme décrit plus bas. Les boutons, le menu déroulant **Decoder Options** et le bouton ON/OFF partagent le même état.

Un bouton **RADE2** se trouve avant RADE1 aux trois mêmes endroits (et un bouton RADE2 sur `/mobile`) ; il lance RADE V2 en USB — voir [RADE V2 — RADE2](#rade-v2--rade2).

Choisir un autre mode pendant que RADE tourne — un bouton de mode (LSB, USB, AM, FM, CW …), la fenêtre Modes ou les touches **l**, **u**, **a**, **q** et **f** — arrête RADE, comme un nouvel appui sur son bouton, et le récepteur passe au mode choisi. Un autre bouton RADE passe toujours d'un décodeur RADE à l'autre, et les changements de mode que la page fait d'elle-même (le plan de bande pendant l'accord, un lien) laissent RADE tourner.

### FreeDV Reporter

**📡 FreeDV Reporter** dans le panneau RADE ouvre une liste en direct des stations FreeDV de la bande où vous êtes accordé (depuis qso.freedv.org) : indicatif, locator, fréquence, si elles émettent, leur mode — **RADEV1** ou **RADEV2** — et qui elles ont entendu en dernier. Un petit **USB** ou **LSB** après la fréquence est la bande latérale que le FreeDV de la station annonce lui-même ; seules les versions récentes de FreeDV avec commande de l'émetteur l'envoient.

Cliquez sur la fréquence d'une station pour vous y accorder. RADE en marche, le décodeur suit la station : une station **RADEV2** lance **RADE2** ; une station **RADEV1** lance **RADE1** sur la bande latérale qu'elle annonce ou, si elle n'en annonce aucune, en USB. Une station qui n'a pas encore émis laisse RADE2 en marche s'il l'est.

### Indicatifs entendus

FreeDV envoie l'indicatif de l'opérateur à chaque passage : RADE V1 à la fin du passage, RADE V2 toutes les quelques secondes pendant celui-ci. Le décodeur le lit, et le panneau RADE affiche les cinq derniers sous sa ligne d'état sous la forme **Heard VK5KVA · 12 dB · 19:21 UTC**, le plus récent en premier. Un indicatif n'apparaît que s'il est décodé sans erreur : sur un signal faible ou avec du fading, certains passages n'en apportent aucun. Les indicatifs de RADE V2 demandent que le décodeur V2 de la station soit compilé avec le code d'indicatifs de FreeDV (voir [RADE V2](#rade-v2--rade2)).

### États de l'indicateur du panneau

| Indicateur | Signification |
|---|---|
| 🔴 Rouge — « Connecting to sidecar… » | Port 9012 injoignable ou sidecar arrêté |
| 🟡 Jaune — « Searching for signal… » | Sidecar connecté, aucune trame RADE encore détectée |
| 🟡 Jaune — « V2 signal ~62 Hz off — tune up / down » | RADE V2 seulement : une station V2 décalée d'une porteuse ; le bouton **▲ / ▼ 62 Hz** corrige l'accord |
| 🟢 Vert — « Synced · SNR x.x dB » | Décodage en cours — la parole est audible |

### Quand vous désactivez le décodeur

Le mode et la bande passante reviennent automatiquement à la valeur par défaut correcte pour la fréquence courante, telle que définie dans `bands-config.js` — comme pour FAX, NAVTEX, FSK.

---

## FreeDV Reporter, réception seule

La station peut s'inscrire sur [FreeDV Reporter](https://qso.freedv.org) comme station en **réception seule**, pour que les opérateurs FreeDV voient qu'ils y sont entendus :

- **Une ligne par fréquence.** Chaque fréquence où des auditeurs utilisent un décodeur RADE a sa propre ligne, sous l'indicatif et le locator de la station ; des auditeurs à moins de 300 Hz les uns des autres partagent une ligne. Au plus **4 lignes** : quand davantage de fréquences sont utilisées, ce sont celles qui ont le plus d'auditeurs qui sont inscrites.
- Une ligne apparaît quand un auditeur est resté **10 secondes** sur une fréquence, et disparaît **30 secondes** après le départ de son dernier auditeur ou quand celui-ci change de fréquence.
- Chaque ligne indique ce qu'entendent ses décodeurs : le mode (**RADEV1** ou **RADEV2**), le SNR et les indicatifs lus dans les passages (voir [Indicatifs entendus](#indicatifs-entendus)). Son message est *PhantomSDR-Plus WebSDR, receive only* et son logiciel *PhantomSDR-Plus* avec la version.
- Rien n'est transmis sur les auditeurs : ni adresses, ni noms, ni nombre.
- Dans la liste **FreeDV Reporter** de la fenêtre RADE, les lignes de cette station sont surlignées en bleu clair avec l'étiquette *this receiver* à côté de l'indicatif (les lecteurs d'écran disent aussi *this receiver*) et viennent en premier, avant les stations qui émettent. Une radio du sysop sous le même indicatif n'est pas marquée.

**L'activer.** Il est **désactivé** par défaut. Dans le **Dashboard** du panneau d'administration, carte **SYSTEM HEALTH**, cochez **FreeDV Reporter, receive only** sous les lignes RADE ; la ligne en dessous indique alors *on as SV1ABC KM17VX - listed while listeners decode RADE* ou les fréquences inscrites. Décocher la case retire toutes les lignes en quelques secondes. Le réglage est conservé dans `admin_config.json` (`"freedv_reporter": true`).

**Ce dont il a besoin :**

- `siteCallsign` (ou un indicatif dans `siteSysop`) et `siteGridSquare` dans `frontend/site_information.json` ; le locator est envoyé sur 6 caractères.
- Le sidecar RADE (`rade_helper.py`, voir [Contrôle du sidecar](#contrôle-du-sidecar)) : il tient les connexions vers qso.freedv.org, la station a donc besoin d'un accès https sortant.
- Pour les indicatifs de RADE V2, le décodeur V2 compilé avec le correctif d'indicatifs : `./update_rade.sh` (ou **⬆ SOFTWARE UPDATE… → Update…**) l'ajoute. Les indicatifs de RADE V1 ne demandent rien de plus.

Quand une ligne s'ouvre, `rade.log` écrit `[FreeDV Reporter] listed as SV1ABC, receive only, on 14.2360 MHz`.

---

## NORA V2

**NORA V2** est une voix numérique neuronale de Pieter Ibelings, N4IP ([github.com/ibelinp/nora-vocoder](https://github.com/ibelinp/nora-vocoder), licence MIT). Elle transporte la parole en moins de 1 kHz en USB, entre environ 1,1 et 1,9 kHz au-dessus de l'affichage, et continue à décoder sur des signaux faibles. Contrairement à RADE, elle est décodée **dans le navigateur de l'auditeur** : la page charge le décodeur de l'auteur, compilé pour le web, avec ses poids (environ 7 Mo, chargés une fois puis gardés par le navigateur). La station n'a rien à installer pour elle, et elle décode sans le sidecar RADE.

- **La lancer.** Appuyez sur **NORA**, le troisième des six boutons à côté du titre **Mode** (après **PACE**, avant **MOND**, **RADE2** et **RADE1**, aussi dans la fenêtre surgissante **Modes**), ou choisissez **Nora v2** dans la liste **Decoder**, après DRM. Sur `/mobile` c'est la puce **NORA**. Un autre des cinq boutons passe directement à ce décodeur ; tout autre mode arrête NORA.
- **Accord.** Accordez-vous sur la fréquence de la station (sur 40 m, 7,177 MHz). Le décodeur trouve une station jusqu'à environ 150 Hz d'écart.
- **Le panneau** affiche *Decoder OK* quand le décodeur est chargé et *Frame Sync* tant qu'il entend un signal NORA, avec le rapport signal/bruit, l'écart de fréquence et les indicatifs entendus (les cinq derniers, avec locator, SNR et heure UTC). Les lecteurs d'écran disent quand un signal est trouvé ou perdu et lisent chaque indicatif.
- **Son.** Tant que NORA fonctionne, le seul son est la parole décodée : le son propre du récepteur est coupé, comme avec RADE. De l'antenne à l'oreille, NORA ajoute environ 0,6 s.
- **Son sans perte.** Chaque décodeur de voix numérique (RADE V1, RADE V2, NORA V2, Mondrian et PACE V1) reçoit du FLAC sans perte, jamais de l'Opus. Tant qu'un décodeur tourne, la page indique au serveur qu'elle ne prend pas l'Opus, et le serveur garde cet auditeur en FLAC, même sur une station dont `audio_compression` vaut `"opus"` ; le C-QUAM ne peut pas le passer en Opus entre-temps. Quand le décodeur s'arrête, l'auditeur revient au réglage de la station. Rien à régler.

### NORA Map

**NORA Map** dans le panneau NORA ouvre une liste en direct des stations de la [carte NORA](https://hamdv.rfcake.com) (hamdv.rfcake.com, tenue par l'auteur de NORA) sur la bande écoutée : indicatif, locator, fréquence, s'ils émettent, leur mode et qui ils ont entendu en dernier. **RADE too**, cochée par défaut, ajoute les stations RADE de la carte. Cliquez sur la fréquence d'une station pour vous y accorder : une station NORA garde NORA, une station RADE lance son décodeur RADE. **open in tab** ouvre la carte elle-même. Le proxy de la station récupère la liste pour tous les auditeurs ensemble, toutes les 10 secondes (`/nora-map.json`).

### Carte NORA, réception seule

Comme sur FreeDV Reporter (voir [FreeDV Reporter, réception seule](#freedv-reporter-réception-seule)), la station peut figurer sur la carte NORA comme station de **réception seule** : une ligne pour chaque fréquence où des auditeurs font tourner NORA V2 (les auditeurs à moins de 300 Hz partagent une ligne, au plus 4 lignes), avec le mode **NORAV2**, le rapport signal/bruit et les indicatifs entendus. Une ligne apparaît quand un auditeur est resté 10 secondes sur une fréquence et disparaît 30 secondes après le départ du dernier. Rien n'est signalé sur les auditeurs. Dans la liste **NORA Map**, les lignes de la station elle-même sont mises en évidence avec l'étiquette *this receiver* et viennent en premier, et le panneau NORA indique à l'auditeur que ce qu'entend le décodeur est affiché sur la carte.

**L'activer.** C'est **désactivé** par défaut et séparé de FreeDV Reporter : NORA n'est jamais envoyé à FreeDV Reporter, et cocher FreeDV Reporter ne place pas la station sur la carte NORA. Dans le **Dashboard** du panneau d'administration, sous **SYSTEM HEALTH**, cochez **NORA map (hamdv.rfcake.com), receive only** ; la ligne en dessous indique *on as SV1ABC KM17VX - listed while listeners decode NORA V2*, ou quelles fréquences figurent. Le réglage est gardé dans `admin_config.json` (`"nora_reporter": true`).

**Ce qu'il faut :** `siteCallsign` et `siteGridSquare`, comme pour FreeDV Reporter, et le sidecar RADE en marche. Le navigateur dit au sidecar ce qu'entend son décodeur, et le sidecar ne signale que les auditeurs que la liste d'auditeurs de la station montre sur NORA V2. Un auditeur dont NORA tournait déjà au moment de l'activation appuie de nouveau sur **NORA**. Quand une ligne s'ouvre, `rade.log` écrit `[NORA map] listed as SV1ABC, receive only, on 7.1770 MHz`.

---

## Mondrian

**Mondrian** est le mode de voix numérique neuronale le plus large du même auteur, Pieter Ibelings, N4IP ([github.com/ibelinp/mondrian-vocoder](https://github.com/ibelinp/mondrian-vocoder), licence MIT) : un signal de 2,3 kHz en USB, de 350 à 2650 Hz au-dessus de l'affichage, qui sonne mieux que NORA quand il y a de la place et un bon signal. Comme NORA V2, il est décodé **dans le navigateur de l'auditeur**, avec les poids **Mondrian Lite** de l'auteur (3,2 Mo, chargés une fois puis gardés par le navigateur). Lite reçoit le même signal que Mondrian complet, des stations complètes comme Lite, avec un quart du calcul, et suit donc sur des ordinateurs et téléphones ordinaires ; les poids complets de 15 Mo n'allaient qu'environ trois fois plus vite que le temps réel sur un PC rapide. La station n'a rien à installer pour lui.

- **Le lancer.** Appuyez sur **MOND**, le quatrième des six boutons à côté du titre **Mode** (après **PACE** et **NORA**, aussi dans la fenêtre surgissante **Modes**), ou choisissez **Mondrian** dans la liste **Decoder**, après Nora v2. Sur `/mobile` c'est la puce **MOND**. Le mode sous la fréquence indique **MOND** (USB, 150–2850 Hz).
- **Accord.** Accordez-vous sur la fréquence de la station ; le décodeur trouve une station jusqu'à environ 200 Hz d'écart.
- **Le panneau** est la fenêtre de NORA, intitulée *Mondrian*, avec les mêmes voyants, rapport signal/bruit, écart et indicatifs entendus. Mondrian, NORA et RADE ne se décodent pas entre eux : les deux côtés doivent utiliser le même mode.
- **NORA Map et inscription sur la carte.** La liste **NORA Map** montre aussi les stations Mondrian, et un clic sur l'une lance Mondrian. Avec **NORA map (hamdv.rfcake.com), receive only** activé, la station figure aussi pour les auditeurs qui décodent Mondrian, avec le mode **MONDRIAN1**. Mondrian n'est jamais envoyé à FreeDV Reporter.
- **Porteuses et craquements (1er janvier 2027).** Le décodeur est la version de l'auteur du 1er janvier 2027 : il repère les porteuses fixes posées sur le signal (une station de radiodiffusion, quelqu'un qui accorde) et en retire jusqu'à quatre à la fois, et il limite les craquements d'électricité statique. Dans un essai avec deux porteuses fortes sur un signal Mondrian, l'ancien décodeur ne se calait qu'un cinquième à un tiers du temps et ne lisait aucun indicatif ; le nouveau a gardé toute la parole et l'indicatif. Le signal et les poids sont inchangés, donc anciennes et nouvelles stations fonctionnent ensemble.

---

## PACE V1

**PACE V1** est le plus récent mode de voix numérique neuronale du même auteur, Pieter Ibelings, N4IP ([github.com/ibelinp/pace-vocoder](https://github.com/ibelinp/pace-vocoder), licence MIT), conçu pour les signaux faibles : une seule porteuse large de 600 Hz seulement, de 1200 à 1800 Hz au-dessus du cadran en USB. Dans les essais de l'auteur, la plupart des mots passent encore à −8 dB, là où NORA V2 et RADE V2 en perdent beaucoup ; sur les signaux forts, NORA V2 sonne un peu mieux et a moins de retard. Comme NORA V2, il est décodé **dans le navigateur de l'auditeur**, avec les poids de l'auteur (6,9 Mo, chargés une fois puis gardés par le navigateur). La station n'a rien à installer pour lui.

- **Le lancer.** Appuyez sur **PACE**, le deuxième des six boutons à côté du titre **Mode** (après **AUTO**, avant **NORA**, aussi dans la fenêtre surgissante **Modes**), ou choisissez **PACE v1** dans la liste **Decoder**, avant Nora v2. Sur `/mobile` c'est la puce **PACE**. Le mode sous la fréquence indique **PACE** (USB, 1100–1900 Hz).
- **Accord.** Accordez-vous sur la fréquence de cadran de la station ; le décodeur trouve une station jusqu'à environ 50 Hz d'écart, accordez donc plus soigneusement que pour NORA.
- **Le panneau** est la fenêtre de NORA, intitulée *PACE V1*, avec les mêmes voyants, SNR, écart et indicatifs entendus (PACE envoie l'indicatif au début et à la fin de chaque passage et dans les pauses). L'auteur mesure environ 0,84 s de la bouche à l'oreille. PACE, NORA, Mondrian et RADE ne se décodent pas entre eux : les deux extrémités doivent utiliser le même mode.
- **NORA Map et l'inscription sur la carte.** La liste **NORA Map** montre aussi les stations PACE, et un clic sur l'une lance PACE. Avec **NORA map (hamdv.rfcake.com), receive only** activé, la station est aussi inscrite pour les auditeurs qui décodent PACE, avec le mode **PACEV1**. PACE n'est jamais envoyé à FreeDV Reporter.
- **Version 1.0.4 (1er janvier 2027).** Moins de coupures après du son perdu (une carte son ou un ordinateur occupé qui perd ou ajoute quelques millisecondes), dans les échos forts et quand un filtre de réception entame le signal. L'auteur demande un filtre de réception qui garde au moins 1100 à 1900 Hz ; le bouton **PACE** règle exactement cela, donc si vous rétrécissez la bande passante à la main, ne descendez pas en dessous. Le signal et les poids sont inchangés.

---

## AUTO

**AUTO** trouve pour vous le mode de voix numérique. C'est le premier des six boutons à côté du titre **Mode** (avant **PACE**, aussi dans la fenêtre surgissante **Modes**) ; sur `/mobile` c'est la puce **AUTO** avant **PACE**. Tant qu'il est actif, la page regarde les stations signalées près de la fréquence et lance elle-même le bon décodeur.

- **Où il regarde.** Dans la **NORA map** (hamdv.rfcake.com) et dans **FreeDV Reporter** ; `/mobile` n'utilise que la NORA map. Une station compte lorsqu'elle est signalée à moins de 300 Hz de la fréquence et que sa ligne de la carte a été mise à jour dans les 15 dernières minutes. AUTO regarde toutes les 10 secondes, et de nouveau juste après chaque changement d'accord.
- **Quelle station il suit.** D'abord une station qui émet maintenant, puis celle qui a émis le plus récemment, puis une radio réglée sur un mode (la ligne mise à jour en dernier l'emporte), puis ce qu'un auditeur décode là. La ligne « réception seule » de ce récepteur est ignorée. Quand les stations changent de mode, AUTO suit environ 10 à 15 secondes après que la carte a montré le changement.
- **Ce qu'il fait.** Il lance le décodeur de ce mode (PACE V1, NORA V2, Mondrian, RADE V2, ou RADE V1 sur la bande latérale que signale la station) avec son mode et sa bande passante, et s'accorde sur la fréquence que signale la station. Si vous accordez à la main à moins de 300 Hz de la station, AUTO ramène la fréquence sur elle environ une seconde après que vous avez cessé de tourner ; plus loin, il suit ce qui est signalé là.
- **Rien de signalé.** Le décodeur en marche est gardé et le bouton devient orange. Le récepteur passe en USB, la bande latérale de tous les modes de voix numérique (sous 10 MHz, la LSB habituelle de la bande laisserait une station USB hors du filtre).
- **Une station un peu décalée.** PACE, NORA V2 et Mondrian mesurent le décalage de la station. À partir de 20 Hz, AUTO déplace seulement le récepteur sur la station pour ce passage : l'accord et la fréquence affichée restent où ils sont, et le récepteur revient sur l'accord dès la fin du passage. Les décalages plus petits sont corrigés dans les décodeurs. Une station RADE V2 décalée d'une porteuse (environ 62 Hz), sur laquelle RADE V2 ne s'accroche pas, est reçue 62 Hz plus loin jusqu'à ce qu'il s'accroche et pour le reste de son passage. RADE V1, et RADE V2 une fois accroché, corrigent eux-mêmes leur décalage.
- **Les modes que cette page ne décode pas** (ESCHER, 700D) sont nommés dans l'info-bulle du bouton, et le décodeur reste tel qu'il est.
- **L'arrêter.** Appuyez de nouveau sur **AUTO** : le décodeur continue et, si AUTO avait mis l'USB, le mode propre de la bande revient. Appuyer vous-même sur un des boutons de voix arrête aussi AUTO.
- **Info-bulle et lecteurs d'écran.** L'info-bulle indique la station, où elle a été signalée et tout décalage de réception ; les lecteurs d'écran entendent chaque choix, chaque accord et chaque décalage, avec l'indicatif épelé.

---

## Vérification et débogage

### Le sidecar tourne-t-il ?

```bash
ps aux | grep rade_helper | grep -v grep
ss -tlnp | grep 9012
```

### Suivre l'activité en direct

```bash
tail -f ~/PhantomSDR-Plus/rade.log
```

Lorsqu'un navigateur se connecte :
```
[RADE] client connected: x.x.x.x:XXXXX
[RADE] x.x.x.x:XXXXX  sps=12000 sideband=LSB
[RADE] x.x.x.x:XXXXX spawning pipeline (torch_threads=1)
```

### Console du navigateur (F12)

```
[RADE] ▶ ENABLED LSB @ 12000 Hz → helper ws://localhost:9000/rade
```
Bon signe — le WebSocket est ouvert. La valeur en Hz correspond à l'`audioOutputSps` de votre serveur (typiquement 8000–12000 Hz).

```
[RADE] sidecar socket error
```
Le sidecar est injoignable — vérifiez qu'il tourne (`ss -tlnp | grep 9012`) et que `proxy.py` tourne.

---

## Variables d'environnement

| Variable | Défaut | Description |
|---|---|---|
| `RADE_HELPER_PORT` | `9012` | Port TCP sur lequel le sidecar écoute |
| `RADE_HELPER_HOST` | `0.0.0.0` | Adresse de liaison (`127.0.0.1` derrière un proxy) |
| `RADAE_DIR` | `~/radae` | Racine du dépôt radae |
| `RADE_MODEL` | `RADAE_DIR/model19_check3/checkpoints/checkpoint_epoch_100.pth` | Poids du modèle |
| `LPCNET_DEMO` | `RADAE_DIR/build/src/lpcnet_demo` | Binaire lpcnet_demo |
| `RADE_AUXDATA` | `1` | Mettre à `0` pour passer `--noauxdata` à `radae_rxe.py` |
| `RADE_TORCH_THREADS` | `1` | Threads PyTorch/OpenBLAS par instance de `radae_rxe.py` — limite l'usage CPU |
| `RADE_PIN_CORES` | `1` | Épingle chaque chaîne de décodage sur son propre jeu de cœurs ; `0` désactive l'épinglage |
| `RADE_CORES_PER_CLIENT` | `2` | Cœurs alloués par client lorsque l'épinglage est activé |
| `RADE_C_DIR` | `~/rade_c` | Racine de rade_c (RADE V2) |
| `RADE_C_RX` | `RADE_C_DIR/build/src/rade_rx_iq` (`radae_rx`) | Programme de réception de rade_c |
| `RADE_C_LPCNET` | `RADE_C_DIR/build/src/lpcnet_demo` | Le lpcnet_demo propre à rade_c |
| `RADE_V2_MIN_SNR` | `-2` | En dessous de ce SNR (dB), le son de V2 est coupé |
| `RADE_V2_WEAK_SNR` | `-6` | Jusqu'à ce SNR (dB), V2 continue de jouer tant que le signal ressemble à du vrai V2 ; le régler à `RADE_V2_MIN_SNR` ou plus pour désactiver cela |
| `RADE_V2_TARGET_DB` | `-16` | Niveau vers lequel la parole V2 est amenée, en dBFS (`0` = désactivé) |

---

## Dépannage

### Bannière rouge — « Sidecar not reachable »

```bash
# Is sidecar running?
ps aux | grep rade_helper | grep -v grep

# Start it manually for testing
python3 ~/PhantomSDR-Plus/rade_helper.py &
```

---

### `lpcnet_demo: No such file or directory`

La compilation de radae n'a pas abouti. Recompilez :

```bash
cd ~/radae/build
cmake .. && make -j$(nproc)
ls src/lpcnet_demo     # should exist now
```

---

### Indicateur jaune — « Searching for signal » — ne se synchronise jamais

- Vérifiez la bande latérale : RADEU (USB) sur toutes les bandes ; RADEL seulement si la station émet en LSB (son entrée dans FreeDV Reporter indique LSB)
- Consultez [qso.freedv.org](https://qso.freedv.org) pour vérifier qu'une station émet actuellement
- RADE v1 utilise 30 porteuses dans 1500 Hz de bande — il apparaît comme un groupe compact dans la cascade
- Comptez jusqu'à 1,5 seconde pour l'acquisition
- RADE2 : si le panneau indique *V2 signal ~62 Hz off*, appuyez sur son bouton **▲ / ▼ 62 Hz** (ou décalez d'environ 62 Hz)

---

### Plusieurs utilisateurs simultanés

Chaque connexion de navigateur lance sa propre paire indépendante `radae_rxe.py` + `lpcnet_demo`, de sorte que chaque utilisateur peut s'accorder librement sur une fréquence différente.

Par défaut, `radae_rxe.py` utilise **tous les cœurs CPU disponibles** pour les opérations matricielles PyTorch, ce qui provoque une charge d'environ 900 % par instance. `rade_helper.py` limite cela avec deux optimisations :

1. `OMP_NUM_THREADS=1` (et les équivalents MKL/OpenBLAS) — limite PyTorch à 1 thread
2. Fonctions de conversion audio vectorisées avec numpy — éliminent le coût des boucles Python

Résultat : chaque instance consomme environ **8 à 10 %** d'un cœur, suffisant pour un décodage RADE en temps réel. Si vous entendez des coupures audio, passez à 2 threads :

```bash
RADE_TORCH_THREADS=2 ./start-rx888mk2.sh     # or your receiver's launcher
# standalone: RADE_TORCH_THREADS=2 ./rade.sh restart
```

| Utilisateurs RADE simultanés | CPU approximatif |
|---|---|
| 1 | ~9 % |
| 5 | ~45 % |
| 10 | ~90 % |
| 20 | ~180 % |

Sur un i5-12450H (12 threads) avec spectrumserver à ~42 % et rx888_stream à ~11 %, vous disposez d'environ **1000 % de marge** — assez pour **20 utilisateurs RADE simultanés ou plus** avant que le CPU ne devienne un souci.

---

## Mettre RADE v1 à jour

**Pour mettre RADE à jour, relancez `./install_rade.sh`.** Il récupère les dernières versions de radae et rade_c, les recompile et redémarre le sidecar ; le récepteur lui-même n'a pas besoin de redémarrer. Pour le seul décodeur RADE V2, `./update_rade.sh` (ou **⬆ SOFTWARE UPDATE… → Update…** dans le panneau d'administration) suffit : il ne demande rien et n'a pas besoin de sudo.

---

*Développé et testé sur PhantomSDR-Plus (fork sv1btl/PhantomSDR-Plus) avec un RX-888 MK2 sous Ubuntu 24.04. Le serveur C++ n'est pas modifié.*

*RADE est développé par David Rowe VK5DGR et l'équipe FreeDV.* *Voir [freedv.org/radio-autoencoder](https://freedv.org/radio-autoencoder).*

---

### Désinstallation complète et réinstallation propre

Voici le démontage complet avant de relancer install_rade.sh :
1. Arrêter le sidecar cd ~/PhantomSDR-Plus && ./rade.sh stop
2. Supprimer le dépôt radae et sa compilation rm -rf ~/radae
3. Supprimer torch (installé dans le répertoire local de l'utilisateur) pip3 uninstall -y torch rm -rf ~/.local/lib/python3.11/site-packages/torch*
4. Supprimer les paquets Python d'apt (facultatif — à ignorer s'ils servent à autre chose) sudo apt-get remove -y python3-numpy python3-scipy python3-matplotlib python3-websockets sudo apt-get autoremove -y
5. Vérifier que tout a disparu python3 -c "import torch" 2>&1        # should say ModuleNotFoundError ls ~/radae 2>&1                        # should say No such file or directory
6. Installation propre chmod +x ~/PhantomSDR-Plus/install_rade.sh ~/PhantomSDR-Plus/install_rade.sh
