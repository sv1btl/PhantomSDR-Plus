# PhantomSDR-Plus — Guide

Ce guide réunit dans un document imprimable ce dont un sysop et un auditeur ont le plus besoin : comment installer, configurer et faire fonctionner une station, comment utiliser le panneau d'administration, comment écouter avec la page du récepteur et ses décodeurs, et quoi faire quand quelque chose ne va pas. Chaque sujet se termine par un lien vers le chapitre complet sur GitHub, où se trouvent tous les détails.

Les exemples utilisent les ports que propose `install.sh` : **9000** pour la page publique, **9001** pour le récepteur principal, **9002** et suivants pour les autres récepteurs, **9010** pour le panneau d'administration. Votre station peut en utiliser d'autres.

## 1. Ce qu'est PhantomSDR-Plus

PhantomSDR-Plus transforme un ordinateur équipé d'un récepteur SDR en **WebSDR** public : de nombreux auditeurs, chacun dans son propre navigateur, accordent le même récepteur indépendamment, avec une cascade en direct, l'audio dans tous les modes courants et plus de trente décodeurs dans la page. Rien n'est à installer côté auditeur ; un navigateur sur un ordinateur, une tablette ou un téléphone suffit.

La station tourne sous Linux. Le programme du récepteur (`spectrumserver`) prend les échantillons du SDR, calcule la cascade pour tous et démodule l'audio de chaque auditeur séparément. Autour de lui se trouvent un petit proxy web (`proxy.py`) qui donne à toute la station un seul port public, un panneau d'administration pour la gestion à distance et des assistants optionnels pour FreeDV RADE, DRM, les statistiques et l'envoi de spots.

### Récepteurs pris en charge

| Récepteur | Usage typique | Remarques |
|---|---|---|
| RX-888 MkII | HF 0–30 MHz, toute la bande d'un coup | Échantillonnage direct ; le cas le plus lourd pour le processeur |
| RTL-SDR (aussi Blog V4) | VHF/UHF, par exemple 2 m ou la bande FM | Environ 2–3 MHz de large |
| SDRplay RSP1A | HF ou VHF | Via SoapySDR |
| Airspy HF+ | HF et une partie de la VHF | Via SoapySDR |
| HackRF One | large bande | |
| RigExpert Fobos | HF (échantillonnage direct) ou VHF/UHF | Via SoapySDR |

Un ordinateur peut faire fonctionner plusieurs récepteurs, chacun avec son bouton dans l'en-tête de la page, et deux ordinateurs peuvent partager une adresse publique (chapitre 7).

### Ce qu'il vous faut

| | Minimum | Recommandé |
|---|---|---|
| Système | Ubuntu 22.04 / 24.04 / 26.04, Debian 12 / 13, Fedora, Arch ou openSUSE Tumbleweed, 64 bits | Ubuntu 24.04 LTS |
| Processeur | double cœur, 2 GHz ou plus | quatre cœurs ou mieux (Ryzen 5 2600, Intel i5-6500T ou mieux) |
| Mémoire | 4 Go | 8 Go ou plus |
| Disque | 10 Go libres | 20 Go ou plus sur un SSD |
| Graphique | — | carte AMD ou NVIDIA avec OpenCL, qui décharge le processeur de la FFT |
| Réseau | 100 Mbit/s | 1 Gbit/s |

Chaque auditeur reçoit un flux continu d'audio et de cascade ; le débit montant de votre connexion internet fixe donc le nombre d'auditeurs que la station peut servir. Pour https:// il faut aussi un nom DNS ; un nom DNS dynamique gratuit convient.

Chapitre complet : [Guide d'installation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/INSTALLATION.md)

## 2. Installation

### Lancer l'installateur

```bash
cd ~
git clone https://github.com/sv1btl/PhantomSDR-Plus
cd PhantomSDR-Plus
bash install.sh
```

Prenez le script de votre système ; ils font tous le même travail et se ressemblent :

| Système | Script |
|---|---|
| Ubuntu, Debian | `install.sh` |
| Fedora | `install_fedora.sh` |
| Arch | `install_arch.sh` |
| openSUSE Tumbleweed | `install_opensuse.sh` |

Rien n'est à préparer à la main : ni liste de dépendances, ni Node.js, ni paquets OpenCL. L'installateur pose d'abord ses questions, demande une fois le mot de passe sudo puis travaille seul : d'une vingtaine de minutes à bien plus d'une heure, selon l'ordinateur et selon que RADE est installé (son téléchargement est la partie longue). À la fin il démarre le récepteur et affiche l'adresse qu'utilisent les auditeurs. Chaque exécution écrit un rapport, `install.txt`, avec le résultat de chaque étape.

> **PhantomSDR-Plus tourne déjà ?** Ne réinstallez pas : mettez à jour (chapitre 8). Si vous lancez l'installateur, il propose d'abord d'arrêter la station en marche.

### Les questions de la station

L'installateur commence par `configure-station.sh`, qui pose cinq groupes de questions. ENTRÉE accepte la valeur entre crochets.

| # | Question | Remarques |
|---|---|---|
| 1 | Quel récepteur | Celui qui est branché est reconnu et proposé. Pour un RTL-SDR, il demande aussi s'il s'agit d'un Blog V4. |
| 2 | Que recevoir | Des choix tout faits pour chaque récepteur (par exemple *HF 0–30 MHz* pour le RX888, *2 m* pour un RTL-SDR), ou votre propre fréquence centrale et fréquence d'échantillonnage. |
| 3 | Votre station | Indicatif, nom, e-mail, locator QTH, ville et pays, antenne, ordinateur, région UIT (proposée d'après le locator). |
| 4 | Internet | Votre adresse publique (IP ou nom DNS), s'il faut inscrire le récepteur sur sdr-list.xyz et sur la carte de websdr.org, et s'il faut le servir aussi en https://. Tapez ici un nom ou une IP, pas un port. |
| 5 | Ports et extras | Panneau d'administration, FreeDV RADE, DRM, statistiques, relais WebSDR, démarrage au boot, et le port public. |

Les réponses sont enregistrées dans `station.conf`, et à partir de lui l'assistant écrit tout ce qui doit concorder : le `config-<récepteur>.toml` du récepteur, `frontend/site_information.json` et les réglages du relais. Les scripts de démarrage lisent eux-mêmes la fréquence et la fréquence d'échantillonnage dans `station.conf` ; ils n'ont jamais à être modifiés. Pour changer quelque chose plus tard, refaites les mêmes questions ; ENTRÉE garde chaque réponse, et sur une station installée la modification est portée partout où il le faut :

```bash
bash configure-station.sh          # reposer les questions
bash configure-station.sh --show   # afficher les réponses actuelles
```

### Ce que fait l'installateur

| Étape | Ce qui se passe |
|---|---|
| 1 | Propose d'arrêter les services PhantomSDR-Plus déjà en marche (seulement sur un ordinateur qui les a) |
| 2 | Détecte la distribution, pose les questions de la station et demande le mot de passe sudo, une fois |
| 3–6 | Installe toutes les dépendances de compilation, avec Node.js 22 via nvm si celui du système manque ou est trop ancien |
| 7 | Compile le programme du récepteur (backend) |
| 8 | Compile le pilote de votre récepteur, avec sa règle udev, pour que le serveur n'ait jamais besoin de sudo pour le périphérique |
| 9 | Écrit le `.toml` du récepteur et `site_information.json` à partir de vos réponses |
| 10–11 | Compile la page de bureau et la page `/mobile` |
| 12 | Installe OpenCL pour le matériel graphique trouvé |
| 13 | Installe le panneau d'administration (ou, sans lui, seulement le proxy sur le port public) |
| 14–16 | Installe le relais WebSDR, FreeDV RADE, DRM et le serveur de statistiques, si vous les avez choisis |
| 17–19 | Ajoute l'émulation de client KiwiSDR et recompile le backend |
| 20 | Choisit l'accélérateur de la FFT, OpenCL seulement quand un périphérique répond vraiment, sinon le processeur, et met en place le démarrage au boot et https:// si vous les avez choisis |
| 21–22 | Démarre le récepteur et affiche le résumé : l'adresse, le port à rediriger et chaque étape avec son résultat |

### Un seul port sur la box

Tout ce qu'utilisent les auditeurs passe par un port public ; seul celui-ci est redirigé sur la box :

| Port | Quoi | À ouvrir sur la box |
|---|---|---|
| 9000 | la page du récepteur (`proxy.py`), qui porte aussi `/admin`, `/rade`, `/drm`, `/stats` et `/relay` | **oui, seulement celui-ci** |
| 9001 | le récepteur principal (spectrumserver) | non |
| 9002+ | d'autres récepteurs sur le même ordinateur | non |
| 9010 | panneau d'administration | non |
| 9011 | serveur de statistiques | non |
| 9012 | décodeur FreeDV RADE | non |
| 9013 | relais de diversité WebSDR | non |
| 9014 | où Caddy remet les visiteurs https à `proxy.py` | non |
| 9015 | décodeur DRM | non |

Un port déjà occupé est sauté au profit du suivant libre. Le port public doit être 1024 ou plus. Pour https://, redirigez aussi les ports 443 et 80 (chapitre 7).

### Extras proposés par l'installateur

- Décodage de la voix numérique **FreeDV RADE**, V1 et V2 (`install_rade.sh`, qui peut aussi être lancé plus tard).
- Radiodiffusion numérique en ondes courtes **DRM**, décodée sur le serveur (`setup-drm.sh`).
- **Autorun spot reporter** : décodage FT8/FT4/JS8/WSPR en arrière-plan avec rapports vers PSK Reporter et WSPRnet (chapitre 6).
- **Serveur de statistiques** pour la page publique de statistiques, et le **relais WebSDR** pour la réception en diversité avec des WebSDR.
- **Démarrage au boot**, et **https://** avec un certificat gratuit.

### Ce qu'il faut à l'ordinateur

| | Minimum | Recommandé | Pour un RX888 sur 0–30 MHz avec de nombreux auditeurs |
|---|---|---|---|
| CPU | deux cœurs, 2 GHz | quatre cœurs (Ryzen 5 2600, Intel i5-6500T ou mieux) | six cœurs ou plus |
| Mémoire | 4 Go | 8 Go | 16 Go |
| Disque | 10 Go libres | 20 Go sur un SSD | un SSD NVMe |
| Graphique | — | AMD ou NVIDIA avec OpenCL | un GPU dédié avec OpenCL ou CUDA |
| Réseau | 100 Mbit/s | 1 Gbit/s | 1 Gbit/s ou mieux |

Ubuntu 24.04 LTS est le système recommandé ; Ubuntu 22.04 et 26.04, Debian 12 et 13, le dernier Fedora, Arch et openSUSE Tumbleweed (pas Leap) sont aussi pris en charge. L'envoi de votre ligne internet compte plus que la réception : chaque auditeur prend un flux de son et de cascade.

### Remarques pour chaque récepteur

L'installateur met en place le pilote du récepteur que vous choisissez. Sur une station déjà installée, le script de préparation propre au récepteur fait le même travail seul ; chacun installe le pilote, ajoute une règle udev et le groupe `plugdev`, pour que le récepteur n'ait jamais besoin de `sudo`. **Déconnectez-vous et reconnectez-vous une fois** ensuite, pour que le groupe prenne effet. Les scripts peuvent être relancés à tout moment pour mettre à jour le pilote.

| Récepteur | Script de préparation | Script de démarrage | Vérifier qu'il est vu |
|---|---|---|---|
| RX888 MkII | construit par l'installateur ; `./setup-rx888-udev.sh` pour les règles | `start-rx888mk2.sh` | le journal montre `rx888_stream running` |
| RTL-SDR (`RTL_V4=y` pour un Blog V4) | `./setup-rtlsdr.sh` | `start-rtl.sh` | `rtl_test` |
| SDRplay RSP1A | `./setup-rsp1a.sh` | `start-rsp1a.sh` | `SoapySDRUtil --find="driver=soapyMiri"` |
| RigExpert Fobos SDR | `./setup-fobos.sh` | `start-fobos-hf.sh` (HF) ou `start-fobos.sh` (RF) | `SoapySDRUtil --find="driver=fobos"` |
| Airspy HF+ | `./setup-airspyhf.sh` | `start-airspyhf.sh` | `SoapySDRUtil --find="driver=airspyhf"` |
| HackRF One | `./setup-hackrf.sh` | `start-hackrf.sh` | `hackrf_info` |

- **RX888 MkII.** Une fois les règles installées, débranchez et rebranchez l'appareil une fois. Il échantillonne directement 0–30 MHz à 60 MSPS, le cas le plus lourd pour l'ordinateur : une carte graphique avec OpenCL est vivement recommandée.
- **RTL-SDR.** S'il n'est pas trouvé, le pilote DVB-T du noyau le tient peut-être (`lsusb | grep Realtek` montre s'il est branché) ; le script de préparation met ce pilote en liste noire.
- **SDRplay RSP1A.** Le script de préparation installe le pilote libre et met en liste noire les pilotes `msi2500` et `msi001` du noyau, qui sinon s'empareraient de l'appareil. Une station déjà installée avec l'API propre de SDRplay la garde : `start-rsp1a.sh` choisit de lui-même, et `grep "RSP1A driver" logwebsdr.txt` montre lequel il a utilisé.
- **RigExpert Fobos.** Il diffuse un seul chemin à la fois : `start-fobos-hf.sh` pour les entrées HF, 0–25 MHz par échantillonnage direct, et `start-fobos.sh` pour 25–6000 MHz ; démarrer l'un arrête l'autre. Le chemin HF est aussi lourd que le RX888 et sa configuration utilise OpenCL ; sur un ordinateur qui n'en a pas, mettez `accelerator = "none"`.
- **Airspy HF+** diffuse 912 kHz d'IQ.
- **HackRF One** diffuse une fenêtre à la fois : le centre et la fréquence d'échantillonnage dans la ligne `RX_ARGS` de `start-hackrf.sh` doivent correspondre à `frequency` et `sps` dans `config-hackrf.toml`, et la configuration demande `format = "s8"`.

D'autres récepteurs sur le même ordinateur (par exemple un RX888 pour les HF et un RTL-SDR pour le 2 m) s'ajoutent avec `add-receiver.sh` (chapitre 7).

### Quand l'installateur s'arrête

L'installateur affiche chaque étape avec son verdict et écrit le rapport dans `install.txt`. Quand une étape échoue, lisez les lignes au-dessus de son verdict : un paquet manquant ou un téléchargement expiré est la cause habituelle ; corrigez-le et relancez l'installateur. Les réponses aux questions de la station sont enregistrées dans `station.conf`, et le `.toml` du récepteur et les informations de la station sont écrits à partir d'elles, donc un changement de ceux-ci passe par `bash configure-station.sh`.

Chapitre complet : [Guide d'installation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/INSTALLATION.md)

## 3. Configuration

Sur une station installée avec les questions de la station, tout ce chapitre est déjà écrit à partir de vos réponses. Modifiez-le avec `bash configure-station.sh` quand c'est possible ; n'éditez les fichiers ci-dessous que pour ce que l'assistant ne couvre pas.

### Le fichier de configuration du récepteur

Chaque récepteur a un `config-<récepteur>.toml` (par exemple `config-rx888mk2.toml` ou `config-rtl.toml`). Les réglages que vous toucherez le plus probablement :

| Section et clé | Signification |
|---|---|
| `[server] port` | le port propre du récepteur (9001 derrière le proxy) |
| `[server] otherusers` | 1 montre les autres auditeurs sur la cascade, 0 les cache |
| `[server] iq` | `true` propose le mode IQ aux auditeurs |
| `[server] threads` | threads du serveur |
| `[websdr] register_online` | inscrire le récepteur sur sdr-list.xyz |
| `[websdr] name`, `antenna`, `grid_locator`, `hostname` | ce qu'affiche la fiche de l'annuaire |
| `[input] sps` | fréquence d'échantillonnage : fixe la largeur du récepteur |
| `[input] frequency` | la fréquence de base (centrale) en Hz |
| `[input] fft_size` | taille de la FFT ; plus grande donne une cascade plus fine |
| `[input] accelerator` | `"opencl"`, `"cuda"` ou `"none"` |
| `[input] audio_compression` | `"opus"` ou `"flac"` |
| `[input] analog_smeter_offset` | le seul étalonnage du S-mètre, pour les deux instruments |
| `[input.defaults] frequency`, `modulation` | où commence un nouvel auditeur, et dans quel mode |
| `[input.defaults] volume` | la position du curseur de volume (0–100) pour un nouvel auditeur |
| `[limits]` | limites de connexion par adresse (chapitre 13) |
| `[activity]` | les marqueurs d'activité : `enabled = false`, ou les bandes à surveiller |
| `[kiwi_emulation] enabled` | `true` laisse se connecter les logiciels KiwiSDR (chapitre 12) |

La fréquence d'échantillonnage et la taille de la FFT vont ensemble :

| Couverture | `sps` | `fft_size` |
|---|---|---|
| 2 MHz | 2048000 | 131072 |
| 3.2 MHz | 3200000 | 131072 |
| 10 MHz | 10000000 | 1048576 |
| 30 MHz | 30000000 | 2097152 |
| 60 MHz | 60000000 | 4194304 |

Un `.toml` modifié prend effet au redémarrage du récepteur.

### Deux exemples

Un RTL-SDR sur la bande des 2 m :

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

Un RX-888 MkII en HF, 0–30 MHz par échantillonnage direct :

```toml
[input]
sps = 60000000            # 0-30 MHz
fft_size = 4194304
frequency = 0             # le RX-888 échantillonne depuis 0 Hz
signal = "real"           # l'échantillonnage direct donne un flux réel, pas IQ
accelerator = "opencl"    # "none" s'il n'y a pas de périphérique OpenCL
audio_compression = "flac"

[input.driver]
name = "stdin"
format = "s16"

[input.defaults]
frequency = 7120000
modulation = "LSB"
```

Gardez `fft_size` à 4194304 ou plus à 60 MSPS : une FFT plus petite casse le décodage RADE. 8388608 double la résolution de la cascade, et avec elle le coût en processeur et en mémoire.

### Pilotes des récepteurs

L'installateur installe le pilote du récepteur choisi. Pour en ajouter ou en réinstaller un sur une station déjà installée, lancez son script en utilisateur normal (il appelle sudo lui-même) :

| Récepteur | Script du pilote | Script de démarrage | Configuration |
|---|---|---|---|
| RX-888 MkII | `./setup-rx888-udev.sh` (l'installateur compile `rx888_stream`) | `start-rx888mk2.sh` | `config-rx888mk2.toml` |
| RTL-SDR | `./setup-rtlsdr.sh` (`RTL_V4=y` pour un Blog V4) | `start-rtl.sh` | `config-rtl.toml` |
| SDRplay RSP1A | `./setup-rsp1a.sh` | `start-rsp1a.sh` | `config-rsp1a.toml` |
| Airspy HF+ | `./setup-airspyhf.sh` | `start-airspyhf.sh` | `config-airspyhf.toml` |
| RigExpert Fobos | `./setup-fobos.sh` | `start-fobos-hf.sh` (HF, 0–25 MHz) / `start-fobos.sh` (25–6000 MHz) | `config-fobos-hf.toml` / `config-fobos.toml` |
| HackRF One | `./setup-hackrf.sh` | `start-hackrf.sh` | `config-hackrf.toml` |

Chaque script installe une règle udev et vous ajoute au groupe `plugdev`, pour que le récepteur n'ait jamais besoin de sudo : **déconnectez-vous et reconnectez-vous une fois**, et rebranchez le périphérique. Vérifiez qu'il est vu avec `rtl_test` (RTL-SDR), `hackrf_info` (HackRF) ou `SoapySDRUtil --find="driver=soapyMiri"` (RSP1A ; `driver=fobos`, `driver=airspyhf` pour les autres).

- Le RSP1A utilise le pilote libre libmirisdr-5 et n'a besoin d'aucun service en arrière-plan ; l'API de SDRplay fonctionne toujours, et `start-rsp1a.sh` prend celle qui est installée.
- Le Fobos n'envoie qu'une voie à la fois ; démarrer l'un de ses deux scripts arrête l'autre. Sa configuration HF attend OpenCL ; sans périphérique OpenCL, mettez-y `accelerator="none"`.
- Le HackRF écrit des échantillons signés ; sa configuration a besoin de `format="s8"`.
- Pour les récepteurs qui s'accordent (RTL-SDR, Fobos RF, HackRF), la fréquence et la fréquence d'échantillonnage du script de démarrage doivent correspondre à `frequency=` et `sps=` de la configuration ; les questions de la station les gardent alignées.

### Informations de la station

`frontend/site_information.json` contient ce que la page montre de la station : `siteSysop` (nom et indicatif), `siteSysopEmailAddress`, `siteGridSquare`, `siteCity`, `siteHardware`, `siteReceiver`, `siteAntenna`, `siteNote`, `siteIP` (l'adresse publique avec son port), `siteSDRBaseFrequency` et `siteSDRBandwidth`, `siteRegion` (la région IARU : 1 Europe, Afrique, Moyen-Orient et Asie du Nord ; 2 les Amériques ; 3 Asie-Pacifique) et `siteChatEnabled`. Le panneau d'administration le modifie sur sa page **Site Info** ; après une modification, la page est recompilée avec `./recompile.sh --frontend`.

### Marqueurs de fréquence

`markers.json` contient vos propres étiquettes sur la cascade : relais, balises, stations favorites. Le plus simple est de les modifier sur la page **Markers** du panneau, qui donne aussi une couleur à chaque marqueur. Un marqueur dont le mode est numérique, comme `FT8`, `NAVTEX` ou `DRM`, démarre ce décodeur quand on clique dessus. Les listes de radiodiffusion HFCC et EiBi sont ajoutées et tenues à jour toutes seules ; les noms de stations dont vous ne voulez pas peuvent aller dans une liste noire.

### Le plan de bandes

`frontend/src/bands-config.js` définit les boutons de bande : les limites de chaque bande, sa fréquence et son mode par défaut, la luminosité (Min) et le contraste (Max) de la cascade, et le mode de chaque segment, pour qu'en s'accordant dans un segment CW ou LSB le mode change tout seul. Après une modification, recompilez la page avec `./recompile.sh --frontend`.

### Le script de démarrage

Chaque type de récepteur a un script de démarrage (`start-rx888mk2.sh`, `start-rtl.sh`, `start-rsp1a.sh`, `start-airspyhf.sh`, `start-fobos.sh`, …). C'est un lanceur et un watchdog à la fois. Sur une station configurée avec les questions de la station, il prend la fréquence et la fréquence d'échantillonnage dans `station.conf` ; sinon seul son bloc **RECEIVER CONFIGURATION** en tête est à modifier (par exemple `RX_ARGS="-f 145000000 -s 2048000 -"` pour un RTL-SDR). Les paramètres du récepteur peuvent aussi être donnés au lancement, `RX_ARGS="…" ./start-rtl.sh` (`RX888_ARGS` pour le RX888), et la page **Receivers** du panneau garde le gain dans `main.env`, que chaque script de démarrage lit en dernier.

Chapitre complet : [Guide d'installation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/INSTALLATION.md)

## 4. Faire fonctionner la station

### Démarrer et arrêter

```bash
./start-rx888mk2.sh     # ou start-rtl.sh, start-rsp1a.sh, start-airspyhf.sh, …
./stop-websdr.sh        # arrête les récepteurs
```

Le script de démarrage fait tourner le récepteur en arrière-plan sous un watchdog qui le relance s'il s'arrête ; **Ctrl+C ne l'arrête donc pas** : utilisez `./stop-websdr.sh`. Sur une station à plusieurs récepteurs, `start-all.sh` les démarre tous et `./stop-websdr.sh <nom>` en arrête un.

### Vérifier que ça marche

1. Suivez le journal et attendez `Server started normally` :

```bash
tail -f logwebsdr.txt
```

2. Ouvrez `http://localhost:9000` sur la station, puis `http://YOUR_SERVER_IP:9000` depuis un autre appareil du réseau, puis l'adresse publique depuis l'extérieur (un téléphone en données mobiles est un bon test de la redirection sur la box).
3. Cliquez sur un signal fort : l'audio doit démarrer et la cascade défiler.
4. Surveillez un moment la charge du processeur avec `htop` ou sur le Dashboard du panneau ; un RX888 sur 0–30 MHz sans OpenCL est le cas le plus lourd.

### Démarrage au boot

```bash
bash setup-autostart.sh            # le script de démarrage de station.conf
bash setup-autostart.sh --remove   # ne plus démarrer au boot
```

Le récepteur démarre alors avec l'ordinateur sans que personne ne se connecte, et s'arrête proprement à l'extinction.

### Recompiler

Après une modification du code source, du plan de bandes ou des informations de la station, recompilez avec :

```bash
./recompile.sh --both       # ou --backend / --frontend
```

### Journaux

| Fichier | Contenu |
|---|---|
| `logwebsdr.txt` | le journal du récepteur principal (`logwebsdr-<nom>.txt` pour les autres) |
| `crash.log` | plantages, et ce qu'a fait la protection thermique |
| `install.txt` | le rapport de la dernière exécution de l'installateur |
| `logs/` | le panneau d'administration, le proxy, RADE, autorun et d'autres assistants |

Tous peuvent être lus, suivis et vidés depuis la page **Logs** du panneau.

### Ce qui se passe au démarrage

Le script de démarrage lance le récepteur sous son watchdog, puis les assistants qui lui appartiennent : l'assistant RADE pour les décodeurs RADE et, là où il est installé, l'assistant DRM. Il essaie le SDR jusqu'à trois fois avant d'abandonner, et le journal dit quel pilote et quels réglages ont tourné. Un récepteur qui s'arrête est relancé par le watchdog, donc un plantage coûte aux auditeurs un rechargement. `./stop-websdr.sh` arrête aussi le watchdog, rien ne revient donc tout seul ; sur une station à plusieurs récepteurs, `./stop-websdr.sh <name>` n'arrête que celui-là. Dans le panneau d'administration, **Settings** a **▶ START** et **■ STOP** pour le script de démarrage par défaut, et la page **Receivers** arrête ou démarre chaque récepteur ; **System Health** du Dashboard montre chaque récepteur en service ou non, avec sa durée de fonctionnement.

Un récepteur de test qui ne doit pas déranger la station en service a besoin de son propre nom d'instance (`PHANTOMSDR_INSTANCE=<name>` devant la commande), pour que son chat et ses assistants restent séparés de ceux du récepteur en direct.

### Quand il ne démarre pas

- Lisez d'abord `logwebsdr.txt` : les dernières lignes nomment presque toujours la cause.
- Erreurs OpenCL : mettez `accelerator = "none"` dans le `.toml` du récepteur pour vérifier le reste de la station, puis installez le pilote OpenCL de votre carte graphique.
- Le SDR n'est pas trouvé : débranchez-le et rebranchez-le, et branchez un appareil USB 3 sur un port USB 3.
- La page s'ouvre sur la station mais pas de l'extérieur : vérifiez la redirection du port 9000 sur le routeur et le pare-feu de l'ordinateur ; `./setup_admin.sh --firewall` l'ouvre sur Fedora et openSUSE.

Chapitre complet : [Guide d'installation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/INSTALLATION.md)

## 5. Le panneau d'administration

### L'ouvrir

L'installateur met le panneau en place si vous répondez oui ; sinon lancez `./setup_admin.sh`. Ouvrez :

```
http://YOUR_SERVER_IP:9000/admin
```

Le premier mot de passe est **`admin`**. À la première connexion, un assistant d'une étape demande un nouveau mot de passe : changez-le tout de suite. Le panneau et le proxy tournent comme services systemd `phantomsdr-admin` et `phantomsdr-proxy` ; ils démarrent au boot et reviennent après un plantage :

```bash
sudo systemctl restart phantomsdr-admin
sudo systemctl status phantomsdr-admin phantomsdr-proxy
```

Avant la première mise à jour depuis le panneau, lancez une fois dans un terminal, sous votre propre utilisateur, `./setup_admin.sh --sudoers` : il permet au panneau d'arrêter et de démarrer les services de la station, et rien d'autre.

### Les pages

| Page | Ce qu'elle fait |
|---|---|
| **Dashboard** | État du serveur, processeur et mémoire, principaux processus, journal récent, un terminal ; **System Health** ; **UPDATES** ; les cartes **DRM** et **Receive Diversity** |
| **Receivers** | Chaque récepteur, ce qu'il couvre, son gain et s'il est à l'antenne ; modifier les réglages, démarrer, arrêter, renommer, supprimer, en ajouter un |
| **Config** | Voir et modifier les fichiers `.toml`, `.sh` et `.json` de la station |
| **Site Info** | Le nom, l'emplacement et la description de la station |
| **Markers** | Vos marqueurs de fréquence avec couleurs, l'état de HFCC et EiBi, une mise à jour immédiate, la liste noire |
| **Spot Reporting** | Le décodeur autorun FT8/FT4/JS8/WSPR (chapitre 6) |
| **Logs** | Lire et suivre n'importe quel journal ; **Clear Logs** les vide |
| **Chat** | Le journal du chat ; supprimer des messages ou tout effacer, sans redémarrage |
| **Graphs** | Fréquence, charge et température du processeur et auditeurs, de 15 minutes à 24 heures |
| **Users** | Chaque auditeur ; Kick, Ban, blocage de réseaux, le Time Limiter, une carte |
| **Visitors** | Statistiques privées des visiteurs sur 1 à 31 jours |
| **Waterfall Message** | Un texte pour un récepteur ou tous, en bandeau, en défilant ou écrit dans la cascade |
| **Settings** | Mot de passe, dossiers, ports, boutons de démarrage et d'arrêt, **HTTPS**, **Thermal Guard**, **Alerts**, **Backup & restore**, apparence |

Un sélecteur **THEME** dans la barre du haut choisit Phosphor green, Amber display, Metal panel, Modern dark, Light ou Auto (clair le jour, sombre la nuit). Sous 768 pixels, le panneau passe à une mise en page pour téléphone avec une barre en bas (**DASH**, **RX**, **USERS**, **GRAPHS**, **LOGS**, **☰ MENU**).

### Users : kick, ban et le Time Limiter

La page **Users** liste chaque auditeur : nom ou indicatif, lieu, adresse, fréquence, mode, décodeur, durée de connexion et depuis combien de temps il est inactif, avec une carte. **Kick** déconnecte un auditeur ; **Ban ▾** refuse son adresse pendant 8, 16 ou 24 heures. Un réseau entier peut aussi être bloqué, par son numéro AS ou le nom du fournisseur, contre un afflux venant de nombreuses adresses ; ce blocage dure jusqu'à ce que vous le retiriez.

La carte **TIME LIMITER** déconnecte les auditeurs qui ont cessé d'utiliser la page : **Off** (par défaut), 15, 30, 60 ou 120 minutes. L'utilisation, c'est un clic, une touche, un toucher, la molette de la souris ou un bouton CAT ; écouter seulement, un décodeur qui tourne seul ou une souris qui ne fait que bouger ne comptent pas. L'auditeur est prévenu une minute avant (*« Are you still there? »* avec **I'm here**) et peut ensuite appuyer sur **Connect again** : personne n'est banni. Les auditeurs sur l'ordinateur de la station ou sur son réseau local ne sont jamais déconnectés.

### Receivers

Chaque récepteur a **✎ CHANGE SETTINGS**, **■ STOP** / **▶ START** et, pour un récepteur supplémentaire, **DELETE**. Pour un récepteur supplémentaire qui s'accorde, le formulaire change la fréquence centrale et la largeur de bande et ne redémarre que ce récepteur. Sur chaque récepteur il fixe la fréquence et le mode de départ, le gain (VGA, atténuation et PGA pour un RX888 ; gain RF ou auto pour un RTL-SDR), le volume de départ, les réglages IQ, les marqueurs d'activité et le nom de son bouton. Les anciens fichiers vont d'abord dans `admin-backups/`. **ADD NEW RECEIVER** pose les questions de `add-receiver.sh` et donne la commande à lancer dans un terminal.

### Settings

- **PORTS** liste chaque port utilisé par la station, avec un ● vert pour ceux en service, et ceux à rediriger sur la box.
- **▶ START** et **■ STOP** lancent les scripts enregistrés de démarrage et d'arrêt (les deux déconnectent tous les auditeurs).
- **HTTPS** vérifie la configuration https, ou vous guide pour l'activer.
- **THERMAL GUARD** fixe le mode de la protection thermique (chapitre 13).
- **Alerts** envoient un e-mail et/ou un message Telegram quand un récepteur quitte l'antenne, revient ou redémarre, quand la protection thermique change d'étape ou quand `crash.log` reçoit une nouvelle entrée. Pour Telegram, créez un bot avec @BotFather, appuyez sur Start dedans, obtenez votre chat ID auprès de @userinfobot, collez les deux et appuyez sur **✉ SEND TEST**.
- **Backup & restore** télécharge un zip avec les réglages propres de la station (les fichiers `.toml`, `station.conf`, les informations de la station, le plan de bandes, les marqueurs, l'envoi de spots, les blocages et les fichiers des récepteurs supplémentaires), et le restaure plus tard, en sauvegardant d'abord chaque fichier remplacé dans `admin-backups/`. Le mot de passe d'administration et les secrets des alertes n'y sont jamais.

### Markers, message de la cascade, graphiques et visiteurs

- **Markers** : **YOUR MARKERS** est un tableau de fréquence (kHz), nom, mode et couleur ; un mode de décodeur comme `FT8` fait démarrer ce décodeur par le marqueur. **SAVE** vérifie d'abord chaque ligne. **STATUS** montre les éditions HFCC et EiBi et combien de marqueurs sont sur la cascade ; **UPDATE NOW** les récupère tout de suite (sinon toutes les 30 minutes, EiBi une fois par jour). **BLACKLIST** contient les noms de stations HFCC dont vous ne voulez pas, et **PREVIEW** montre ce qu'elle retirerait avant d'enregistrer. Un récepteur supplémentaire a ses propres marqueurs, choisis dans une liste à côté du champ de recherche.
- **Waterfall Message** : choisissez le récepteur (ou **All receivers**), tapez jusqu'à 200 caractères, choisissez une couleur et un **DISPLAY** : un bandeau au-dessus de la cascade, un texte qui la traverse, un texte écrit dans l'image de la cascade (à nouveau chaque minute), ou un bandeau avec l'un des deux autres. **BROADCAST** l'affiche en 5 secondes ; **CLEAR** le retire. Il reste après un redémarrage jusqu'à ce que vous l'effaciez ; /mobile l'affiche aussi, et les lecteurs d'écran l'annoncent.
- **Graphs** : fréquence du processeur, charge, température (avec repères à 70 et 80 °C) et auditeurs sur un même axe de temps, de 15 minutes à 24 heures ; survolez pour lire les quatre à un instant donné.
- **Visitors** : pour aujourd'hui, 7, 14 ou 31 jours : visiteurs, sessions, heures d'écoute, maximum simultané, par jour, heures UTC les plus chargées, pays, décodeurs et les adresses ayant le plus de sessions simultanées, chacune avec **BAN ▾**.

### System Health et UPDATES

Sur le Dashboard, **System Health** montre chaque récepteur à l'antenne ou non avec sa durée de fonctionnement, si RADE V1 et V2 sont prêts, l'espace disque libre et la taille des journaux, les alertes récentes et la dernière entrée de `crash.log`. Une fois par jour, le panneau demande à GitHub s'il existe un PhantomSDR-Plus ou un décodeur RADE V2 plus récent. **⬆ SOFTWARE UPDATE…** ouvre la fenêtre Software Update :

| Bouton | Ce qu'il fait |
|---|---|
| **Update Now…** | montre ce qui changerait, puis **Install Update** met la station à jour (`./update.sh --apply --yes`) avec une barre de progression ; les auditeurs sont déconnectés quelques minutes |
| **Update…** (décodeur RADE V2) | récupère et compile le dernier décodeur RADE V2 de FreeDV ; les récepteurs continuent de tourner |
| **Go Back…** (revenir à une version précédente) | liste les points de restauration avec version et date ; la station revient à son état d'avant la mise à jour choisie |
| **Go Back…** (décodeur RADE V2 précédent) | remet le décodeur RADE V2 que la dernière mise à jour RADE a remplacé |

Le journal de la tâche reste sur la page, qui se reconnecte toute seule pendant que le panneau redémarre.

### Les alertes en détail

Une surveillance intégrée au panneau d'administration examine la station toutes les 30 secondes. Chaque événement a sa propre case :

| Événement | Quand il est envoyé |
|---|---|
| **off the air** | un récepteur ne répond plus depuis environ une minute (deux vérifications de suite) |
| **back on air** | il répond de nouveau |
| **restarted** | il répond comme un nouveau processus : relancé par le watchdog, un script de démarrage ou la protection thermique |
| **thermal guard** | la protection thermique change d'étape (normal, warn, throttle, stopped) |
| **crash.log** | le `crash.log` d'un récepteur reçoit une nouvelle entrée ; le message en contient les dernières lignes |

La même alerte est envoyée au plus une fois toutes les 5 minutes. La première vérification après le démarrage du panneau ne fait qu'apprendre l'état actuel, donc redémarrer le panneau n'envoie rien. Pour l'**e-mail**, indiquez le serveur SMTP de votre fournisseur, le port et la sécurité (SSL sur le port 465, STARTTLS sur le 587), l'utilisateur, le mot de passe et **TO** ; **FROM** peut être une adresse complète, `Nom <adresse>`, ou seulement un nom, et alors **USER** doit être une adresse complète. **✉ SEND TEST** enregistre d'abord le formulaire puis dit, pour chaque canal, si le message est parti ou ce qui manque encore. Les réglages sont gardés dans `admin_config.json`, le fichier privé du panneau, qui ne fait jamais partie d'une sauvegarde ni d'une mise à jour ; un mot de passe ou un token enregistré s'affiche comme `********` et reste tel quel, sauf si vous en tapez un nouveau.

### Sauvegarde et restauration en détail

**DOWNLOAD BACKUP** fournit un zip nommé `phantomsdr-settings-<call>-<date>.zip`. Il contient chaque `*.toml` de l'installation (les configurations des récepteurs et `receivers.toml`), `station.conf`, `frontend/site_information.json`, `frontend/src/bands-config.js`, `markers.json`, `autorun.json` (envoi des spots), `websdr_relay.json`, `drm.json`, les deux listes de bannissement et, pour chaque récepteur supplémentaire, ses `config.toml`, `instance.env` et `markers.json`, avec un `BACKUP-INFO.json` qui indique la date, l'ordinateur et les fichiers. Le mot de passe d'administration, les secrets des alertes, les journaux et le programme lui-même n'y sont jamais.

**RESTORE** ne réécrit que des fichiers de cette même liste ; tout le reste du zip est ignoré et nommé. Avant qu'un fichier soit remplacé, l'actuel est copié dans `admin-backups/restore-<date-time>/`, de sorte qu'une restauration erronée s'annule à la main. La réponse dit quoi faire ensuite : redémarrer les récepteurs après un `.toml`, `instance.env` ou `station.conf` ; reconstruire la page avec `./recompile.sh --frontend` après les informations de la station ou les réglages des bandes ; redémarrer `phantomsdr-websdr-relay` après les réglages du relais.

Chapitre complet : [Panneau d'administration](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/ADMIN_PANEL_SETUP.md)

## 6. Envoi de spots

La station peut décoder elle-même FT8, FT4, JS8 et WSPR, jour et nuit, qu'il y ait quelqu'un à l'écoute ou non, et signaler ce qu'elle entend sous votre indicatif : FT8, FT4 et JS8 vers **PSK Reporter**, WSPR vers **WSPRnet**. C'est le service autorun, piloté depuis la page **Spot Reporting** du panneau.

1. **Identity** : votre indicatif et votre locator (4 ou 6 caractères), remplis à partir des informations de la station.
2. **Bandes et modes** : cochez les combinaisons de bande et de mode à décoder. WSPR couvre aussi 2200 m, 630 m et un canal supplémentaire sur 80 m.
3. **Destinations** : activez PSK Reporter et/ou WSPRnet. **L'envoi est désactivé par défaut** : le service peut d'abord décoder et journaliser, pour que vous vérifiiez avant que rien ne soit publié.
4. **Max slots** : combien de créneaux bande/mode peuvent tourner en même temps ; chaque créneau utilise du processeur et une place d'auditeur sur le récepteur.
5. **Start** / **Stop**, et **Start automatically after a reboot or crash**.

La carte **SCHEDULE** donne à chaque bande et mode cochés 24 cases, une par heure UTC, pour que par exemple 10, 12 et 15 m décodent le jour et 160 et 80 m la nuit, en partageant le même processeur. **Day** et **Night** remplissent les heures d'après l'heure solaire locale à votre locator. Une modification enregistrée atteint le service en marche en 5 secondes, sans redémarrage ; seul un nouvel indicatif ou locator demande Stop et Start.

« 0 sent » pendant les premières minutes est normal : PSK Reporter envoie toutes les 5 minutes et WSPRnet toutes les 2 minutes. Un badge **REPORTING** s'affiche sur la cascade tant que l'envoi est actif. N'activez que les bandes que votre récepteur entend vraiment, et vérifiez le locator.

### Le planning en détail

Sous **BANDS & MODES**, la carte **SCHEDULE** a une ligne pour chaque bande et chaque mode cochés, avec 24 cases pour les heures 00 à 23 UTC. Une case cochée signifie que ce créneau décode et signale à cette heure-là ; les autres heures il dort, sa connexion au récepteur fermée, il ne coûte donc pas de CPU et n'occupe aucune place d'auditeur du récepteur. Un créneau dont toutes les heures sont cochées tourne toute la journée, et c'est ainsi que commence toute configuration existante.

- Cliquez sur une case pour la cocher ou la décocher, ou faites glisser sur plusieurs. **24h** coche toutes les heures, **Clear** aucune.
- **Day** et **Night** signifient 06–18 et 18–06 heure *solaire* locale à votre locator (pour KM17, Day vaut environ 04–15 UTC). L'heure solaire convient à toute station et ne bouge pas avec l'heure d'été.
- Le bouton de bande d'une ligne (par exemple **→ 20m**) donne les mêmes heures aux autres modes cochés de cette bande.
- **show local time** affiche les colonnes à l'heure de votre navigateur ; le planning lui-même est toujours gardé en UTC.
- La ligne **AT ONCE** compte les créneaux actifs à chaque heure. Un nombre rouge dépasse **MAX SLOTS**, et **SAVE CONFIG** refuse tant que vous ne corrigez pas. MAX SLOTS limite les créneaux actifs en même temps, pas sur la journée, donc un planning permet à plus de bandes de partager le même ordinateur.
- Le point devant chaque ligne est vert tant que le créneau décode, ambre pendant qu'il s'ouvre pour sa prochaine heure ou se ferme, et gris pendant qu'il dort ou que le démon est arrêté.

Un créneau s'ouvre peu avant sa première heure, environ 25 secondes pour FT8 et JS8 et un peu plus de 2 minutes pour WSPR, afin que le premier cycle de l'heure soit décodé ; il se ferme quelques secondes après sa dernière heure. Une connexion qui tombe, par exemple parce que le récepteur a redémarré, est rouverte après 30 secondes.

### Démarrage automatique, compteurs et limites

Avec **Start automatically after a reboot or crash** coché et enregistré, le panneau d'administration démarre le démon environ une minute après son propre démarrage, puis vérifie chaque minute qu'il tourne toujours. **STOP l'emporte toujours** : après STOP le démon reste arrêté, redémarrages compris, jusqu'à ce que vous appuyiez sur START, et la carte d'état affiche `ON, held by STOP`. Un démon qui meurt cinq fois en 15 minutes est laissé tranquille pendant 30 minutes.

Les tuiles sous **SPOTS UPLOADED PER DECODER** comptent les spots envoyés depuis le dernier démarrage du démon. Le nombre à côté de chaque case est le total cumulé de cette bande et de ce mode ; en ambre précédé d'un point (`·123`), il s'agit de spots décodés mais pas encore envoyés, ce qui est normal entre deux envois. **FREE ALL SLOTS** décoche tout, coupe les deux destinations, arrête le démon et efface les compteurs cumulés ; c'est irréversible.

Le démon est léger, mais la vraie limite est le récepteur : un RX888 à 30 MHz a besoin d'OpenCL. WSPR coûte le plus, environ 30 secondes d'un cœur par bande et par créneau, donc sur un ordinateur à quatre cœurs tenez-vous à environ six créneaux FT8/FT4 et trois créneaux WSPR en même temps, et surveillez la page Graphs.

Chapitre complet : [Panneau d'administration](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/ADMIN_PANEL_SETUP.md)

## 7. Plus de récepteurs, deux ordinateurs, https

### Un deuxième récepteur sur le même ordinateur

```bash
./add-receiver.sh
```

Il demande quel récepteur et ce qu'il doit couvrir, installe son pilote, choisit un port interne libre (9002 et suivants), écrit son propre dossier `instances/<nom>/` avec sa configuration, l'ajoute à `receivers.toml` et le démarre. La page **Receivers** du panneau propose la même chose avec **ADD NEW RECEIVER**. Chaque récepteur est un serveur complet, avec sa propre cascade, son chat, ses marqueurs et ses auditeurs ; `proxy.py` lit `receivers.toml` et envoie chaque visiteur vers le récepteur choisi.

Les auditeurs voient alors une ligne *Receivers:* dans l'en-tête de la page avec un bouton par récepteur. Le changement se fait dans la même page sans rechargement, une fréquence que seul un autre récepteur couvre ouvre ce récepteur toute seule, et **Show All** place les cascades des autres récepteurs sous la sienne.

La liste des récepteurs est `receivers.toml` :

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

| Clé | Signification |
|---|---|
| `id` | nom court utilisé dans l'adresse, `?rx=vhf` |
| `name` | le texte du bouton du récepteur |
| `port` | le port propre du récepteur |
| `host` | où il tourne, si ce n'est pas sur cet ordinateur (voir plus bas) |
| `default` | le récepteur pour un visiteur qui n'en nomme aucun ; au plus un |
| `launcher` | son script de démarrage, pour `start-all.sh` |
| `instance` | son dossier sous `instances/` ; à omettre pour le récepteur principal |

Un récepteur supplémentaire se démarre seul avec `INSTANCE=vhf ./start-rtl.sh` et s'arrête avec `./stop-websdr.sh vhf`. Le proxy relit `receivers.toml` quand il change, et les pages ouvertes relisent la liste toutes les 15 secondes.

**Comment le proxy choisit le récepteur.** Chaque récepteur est un serveur complet à lui seul, avec son propre SDR, sa configuration et son port interne ; `proxy.py` lit `receivers.toml` et envoie chaque requête à l'un d'eux. Il décide d'abord par `?rx=<id>` dans l'adresse (la page l'ajoute à tout ce qu'elle ouvre, pour qu'un onglet reste sur son récepteur), puis par le cookie `rx`, puis par le nom d'hôte si un récepteur le liste sous `hostnames`, et sinon il prend le récepteur par défaut.

**Les démarrer.** `./start-all.sh` démarre chaque récepteur qui a un `launcher` ; réglez le **Default start script** du panneau d'administration sur `start-all.sh`, pour que son Restart et la protection thermique relancent tous les récepteurs et pas seulement le principal. Tant qu'un récepteur est arrêté, son bouton disparaît de la page et revient quand il tourne de nouveau ; avec un seul récepteur en marche, la ligne *Receivers:* disparaît. L'assistant RADE n'appartient qu'au récepteur principal.

**Ce que voient les auditeurs sur chaque récepteur.** Une page sur un second récepteur charge son propre `site_information.json`, donc ses boutons de bande, sa fréquence de départ, sa liste d'utilisateurs et les détails de la station sont les siens, et les fenêtres *Connected Users* et *User Statistics* montrent le récepteur de la page où elles se trouvent. Au-dessus de 30 MHz les S-mètres affichent des unités S VHF (S9 à −93 dBm, la norme de l'IARU Région 1) ; la valeur en dBm n'est jamais changée. Pour un RTL-SDR, `add-receiver.sh` écrit un étalonnage de départ à gain fixe, vérifiez-le donc avec un signal connu et réétalonnez si vous changez le gain.

**Combien en tiennent.** Le logiciel ne fixe pas de limite ; le matériel si. Un RTL-SDR utilise environ 5–10 % d'un cœur et environ 38 Mbit/s d'USB. Tous les appareils USB 2 partagent un bus de 480 Mbit/s, donc trois ou quatre RTL-SDR par bus est un chiffre sûr ; ajoutez-les un par un, et utilisez un hub alimenté au-delà de deux. Un second récepteur large bande concurrence le premier pour l'USB 3, le CPU et le GPU. Les auditeurs coûtent plus que les récepteurs : chacun prend du CPU et de l'envoi sur le récepteur qu'il utilise.

**Pièges.** Deux clés RTL-SDR Blog V4 annoncent le même numéro de série : donnez à chacune le sien avec `rtl_eeprom -s <serial>`, une seule clé branchée à la fois, et nommez-la dans `instance.env`, sinon après un redémarrage elles peuvent échanger leurs récepteurs. Un client KiwiSDR arrive toujours sur le récepteur par défaut, laissez donc `[kiwi_emulation]` désactivé sur les autres. Donnez à chaque récepteur son propre nom dans `[websdr]`, et derrière le proxy réglez `[websdr] public_port` sur le port qu'utilisent les auditeurs, sinon l'annuaire affiche le port interne.

Chapitre complet : [Plusieurs récepteurs](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/MULTI_RECEIVER.md)

### Deux ordinateurs derrière une adresse

Un récepteur sur un deuxième ordinateur du même réseau peut partager l'adresse publique, en http ou en https. En bref :

1. Sur le deuxième ordinateur, dans le `config-….toml` de son récepteur, sous `[server]`, mettez `port=9001`, `host="0.0.0.0"` et `trusted_proxy="<l'adresse locale de l'ordinateur public>"`, et redémarrez ce récepteur.
2. Sur l'ordinateur public, ajoutez à `receivers.toml` un bloc avec `host = "<l'adresse du deuxième ordinateur>"` et son port, puis `sudo systemctl restart phantomsdr-proxy`.

```toml
[[receiver]]
id = "second"
name = "VHF"
host = "192.168.1.20"
port = 9001
```

Laissez `launcher` hors de ce bloc, puisque cet ordinateur ne démarre pas ce récepteur.

3. Sur la box, ne redirigez que le port de l'ordinateur public.

Avec `trusted_proxy`, le deuxième récepteur voit l'adresse et le lieu propres de chaque visiteur, si bien que ses limites par adresse et le Time Limiter fonctionnent, et le panneau de l'ordinateur public liste, déconnecte, bannit et limite dans le temps les auditeurs des deux ordinateurs. Installez la même version de PhantomSDR-Plus sur les deux ; un deuxième ordinateur qui refuse le panneau est signalé sur la page Users avec ce qu'il faut faire.

**Bon à savoir.** Chaque ordinateur garde son propre panneau d'administration ; démarrez, arrêtez et mettez à jour le second récepteur depuis le sien. La page **Users** de l'ordinateur public liste les auditeurs des deux ordinateurs, et sa colonne **RX** dit quel récepteur chacun utilise. RADE, DRM et les statistiques viennent de l'ordinateur public pour les deux récepteurs, et les programmes Kiwi atteignent toujours le récepteur principal. Désactivez les inscriptions aux annuaires du second récepteur dans sa configuration (`register_online=false` sous `[websdr]`, `enabled=false` sous `[websdr.org]`).

| Symptôme | Que vérifier |
|---|---|
| Le bouton du second récepteur manque | le proxy ne liste que les récepteurs qu'il atteint : le second récepteur est arrêté, est lié à `127.0.0.1`, ou un pare-feu bloque son port |
| Tous les auditeurs du second récepteur apparaissent comme Local, ou le quatrième est refusé | `trusted_proxy` y manque, ou n'est pas l'adresse locale de l'ordinateur public |
| Les réglages ont été perdus après `configure-station.sh` sur le second ordinateur | il réécrit `siteIP` : remettez l'adresse publique |

Chapitre complet : [Deux ordinateurs, une adresse](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/TWO_COMPUTERS.md)

### https://

Avec https://, le navigateur affiche le cadenas, et la page obtient sa meilleure voie audio (l'AudioWorklet du navigateur exige une page sécurisée). Il faut un nom DNS et les ports 443 et 80 redirigés vers la station, en plus du 9000. Choisissez https dans les questions de la station, ou sur une station en marche :

```bash
bash setup-https.sh
bash setup-https.sh --status
```

Il installe Caddy, qui obtient un certificat Let's Encrypt gratuit et le renouvelle tout seul, et remet les visiteurs à `proxy.py` sur le port 9014. L'adresse http continue de fonctionner pour websdr.org, les clients Kiwi et les partenaires qui n'ont que http. Une station qui a déjà son propre reverse proxy (nginx, Nginx Proxy Manager, Apache, Traefik) obtient à la place un guide avec `bash configure-station.sh --proxy-guide` : redirigez tout le site vers `http://<cet ordinateur>:9014/`.

**Ce qui change pour les auditeurs avec https.** Les deux adresses continuent de fonctionner : les annuaires et la carte de websdr.org gardent l'adresse http, et le rappel de websdr.org et les clients Kiwi utilisent http. En https le navigateur donne à la page l'AudioWorklet, un chemin audio plus stable. Les partenaires de réception en diversité qui n'offrent que du http simple (la plupart des stations PhantomSDR+ et tous les KiwiSDR) ne peuvent pas être ouverts directement depuis une page sécurisée, donc la page les atteint via le relais de la station elle-même ; gardez le relais actif et vérifiez-le avec `https://<votre nom>/relay/status`. Via le relais, le partenaire voit l'adresse de votre station, donc un partenaire avec une limite par adresse compte ensemble tous vos auditeurs relayés. Pour le pilotage du poste, Chrome et Edge demandent une fois l'autorisation d'atteindre les appareils de l'ordinateur de l'auditeur ; la refuser désactive seulement TCI-CAT.

**Seulement à la maison.** Sans nom DNS, `bash setup-https.sh --lan` laisse Caddy émettre son propre certificat pour l'adresse locale de l'ordinateur. Les navigateurs préviennent la première fois : acceptez-le, ou lancez `sudo caddy trust` sur l'ordinateur du récepteur et importez le certificat racine de Caddy sur les autres.

Chapitre complet : [Accès sécurisé (HTTPS)](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/HTTPS.md)

## 8. Garder la station à jour

### Depuis le panneau d'administration

La carte **UPDATES** du Dashboard signale quand GitHub a une version plus récente, met à jour dans sa propre fenêtre avec une barre de progression (**⬆ SOFTWARE UPDATE…**), affiche le journal et peut revenir à la version précédente (chapitre 5).

### En ligne de commande

```bash
cd ~/PhantomSDR-Plus
bash update.sh
```

Il télécharge la version publiée, la compare à la vôtre et affiche un rapport, puis demande **Update these files now?** : ENTRÉE veut dire non, et rien n'est écrit. Répondez `y` et il :

1. arrête les récepteurs, le panneau, le proxy et le relais de cette installation,
2. sauvegarde chaque fichier qu'il va remplacer dans une archive datée dans `update-backups/`,
3. écrit les nouveaux fichiers,
4. redémarre le panneau d'administration, le proxy et le relais, pour que la fenêtre de mise à jour du panneau suive la suite,
5. ne recompile que ce qui a changé : le serveur, la page web ou les deux,
6. redémarre exactement ce qu'il a arrêté, chaque récepteur comme lui-même.

Trois sortes de fichiers sont traitées différemment :

| Fichiers | Ce qui se passe |
|---|---|
| `station.conf`, les `config-….toml` des récepteurs, `markers.json`, `admin_config.json`, `autorun.json`, `frontend/site_information.json`, `frequencylist/`, l'historique du chat, les journaux | **jamais touchés** |
| les scripts de démarrage, `stop-websdr.sh`, les installateurs, `recompile.sh`, `proxy.py`, `admin_server.py`, `frontend/src/bands-config.js` et d'autres fichiers qu'un sysop peut modifier | mis à jour si vous ne les avez jamais modifiés ; **il demande** si vous l'avez fait |
| tout le reste | mis à jour |

Pour un fichier que vous avez modifié, vous choisissez **[K]eep mine** (garder le vôtre), **[u]pstream** (le nouveau ; le vôtre va dans la sauvegarde) ou **[b]oth** (le nouveau est écrit à côté du vôtre en `.new`). Un fichier identique à une version publiée antérieure est simplement plus ancien et se met à jour sans question. Rien n'est jamais supprimé.

### Annuler une mise à jour, et d'autres options

```bash
./update.sh --restore LAST        # revenir à la version d'avant la dernière mise à jour
./update.sh --check               # rapport seul, pour cron (sortie 10 = mise à jour en attente)
./update.sh --apply --yes         # ne demande jamais ; chaque fichier modifié est gardé
./update.sh --from FILE|DIR       # depuis un .zip/.tar.gz ou un dossier téléchargé, sans réseau
./update.sh --ref v6.6.0          # une étiquette, branche ou commit au lieu de la version actuelle
```

Une ancienne installation sans `update.sh` le récupère une fois :

```bash
curl -fLO https://raw.githubusercontent.com/sv1btl/PhantomSDR-Plus/main/update.sh
```

Si la recompilation d'une très ancienne installation s'arrête sur une erreur du compilateur ou de meson, il lui faut des bibliothèques système plus récentes : relancez `./install.sh` ; votre configuration est conservée. Les décodeurs RADE se mettent à jour avec `./install_rade.sh` (ou `./update_rade.sh` pour V2 seul).

Chapitre complet : [Guide d'installation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/INSTALLATION.md)

## 9. Écouter — la page du récepteur

### Premiers pas

Ouvrez l'adresse de la station dans un navigateur, appuyez sur le bouton de démarrage et **cliquez sur un signal** dans la cascade : le récepteur s'y accorde et l'audio démarre. Tapez une fréquence, ou utilisez les boutons de bande. La cascade montre la fréquence en horizontal et le temps vers le bas ; le bleu foncé est le bruit de fond, le vert et le jaune des signaux faibles à moyens, l'orange, le rouge et le blanc des signaux forts.

### La page

Sous l'en-tête (nom et liens de la station, recherches de fréquences, **Open Additional Info**) se trouvent le spectre et la cascade, avec le plan de bandes en bas. En dessous, trois panneaux : **Audio & Buffer** (volume, squelch, AGC, filtres de bruit, modes, bandes) à gauche ; l'affichage de fréquence, le S-mètre, l'accord fin, les filtres IF, les pas d'accord et **Decoders** au centre ; **Waterfall Controls** (Min/Max, zoom, palette, Auto Adj., 3D, signets) à droite. Dans une fenêtre de 640 à 1379 pixels de large, toute la page de bureau est réduite pour tenir ; les fenêtres plus étroites empilent les panneaux.

### S'accorder

| Comment | Ce que ça fait |
|---|---|
| **Clic** sur la cascade | s'accorde à cet endroit ; **glisser** déplace la vue |
| **Molette** sur la cascade | zoome ; avec **Ctrl** ou **Maj** elle accorde |
| **Taper une fréquence** | cliquez sur la case noire de la fréquence : un pavé numérique s'ouvre ; tapez puis appuyez sur **kHz** ou **MHz** (au clavier, Entrée veut dire kHz, `M` MHz) |
| **Chiffres** de l'affichage | placez la souris sur un chiffre ; la molette ou le clic gauche l'augmente, le clic droit le diminue, selon sa propre position |
| **Flèches** | Haut/Bas ±10 Hz, Gauche/Droite ±100 Hz ; avec **Maj** ±1 kHz / ±10 kHz, avec **Ctrl** ±100 kHz / ±500 kHz |
| **Boutons de bande** | montrent toute la bande avec sa propre luminosité et son contraste, et reviennent à la dernière fréquence utilisée ; un deuxième clic va à la fréquence par défaut de la bande |

Une fréquence tapée amène sa bande comme le ferait son bouton, et le mode suit le plan de bandes. Une fréquence que seul un autre récepteur de la station couvre ouvre ce récepteur, déjà accordé. **Échap** ferme toute fenêtre ouverte.

### Le scanner

Sur la ligne **Fine Tuning**, **◀ ▶** balaient vers le bas ou vers le haut et s'arrêtent sur le premier canal qui monte d'un nombre de dB choisi au-dessus du bruit de la bande ; **■** arrête ; **⊘** exclut un canal (un birdie ou une porteuse permanente). Ses réglages : **Range** (la bande, ou exactement ce que montre la cascade), **Scan** (chaque canal, ou sauter les vides en lisant le spectre), **Stop at** (dB au-dessus du bruit ; regardez le chiffre en direct sur le bouton pour le choisir), **Resume after** et **Max stay**. Le pas suit le mode : 1 kHz en SSB, 0,1 kHz en CW, 5 kHz en AM, 9 ou 10 kHz en ondes moyennes.

Le texte avant les flèches montre ce que fait le scanner : `Scanner` au repos, la fréquence atteinte pendant le balayage, `◉ 3s` pendant le compte à rebours avant de reprendre, `◉ 30·22s` tant que le canal est encore occupé, et `◉ hold` quand il restera là. Le bouton du seuil (par exemple `30 dB · 4 ▾`) montre à côté du seuil le niveau mesuré à l'instant et ouvre les réglages :

| Réglage | Ce qu'il fait |
|---|---|
| **Range** | *Scan Band* balaie la bande où commence le balayage ; *Scan Visible* balaie exactement ce que montre la cascade et la suit si vous zoomez ou faites glisser |
| **Scan** | *Every channel* accorde et écoute chaque canal tour à tour ; *Skip empty* lit le spectre et saute directement aux signaux |
| **Stop at** | de combien un canal doit dépasser le plancher de bruit de la bande pour arrêter le balayage, en dB ; le plancher est suivi en permanence, donc un seul réglage vaut de jour comme de nuit |
| **Resume after** | combien de temps un canal doit rester silencieux avant que le balayage reprenne ; les pauses de la parole ne le relancent pas ; *Hold* reste jusqu'à ce que vous appuyiez sur un bouton |
| **Max stay** | repart après ce temps même si le signal est toujours là, pour qu'une porteuse permanente ne retienne pas le balayage indéfiniment |

Un canal vide n'affiche pas 0 dB : observez un moment la valeur en direct et placez le seuil au-dessus. Le pas suit le mode, 1 kHz en BLU, 0,1 kHz en CW, 5 kHz en AM, 9 ou 10 kHz en ondes moyennes et 9 kHz en grandes ondes, et les arrêts tombent sur la grille des canaux. Au bord de sa plage, le balayage repart de l'autre côté et continue. Les réglages et les canaux exclus sont retenus par votre navigateur.

### Modes

| Mode | Pour |
|---|---|
| **AM** | radiodiffusion AM, aviation ; un deuxième appui sur AM donne **SAM**, l'AM synchrone accrochée à la porteuse |
| **QUAM** | AM stéréo C-QUAM ; l'étiquette passe au vert quand le pilote stéréo est trouvé |
| **USB**, **LSB** | phonie radioamateur (USB au-dessus de 10 MHz, LSB en dessous) et modes numériques (USB) |
| **CW**, **CW-L** | code Morse, côté haut ou côté bas |
| **FM** | FM étroite : relais et phonie VHF, canaux de 12,5 kHz au-dessus de 30 MHz |
| **WBFM** | radiodiffusion FM large bande |
| **IQ** | le signal brut (12 kHz, ou 24/48 kHz si la station le permet), pour l'enregistrement ou un autre logiciel, avec démodulateurs optionnels |
| **AUTO**, **PACE**, **NORA**, **MOND**, **RADE2**, **RADE1** | voix numérique : PACE V1, NORA V2, Mondrian et FreeDV RADE (chapitre 11) |

Changez la largeur de bande en faisant glisser les bords de la bande passante sur la cascade, ou dans la fenêtre **IF Filters**. Choisir un mode numérique fixe à la fois la bande latérale et la bande passante.

### Réglages audio

- **AGC** : **Auto** (par défaut), **Fast** (sans maintien, récupère en environ 0,3 s), **Medium** (maintient 0,25 s, récupère en environ 1,2 s) ou **Slow** (maintient 1 s, récupère en environ 3 s). Tous donnent le même volume ; ils diffèrent par la vitesse à laquelle le gain revient quand un signal faiblit. En AM, l'AGC suit la porteuse, en FM le gain est fixe. Tant qu'un décodeur est ouvert, l'AGC reste sur Slow.
- **NR** : réduction de bruit pour le souffle continu, environ 10–12 dB de bruit en moins entre les mots ; les tonalités CW sont protégées.
- **NB** : suppresseur de parasites pour les claquements, crépitements, bruits d'allumage et de lignes électriques ; les filtres du ronflement 50/60 Hz vont avec lui.
- **NS** : suppression lente et régulière du souffle de la bande en USB, LSB et AM.
- **AN** : notch automatique : retire sifflements et porteuses, plusieurs à la fois, même s'ils dérivent.
- **SQL** : squelch. En FM il s'active tout seul, 2 dB au-dessus du bruit du canal.
- **CTCSS** : squelch par tonalité pour la FM, avec *Any tone* et les 49 tonalités normalisées ; sa ligne *Heard:* montre la tonalité du canal.
- **AI** : débruitage de la voix RNNoise dans votre propre navigateur pour la phonie USB, LSB, AM et SAM, avec un curseur d'intensité : environ 10 dB de souffle en moins à 50 %, jusqu'à environ 20 dB à 100 %.

Les filtres se combinent librement et n'atteignent jamais les décodeurs. NR et NS ajoutent chacun environ 40 ms de retard, AI environ 50 ms.

- **Buffer** : si l'audio se coupe, montez le tampon d'un cran (1 à 6) ; sur une bonne connexion filaire, gardez-le bas pour moins de retard.
- **Volume** : le curseur est mémorisé ; **Mute** coupe le son de la page.

### Le S-mètre

L'instrument analogique ou numérique affiche les unités S et les dBm, avec le SNR et le bruit de fond (NF). Un clic sur l'instrument analogique change son aspect (métal sombre, gris clair ou ambre vintage). La fenêtre **Peak** montre le niveau le plus fort du dernier instant ; sur l'instrument analogique, une deuxième aiguille bleu clair tient chaque pointe une seconde, sur le numérique le segment de la pointe reste allumé, blanc jusqu'à S9 et rouge au-dessus. Le maintien des pointes est actif par défaut ; un clic sur **Peak** le coupe. Au-dessus de 30 MHz, l'instrument suit l'échelle VHF de la Région 1 de l'IARU (S9 = −93 dBm au lieu de −73 dBm).

### La cascade

- **Zoom** : un curseur de ×1 (tout le récepteur) à ×20 (quelques kHz) ; **In**, **Out**, **Max**, **Min**. **To Band** montre toute la bande où vous êtes, avec 5 kHz de marge.
- **Min** et **Max** : luminosité et contraste ; **Auto Adj.** les règle pour vous à partir du bruit sur toute la vue, pour faire ressortir les signaux faibles.
- **3D** : le spectre en relief des dernières secondes ; clic pour accorder, glisser et zoomer comme d'habitude ; **⚙** règle l'angle et la profondeur.
- **Marqueurs d'activité** : un interrupteur dans le coin du spectre marque les signaux SSB (vert), CW (jaune) et numériques (magenta) dans les bandes amateur ; un clic sur l'un l'accorde.
- **Marqueurs** : les étiquettes de la station (jaunes, ou aux couleurs du sysop) et la grille de radiodiffusion HFCC ; un clic accorde et, sur un mode numérique, démarre son décodeur.
- **Ligne du curseur** : une ligne jaune pointillée suit la souris sur le spectre et la cascade, avec la fréquence en MHz.

### L'analyseur audio et les rapports

**Show** ouvre un analyseur de l'audio que vous entendez, avec une grille en dB, le maintien des pointes, le cadran marqué en cyan et des repères pour les largeurs de bande recommandées (SSB 300–2700 Hz, ESSB 50–4000 Hz, CW, AM). En dessous, en USB et LSB, un **rapport audio SSB** juge une station qui parle sur 20 secondes : équilibre tonal par rapport à une référence choisie, compression, ronflement secteur, porteuse résiduelle, bande latérale opposée et largeur occupée, chacun avec un point vert, ambre ou rouge. En AM, C-QUAM et FM, un rapport juge le taux de modulation, l'équilibre des bandes latérales, l'excursion, le décalage et la largeur occupée sur le spectre RF.

### Encore sur la page

- **Votre nom ou indicatif** : jusqu'à 10 caractères, à côté de **Open Additional Info** ; montré aux autres auditeurs, sur vos lignes de chat et sur votre étiquette dans la cascade. Laissez-le vide pour rester anonyme. L'adresse IP d'un auditeur n'est jamais montrée aux autres.
- **Users** : qui écoute, d'où, sur quelle fréquence, dans quel mode et avec quel décodeur ; **Tune** vous met sur ce qu'il entend. La voix numérique (PACE, NORA, Mondrian, RADE) est suivie aussi.
- **Chat** : avec les autres auditeurs ; **↪ Reply** répond à un message, et une fréquence dans un message est un lien qui s'y accorde.
- **Bookmarks** : enregistrez des fréquences avec un nom et une étiquette affichée sur la cascade ; exportez-les et importez-les en fichier pour les partager.
- **EiBi** : cherche dans la grille mondiale de radiodiffusion EiBi par station, langue, zone visée, bande, fréquence et heure ; un clic sur une ligne l'accorde, et les modes numériques démarrent leur décodeur.
- **Propagation** : conditions des bandes de 160 m à 6 m pour l'emplacement de ce récepteur, à partir de données en direct de ionosondes et de données solaires, sur un globe.
- **Enregistrement** : **Audio**, ou **Video** avec le spectre et la cascade ; **Plotter** trace la force du signal en courbe continue et l'enregistre en image.
- **Thème clair** : le bouton soleil/lune bascule entre une page claire et une page sombre.
- **Déconnexion** : le bouton ⏻ après le bouton soleil/lune (dans l'en-tête sur `/mobile`) quitte le récepteur aussitôt et libère votre place, ou règle une minuterie de sommeil de 15, 30, 60 ou 90 minutes ; **Connect again** vous ramène.
- **Receivers** : sur une station à plusieurs récepteurs, un bouton chacun, et **Show All** pour leurs bandes en direct.

### Sur un téléphone

- **`/mobile`** : une page simplifiée sans cascade, avec environ moitié moins de données : saisie de fréquence, pas, modes, S-mètre, bandes, signets, utilisateurs et chat.
- **La vue étendue** : la page complète en mise en page téléphone, avec la cascade ; la fréquence accordée reste au milieu, et glisser le doigt sur la cascade tourne la fréquence comme un bouton.

La fréquence et le mode vous suivent entre les deux vues et dans la barre d'adresse, si bien qu'un rechargement ou un lien partagé ramène au même signal.

On passe de l'une à l'autre avec les boutons en bas de `/mobile` (**Mobile extended view**, **Full desktop view**) et le bouton **Simplified mobile** dans la vue étendue. Dans la vue étendue, un toucher, des chiffres tapés, un bouton de bande ou un lien déplacent la vue pour centrer la nouvelle fréquence, au zoom choisi. La barre d'adresse suit votre accord, donc recharger la page, la mettre en favori ou envoyer le lien à quelqu'un ramène exactement à cette fréquence ; une fréquence hors de la plage du récepteur est ramenée au bord le plus proche, de sorte qu'un vieux lien ne vous laisse jamais hors bande.

Le mode suit le plan de bandes sur les deux pages : accordez dans un segment marqué AM, LSB, USB ou CW et le récepteur passe dans ce mode. Un mode choisi à la main reste tant que vous vous déplacez dans le même segment, et hors des bandes définies votre mode n'est pas touché. Un décodeur de voix numérique en marche garde le récepteur, donc accorder ne l'interrompt pas. Quand la vue vers laquelle vous passez n'a pas d'équivalent pour votre mode, c'est le plan de bandes qui le choisit ; SAM sur la page simplifiée devient AM avec le détecteur synchrone dans la vue étendue, et inversement.

`/mobile` a les onglets **Audio**, **Bands**, **Marks** (signets), **Users**, **Chat** et **Div** (réception en diversité), le bouton **⏻ Disconnect** avec la minuterie de sommeil, et sur une station à plusieurs récepteurs une seconde rangée de boutons de récepteur dans sa barre du haut. Sur une connexion mobile lente, ajoutez `?diag=1` à l'adresse pour voir le retard et l'état du tampon.

### Clavier et lecteurs d'écran

La page fonctionne avec NVDA, JAWS, Narrator, VoiceOver, TalkBack, Orca et ChromeVox ; chaque commande a un nom parlé et les fenêtres prennent et rendent le focus. Raccourcis qui marchent partout : **Alt + Maj + F** dit la fréquence, le mode et la largeur de bande ; **Alt + Maj + S** la force du signal, le SNR et la pointe ; **Alt + Maj + R** lit à voix haute le texte des décodeurs ; **Alt + Maj + C** lit les nouveaux messages du chat ; **Alt + Ctrl** ouvre le pavé numérique ; **Alt + Maj + D** ouvre la déconnexion et la minuterie de sommeil ; **Alt + Maj + H** dit les raccourcis. Les touches **l**, **u**, **a**, **q** et **f** changent le mode.

**Toutes les touches d'accord.** Les flèches accordent depuis n'importe où sur la page :

| Touches | Haut / Bas | Gauche / Droite |
|---|---|---|
| flèche seule | ±10 Hz | ±100 Hz |
| **Shift** + flèche | ±1 kHz | ±10 kHz |
| **Ctrl** (ou **Cmd**) + flèche | ±100 kHz | ±500 kHz |
| **Shift + Ctrl** + flèche | ±1 MHz | ±10 MHz |

**Ctrl droit** supprime la fraction et accorde sur le kHz entier égal ou inférieur à la fréquence. Dans la zone du chat, et chaque fois qu'un curseur, une liste ou un champ de texte a le focus, les flèches agissent sur cette commande. Sur l'affichage de fréquence, placez la souris sur un chiffre et faites tourner la molette, ou cliquez à gauche pour l'augmenter et à droite pour le diminuer, selon la valeur du chiffre. La molette sur la cascade zoome ; avec **Ctrl** ou **Shift** elle accorde, et avec **Shift + Ctrl** elle se cale sur le kHz entier le plus proche. **Échap** ferme la fenêtre surgissante ouverte, celle du dessus d'abord.

**Le pavé numérique.** Un clic dans le cadre noir de la fréquence, hors des chiffres et de l'instrument analogique, l'ouvre. Tapez la fréquence sur ses touches ou au clavier (`.` ou `,` pour la virgule) et appuyez sur **kHz** ou **MHz** ; au clavier, Entrée signifie kHz et `M` MHz. Ainsi `7100` + kHz accorde sur 7,100 MHz et `14.2` + MHz sur 14,200 MHz. **C** efface, **⌫** supprime le dernier chiffre, et Échap ferme le pavé sans accorder.

**Ce que le lecteur d'écran dit de lui-même.** Les deux interrupteurs de lecture (décodeurs et chat) restent désactivés jusqu'à ce que vous les activiez, et le navigateur s'en souvient. Après un accord aux flèches ou un changement de mode, la nouvelle fréquence et le mode sont annoncés dès que les touches s'arrêtent. Sont dits une fois, d'eux-mêmes : un indicatif que lit le décodeur RADE, le conseil de RADE V2 indiquant qu'un bouton **Tune up / Tune down 62 Hz** est apparu, et l'avertissement d'inactivité (appuyez sur une touche pour rester connecté). En QUAM le bouton du mode dit quand le pilote stéréo est trouvé, en SAM quand il est verrouillé. Avec NVDA ou JAWS, les touches de mode à une lettre demandent le mode focus (NVDA + Espace). Sur un Mac, Alt est la touche **Option**. Sur un téléphone, utilisez `/mobile` : ses commandes disent leur nom et laquelle est choisie, et les nouveaux messages du chat sont lus tant que l'onglet Chat est ouvert.

### Les commandes de bruit en détail

**NR**, **NB**, **NS** et **AN** sont des interrupteurs distincts, chacun pour un autre type de bruit, et ils se combinent librement. Aucun n'atteint les décodeurs, réglez-les donc uniquement à l'oreille.

- **NR** estime le bruit dans chaque partie du spectre audio et baisse ces parties, en laissant ce qui dépasse du bruit. Les tons stables comme une note CW ou une porteuse sont reconnus comme du signal et conservés. En général le bruit entre les mots baisse de 10 à 12 dB, alors qu'une parole forte perd bien moins de 1 dB.
- **NB** surveille l'enveloppe du son et ne coupe que les échantillons qui jaillissent très au-dessus, environ une milliseconde par craquement, avec une entrée et une sortie douces pour que la coupure elle-même ne claque pas. Les filtres de ronflement secteur 50 Hz et 60 Hz suivent ce bouton.
- **NS** mesure pendant plusieurs secondes le plancher de bruit propre à la bande et applique une réduction fixe à tout ce qui se trouve à ce plancher, plus profonde dans les fréquences audio hautes que dans les basses. Là où NR réagit d'instant en instant, NS est lent et stable : il baisse le souffle sans le son « sous l'eau » d'une forte réduction de bruit. Il ne fonctionne qu'en USB, LSB et AM, et mesure de nouveau après chaque accord ou changement de mode.
- **AN** trouve et retire de lui-même les tons stables, plusieurs à la fois, et garde sous encoche même un ton qui dérive. Il est contourné en CW, où le signal voulu est lui-même un ton stable.

NR et NS ajoutent chacun environ 40 ms de retard (environ 80 ms ensemble) ; NB et AN n'en ajoutent pas.

**SQL** a trois réglages : **Off** (joue toujours), **Auto** (fixe le seuil lui-même) et manuel, avec le curseur. En FM il s'active de lui-même 2 dB au-dessus du bruit du canal ; si une station est déjà sur la fréquence, il reste ouvert jusqu'à ce que le canal se taise et ne fixe le seuil qu'alors, pour ne rien couper de ce que vous écoutez. Un autre mode le désactive de nouveau, sauf si entre-temps vous avez appuyé sur SQ ou bougé son curseur. Tant que SQ est désactivé, son seuil s'affiche en gris.

**AI** utilise RNNoise, un petit réseau neuronal entraîné sur la voix, entièrement dans votre navigateur : rien n'est envoyé nulle part et le récepteur ne travaille pas davantage. Le premier clic charge le module (environ 1,3 Mo) et le bouton pulse pendant le chargement. Le curseur fixe la force de son action quand quelqu'un parle (50 % par défaut) ; entre les mots il travaille plus fort de lui-même. L'indication AI sous la fréquence s'allume en cyan quand il agit et reste à demi éteinte dans les modes où il n'agit pas (CW, FM, les modes de données et C-QUAM). Sur les stations faibles, en dessous d'environ +6 dB de SNR, il lisse ses décisions pour que la parole ne sonne pas « mouillée » ; si un signal très faible sonne encore traité, baissez le curseur.

### Tampon et retard

Le son arrive au navigateur en petits paquets d'environ 35 ms chacun, et le navigateur en garde un peu en réserve pour qu'un paquet en retard ne laisse pas de trou. Cette réserve est le **tampon**, et c'est l'essentiel du retard entre le récepteur et votre haut-parleur. Le bouton au symbole réseau augmente le tampon d'un cran par clic et devient vert au-dessus du cran le plus bas ; le curseur à côté choisit un cran de 1 à 6. Le cran le plus bas convient à une connexion filaire ; les téléphones commencent au cran 2, et en Wi-Fi domestique le retard est typiquement d'environ 100 à 150 ms. Pour voir comment se comporte votre connexion, ouvrez la page avec `?diag=1` ajouté à l'adresse : `/mobile` montre alors le retard, l'irrégularité de la connexion et l'état du tampon, et la page de bureau écrit la même ligne dans la console du navigateur (F12) toutes les dix secondes.

### Les modes en détail

- **SAM.** Une seconde pression sur **AM** donne l'AM synchrone ; l'indication devient jaune. Une ligne comme `SAM +3.2 Hz · 97%` montre à quelle distance du cadran se trouve la porteuse de la station et à quel point le détecteur est verrouillé : jaune à partir de 85 %, gris en dessous de 60 %. Une station sur sa fréquence nominale affiche quelques dixièmes de hertz ; un chiffre plus grand est le décalage propre de la station. Une troisième pression revient à l'AM simple.
- **QUAM.** La stéréo commence environ deux secondes après l'accord, quand le pilote 25 Hz de la station est présent et propre. Deux décodeurs tournent côte à côte, l'un pour la meilleure séparation tant que la porteuse est stable et l'autre plus robuste pendant le fading, et le récepteur passe de l'un à l'autre de lui-même ; le pilote est filtré du son. Le son reçoit un léger relevé des aigus d'environ 2 dB à partir de 2 kHz, et au-dessus d'environ 3,7 kHz les aigus passent en mono, car là la différence stéréo d'une station en ondes moyennes est surtout du bruit. En AM et QUAM le curseur de volume cesse de monter vers 60 % : le son de radiodiffusion est déjà compressé et atteint là son plein niveau. C-QUAM est le seul mode transmis en Opus (stéréo, 320 kbit/s, réglé pour la musique) ; tous les autres arrivent en FLAC sans perte.
- **FM** s'ouvre sur 10 kHz de large sous 30 MHz et sur le canal de 12,5 kHz au-dessus ; un récepteur qui envoie un son de 12 kHz démodule 11,96 kHz de ce canal, ce qui contient un signal FM complet de 12,5 kHz.
- **CW** s'ouvre sur 250 Hz de large. La fenêtre **IF Filters** a des boutons **100 Hz** et **250 Hz** ; à 100 Hz le signal doit être accordé à environ ±50 Hz près. **CW-L** prend le ton sous la porteuse ; la page de bureau n'a pas de bouton pour cela, mais `/mobile` en a un, et un lien peut le nommer. Les liens écrits pour KiwiSDR ou UberSDR fonctionnent aussi : `modulation=CWU` ouvre en CW et `modulation=CWL` en CW-L.

### IQ : enregistrement et démodulateurs

**IQ** envoie 12 kHz de la bande centrés sur le cadran, I à gauche et Q à droite, comme le joue un KiwiSDR. Cela sonne comme un souffle, car c'est le signal avant toute démodulation. Il est toujours envoyé sans perte (FLAC), car l'Opus détruirait la phase entre les deux canaux. Le niveau suit la bande : le bruit reste vers −45 dBFS et une station forte est amenée vers −20 dBFS. NR, NB, NS, AN, AI et le squelch n'agissent pas, et choisir IQ arrête tout décodeur en marche. **Audio** sous *Recording Options* l'enregistre ; **Download IQ** sauvegarde alors un fichier WAV (stéréo 16 bits) nommé par exemple `PhantomSDR_20261026_031500Z_6030000Hz_IQ.wav`, que HDSDR, SDR#, SDRuno et SDR++ ouvrent déjà accordé.

Là où la station le propose, **Width** a aussi **24 kHz** et **48 kHz** : 24 kHz couvrent les modes larges de DRM ou une station avec ses deux voisines, 48 kHz un groupe de stations de radiodiffusion ou toute une sous-bande CW. Un IQ plus large coûte à la station plus d'envoi (environ 0,7 Mbit/s à 24 kHz et 1,4 Mbit/s à 48 kHz, contre 0,35 Mbit/s à 12 kHz), donc la station décide combien d'auditeurs peuvent l'avoir en même temps ; quand toutes les places sont prises vous restez à 12 kHz et la page redemande toutes les 30 secondes.

Le panneau **IQ Demodulators** fait tourner jusqu'à six récepteurs sur l'I/Q dans votre navigateur, sans réaccorder le récepteur. Chaque ligne a son mode (USB, LSB, CW, AM, DSB, FM), sa fréquence avec des boutons 100 Hz et 10 Hz, une barre de niveau, **M** pour couper et un bouton pour la retirer ; la ligne choisie a aussi **Width**, **Volume** et **Pan**. **DSB** suit la porteuse de lui-même, de sorte que la DSB à porteuse supprimée et l'AM restent propres et stables. Un exemple : une station DX qui travaille en split, avec un démodulateur LSB sur le DX à gauche et un sur les appelants quelques kHz plus haut à droite.

### Les outils de la cascade en détail

- **Zoom** a 20 crans ; chacun resserre la vue autour du cadran du même facteur, jusqu'à quelques kHz. **To Band** et les boutons de bande déplacent aussi le curseur, donc le mouvement suivant continue le zoom à partir de la vue de la bande.
- **Auto Adj.** transforme le plancher de bruit sur toute l'étendue visible en un fond sombre uniforme, même là où le bruit diffère d'une partie de l'étendue à l'autre, et étire tout ce qui est au-dessus. Tant qu'il est actif, les curseurs Min et Max sont verrouillés et affichent le plancher et le pic mesurés, et l'échelle dB du spectre est masquée, car ses hauteurs sont alors des niveaux ajustés. SERVICES, HF FAX et NAVTEX l'activent pendant qu'ils tournent.
- **3D.** Un clic sur une ligne plus ancienne accorde sur la fréquence de cette ligne, et la fréquence sous la souris donne alors aussi l'âge de la ligne (par exemple `7.074.000 · −6 s`). Les repères de gauche indiquent de combien de secondes une ligne remonte, ceux de droite de combien de dB au-dessus de Min un pic monte. **⚙** règle **Angle** et **Depth**, **Reset** revient aux valeurs par défaut. La vue demande WebGL2 ; un enregistrement vidéo fait pendant qu'elle est ouverte enregistre la vue 3D.
- Les **marques d'activité** apparaissent pour une étendue de 3,5 MHz ou moins. Les signaux sous environ 10 dB de SNR (la BLU faible exceptée), tout ce qui est plus large qu'un canal et une porteuse qui ne s'interrompt jamais pendant 10 minutes sont écartés, et les modes numériques larges comme RADE peuvent apparaître comme de la BLU. Le sysop peut les désactiver, ou choisir les bandes, par récepteur dans **Receivers → ✎ CHANGE SETTINGS**.

### L'analyseur audio en détail

L'axe de fréquence de l'analyseur suit le mode : 0–4,5 kHz en BLU, 0–2 kHz en CW, 0–5,5 kHz en AM et FM, inversé en LSB pour se lire dans le même sens que la cascade. Une ligne cyan marque le cadran (en CW la note de 600 Hz), et sous la souris elle montre à la fois la fréquence audio et la fréquence sur l'air. En AM et FM il montre la station comme elle est sur la cascade, la porteuse au milieu. La ligne sous le spectre donne la largeur occupée (la méthode à −26 dB) avec un verdict : vert dans la norme, ambre large, rouge pour un probable splatter. Tant que l'analyseur est ouvert, la page garde une seconde connexion de cascade, cachée, centrée sur la station, pour que chaque mesure fonctionne à tout zoom ; elle coûte environ 12–14 Ko/s, quelque 45 Mo par heure, donc fermez l'analyseur sur une connexion limitée. Le bouton **Mute** dans son en-tête coupe le récepteur pendant que l'analyse continue, pratique pour vérifier votre propre émission. Dans le rapport BLU, **Store A** garde la forme moyenne de la voix en courbe pointillée pour comparer après que l'autre station a changé quelque chose, et **Generate a listening report** télécharge un fichier HTML avec les verdicts, une image du spectre et les 20 dernières secondes de son. Les mesures sont indicatives : le fading, le filtre et l'AGC les influencent, préférez donc Slow AGC.

### Chat et signets en détail

Dans le chat, **↪ Reply** à côté de l'heure d'un message y répond : une ligne au-dessus de la zone de saisie montre à quoi vous répondez (Échap annule), et la réponse apparaît en retrait sous le message, avec une courte citation. Le serveur garde les 20 derniers messages. Une fréquence dans un message est un lien qui accorde là dans le mode donné avec elle et cadre la bande comme **To Band**.

Un **signet** a un nom et une courte étiquette facultative. Sur la cascade il apparaît comme un fin cadre cyan avec un texte jaune, au-dessus des marqueurs de la station, et son clic a la priorité : il accorde et règle le mode, exactement comme un marqueur. Le crayon modifie un signet, la corbeille le supprime, **Export** enregistre la liste en fichier JSON et **Import** en lit un, pour qu'une liste se partage ou se transporte vers tout autre récepteur PhantomSDR-Plus.

### La page de propagation

**Propagation**, sous **Open Additional Info**, note chaque bande de 160 m à 6 m comme Good, Fair, Poor ou Closed pour cinq distances : jusqu'à 300 km, 300–1000 km, 1000–2000 km, 2000–3000 km et DX au-delà de 3000 km. Les notes viennent des ionosondes les plus proches (foF2 et MUF), de la position du soleil, et des données solaires et géomagnétiques (flux solaire, Kp, rayons X, vent solaire). La carte est un globe centré sur la station : faites glisser pour le tourner, faites glisser avec le bouton droit ou avec Ctrl pour l'incliner, et **2D / 3D** passe à une carte plate. Pour chaque bande ouverte, un anneau pointillé montre où finit sa zone de silence et un anneau plein sa plus grande portée ; un clic sur une bande montre sa propre zone ouverte. Le globe montre aussi les courbes MUF et foF2, le jour et la nuit avec la ligne grise, et chaque ionosonde qui transmet. Il demande WebGL2 et se met à jour toutes les 10 minutes. C'est une estimation pour des trajets depuis ce récepteur, pas un relevé de ce qui est entendu.

Chapitre complet : [Guide de l'utilisateur](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/USER_GUIDE.md)

## 10. Décodeurs

### Démarrer un décodeur

Chaque décodeur tourne dans le navigateur de l'auditeur (DRM et RADE sur le serveur), si bien que chaque auditeur peut décoder un signal différent. Démarrez-en un avec son bouton sur la ligne **Decoders**, ou mettez **Decoder** sur **ON** et choisissez dans la liste. Son panneau s'ouvre sous les commandes ; son bouton à nouveau, ou **— Select decoder —**, l'arrête. Un seul décodeur tourne à la fois ; le capteur QRSS peut tourner à côté.

| Bouton | Décode |
|---|---|
| **FT8**, **FT4**, **FT2** | les modes numériques pour signaux faibles, cycles de 15 / 7,5 / 3,75 secondes |
| **JS8** | les messages clavier de JS8Call |
| **WSPR** | balises de propagation pour signaux faibles, créneaux de 2 minutes |
| **CW** | code Morse, avec un **CW Browser** pour tous les signaux à la fois |
| **FLDIGI** | ALE 2G HAM, RTTY, PSK31/63/125, QPSK, Olivia, Contestia, FST4W, MFSK16/32/64, MSK144, DominoEX, THOR, THROB, Hellschreiber, MT63, Packet et APRS |
| **SSTV** | images de télévision à balayage lent |
| **FAX** | cartes météo par fax HF |
| **NAVTEX** | messages de sécurité maritime |
| **SERVICES** | messages d'avions HFDL, RTTY maritime et météo, DSC, signaux horaires, Selcall, ALE, modems militaires |
| **DRM** | radiodiffusion numérique (chapitre 11) |

Un décodeur en marche garde le mode et la bande passante dont il a besoin pendant que vous changez de fréquence. Cliquer sur un marqueur de fréquence à mode numérique démarre aussi son décodeur. **Decoder ID**, au-dessus des boutons, écoute environ une demi-minute et nomme le mode d'un signal inconnu avec un indice de confiance et les mesures qui le justifient ; **Use** démarre le bon décodeur. Il reconnaît FT8, FT4, JS8, WSPR, CW, NAVTEX/SITOR-B, RTTY, RTTY météo, PSK31, Olivia, fax HF, SSTV et DSC.

### FT8, FT4, FT2 et JS8

| Bande | FT8 | FT4 | JS8 |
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

Fréquences en MHz, cadran en USB. FT2 se trouve quelques kHz au-dessus de FT4 (par exemple 7.052–7.062 et 14.084 MHz). Chaque cycle apporte une nouvelle série de messages ; un long message s'ouvre en entier d'un clic sur sa ligne, et **Farthest** montre la plus grande distance décodée. Ces modes sont étroitement synchronisés : gardez l'horloge de votre ordinateur à l'heure, sinon le décodage échoue.

### WSPR

Fréquences de cadran (USB) : 1.8366, 3.5686, 7.0386, 10.1387, 14.0956, 18.1046 et 21.0946 MHz. Choisir WSPR fixe l'USB et une bande passante de 1350–1650 Hz. Une barre montre le créneau de 2 minutes : cyan pendant la collecte, ambre pendant le décodage, vide en attendant la prochaine minute paire.

### CW et QRSS

La CW se trouve en bas de chaque bande amateur (7.000–7.040, 14.000–14.070, 21.000–21.080 MHz). Démarrer le décodeur passe en CW ; l'interrupteur **Browser — all signals** décode à la fois chaque signal CW entre 200 et 3000 Hz, un par ligne. Le capteur **QRSS** montre des balises CW très lentes sous forme d'image sur plusieurs minutes ; sa liste **Band** accorde les fenêtres connues, la plus active étant 10.140 MHz sur 30 m.

| Bande | Centre de la fenêtre (kHz) |
|---|---|
| 2200 m | 137.70 |
| 630 m | 476.10 |
| 160 m | 1837.90 |
| 80 m | 3569.90 (Knights : 3500.85) |
| 60 m | 5288.55 |
| 40 m | 7039.90 (Knights : 7000.85) |
| 30 m | 10140.00, la plus active |
| 20 m | 14096.90 |
| 17 m | 18105.90 |
| 15 m | 21095.90 |
| 12 m | 24925.90 |
| 10 m | 28125.70 |
| 6 m | 50294.30 |

### FLDIGI

Une fenêtre pour de nombreux modes clavier : choisissez la **Variant** (Amateur RTTY, PSK31·63·125, Olivia/Contestia, FST4W, MFSK, MSK144, DominoEX, THOR, THROB, Hellschreiber, MT63, ALE 2G HAM, Packet, APRS), puis le **Mode** ou la vitesse quand la variante en a plusieurs. Quand elle a des fréquences d'appel, choisissez-en une dans **Known frequency** et appuyez sur **Tune** ; sinon trouvez le signal sur la cascade et utilisez **⟳ Auto-tune Center**. Amateur RTTY, PSK et Olivia ont des **Browsers** qui décodent à la fois chaque signal de la bande passante. Le Packet à 300 Bd est en USB sous 30 MHz ; le 1200 Bd est en FM au-dessus, et APRS montre les stations sur une carte en direct.

| Variante | Centre | Vitesse | Remarques |
|---|---|---|---|
| Amateur RTTY | 1000 Hz | 45,45 Bd, shift de 170 Hz | ITA2 ; **RTTY Browser** |
| PSK31·63·125 (BPSK/QPSK) | 1000 Hz | 31,25 / 62,5 / 125 Bd | Varicode ; **PSK Browser** |
| Olivia / Contestia | 1000 Hz | selon le mode (tonalités / largeur) | FEC robuste ; **Olivia Browser** |
| FST4W | 1500 Hz | T/R 120–1800 s | balises pour signaux faibles |
| MFSK16·32·64 | 1500 Hz | selon le mode | **MFSK Browser** |
| MSK144 | 1500 Hz | T/R 15 / 30 s | diffusion météorique |
| DominoEX, THOR | 1500 Hz | selon le mode | FSK incrémentale |
| THROB | 1500 Hz | 1, 2 ou 4 Bd | paires de tonalités |
| Hellschreiber | 1500 Hz | selon le mode | dessiné comme une image |
| MT63 | 750, 1000 ou 1500 Hz | MT63-500, -1000 ou -2000, entrelacement court ou long | robuste ; MT63-1000 long est le plus utilisé |
| ALE 2G HAM | 1625 Hz | 125 Bd | canaux HFLINK |
| Packet / APRS | tonalités 1200/2200 Hz, ou 1700 Hz à 300 Bd | 1200 ou 300 Bd | AX.25 ; APRS avec carte |

Si le texte RTTY sort illisible, essayez d'abord **Invert mark / space** : le RTTY amateur et Maritime FSK le laissent décoché, le RTTY météo et le Naval RTTY en ont besoin coché (leurs préréglages s'en chargent).

### SSTV, fax HF et NAVTEX

- **SSTV** : images sur 14.230 MHz (la fréquence d'appel principale), 14.233, 21.340, 28.680, et 7.171 et 3.845 MHz en LSB. La bande latérale est choisie pour vous (LSB sous 10 MHz, USB au-dessus) ; laissez **Mode** sur **Auto** pour Martin, Scottie et Robot.

| Mode | Image | Durée |
|---|---|---|
| Martin M1 / M2 | 320×256 couleur | 114 s / 58 s |
| Scottie S1 / S2 | 320×256 couleur | 110 s / 71 s |
| Scottie DX | 320×256 couleur | 269 s |
| Robot 36 / 72 | 320×240 couleur | 36 s / 72 s |

- **HF FAX** : choisissez une station (plus de 20 dans le monde, comme DDH3/DDK3 Allemagne, SVJ4 Grèce, JMH Japon) et une fréquence, et appuyez sur **▶ Tune** ; un tableau **Next Transmissions** décompte jusqu'aux prochaines émissions, en ambre à moins de 3 minutes et en rouge à moins de 30 secondes.
- **NAVTEX** : 518 kHz (international, en anglais), 490 kHz (national) et cinq canaux HF (4209.5, 6314, 8416.5, 12579, 16806.5 kHz) ; appuyez sur **⇒ Tune & Set IF**.

### SERVICES

Une fenêtre pour les services utilitaires, avec une liste **Service** :

- **HFDL** : messages entre avions et stations au sol : positions, texte ACARS, connexions. Choisissez une station au sol et une fréquence, appuyez sur **⇒ Tune & Set IF** et attendez les squitters de 32 secondes. Chaque ligne relie l'avion à FlightAware, et **Map** montre les avions qui ont signalé une position. Bien entendus d'Europe le jour : 17967 et 21955 kHz.
- **Maritime FSK / SITOR**, **Weather RTTY** (le service météorologique allemand, DWD, sur 4583, 7646 et 10100.8 kHz) et **Naval RTTY**.
- **DSC** (appels de navires), **Time Signals** (DCF77, MSF, RWM, WWV, WWVH), **HF Selcall**, **ALE 2G**, **AQC-ALE**, les **modes FSK** SITOR-A, ARQ-E et ARQ-E3, **STANAG 4285**, **MIL-STD-188-110A** et **3G ALE**.

| Service | Ce que vous obtenez |
|---|---|
| Maritime FSK / SITOR | trafic des stations côtières et messages de sécurité : 2174.5 kHz, NAVTEX 518/490 kHz et les canaux SITOR HF (4210 à 26100.5 kHz) |
| Weather RTTY | prévisions du DWD en anglais (4583, 7646, 10100.8 kHz) et en allemand (11039, 14467.3, 147.3 kHz), avec les prochaines émissions |
| Naval RTTY (PBB CARB) | l'émission de disponibilité des canaux de la Marine royale néerlandaise, 18 fréquences de 2474 à 20098 kHz |
| DSC | appels sélectifs numériques des navires : détresse, urgence, sécurité et routine, avec positions |
| Time Signals | date et heure de DCF77 (77.5 kHz) et MSF (60 kHz), WWV/WWVH (2.5–25 MHz) avec DUT1, RWM (4996, 9996, 14996 kHz) synchronisation seule ; une à deux minutes sur un bon signal |
| HF Selcall | appels sélectifs Codan, Barrett et d'autres réseaux terrestres et maritimes (CCIR 493-4) |
| ALE 2G, AQC-ALE, 3G ALE | établissement automatique de liaison des réseaux HF |
| SITOR-A, ARQ-E, ARQ-E3 | modes FSK utilitaires |
| STANAG 4285, MIL-STD-188-110A | modems militaires à tonalité série ; STANAG 4285 trouve tout seul son débit et son entrelacement |

Chaque service fixe son propre mode et son filtre, et a sa propre liste de fréquences connues avec **⇒ Tune & Set IF**.

### Conseils

- Accordez-vous sur la fréquence que propose le panneau du décodeur, dans le mode indiqué ; la plupart des modes numériques utilisent l'USB.
- NR, NB, NS, AN et AI n'atteignent jamais les décodeurs, et les décodeurs continuent de tourner quand la page est muette ; vous pouvez donc couper le haut-parleur et laisser un décodeur ou une capture QRSS collecter.
- **Alt + Maj + R** lit à voix haute le texte décodé.

### Decoder ID en détail

**Decoder ID** est désactivé par défaut et ne coûte rien tant qu'il l'est. Appuyez sur **On** et laissez le signal accordé : pendant une demi-minute il affiche *Listening…* avec une barre de progression, car ses mesures de temps ont besoin de deux cycles FT8 complets, puis il nomme le mode avec un chiffre de confiance, vert au-dessus de 75 %, ambre au-dessus de 50 %, orange en dessous. Prenez une réponse orange comme un indice. À côté figure ce qui a été mesuré : largeur occupée, écart des tons, débit de symboles, durée des salves, la grille UTC qui correspond, et le rapport signal/bruit. **Use** lance le décodeur et prépare le récepteur pour lui ; pour les modes des fenêtres FLDIGI et SERVICES il choisit aussi la bonne variante (RTTY, PSK31 ou Olivia ; Weather RTTY ; DSC). Les candidats suivants viennent après **or** ; un clic en essaie un. Une petite marque signifie que la fréquence accordée est une fréquence d'appel connue pour ce mode, ce qui a compté dans le classement. Decoder ID ne change jamais le décodeur de lui-même, et se coupe dès qu'un décodeur démarre.

### Le grabber QRSS en détail

Le grabber a sa propre section **QRSS** à côté du Spectrogram. **Show** l'ouvre ; choisissez une fenêtre dans **Band** et appuyez sur **Tune**, qui accorde là, passe le récepteur en CW et règle une bande passante juste assez large pour la tranche regardée, de sorte que le cadran indique la vraie fréquence QRSS. **Speed** correspond à la durée du point de la balise ; **Centre** (100–3000 Hz) et **Span** (20, 50, 100 ou 200 Hz, ouvert à 100 Hz) choisissent la tranche ; **Gain** (−10 à +40 dB) éclaircit les traces faibles ; **Color** propose Rainbow, Green et Grayscale ; **Clear** efface l'image. La ligne d'état en dessous donne la résolution utilisée (par exemple `0.183 Hz/bin · 5.5 s window`) et la cadence des colonnes.

Comment le lire : une porteuse stable trace une ligne droite ; le Morse lent la trace en tirets courts et longs, lus de gauche à droite ; des traces courbes ou qui dérivent sont l'oscillateur d'une balise qui chauffe ou refroidit, souvent ce qui permet aux observateurs réguliers de reconnaître une station ; des traits verticaux sur toute la tranche sont des craquements d'électricité statique ou du bruit local. Soyez patient : en QRSS 30 une colonne prend 5,5 secondes, donc un indicatif peut mettre dix minutes ou plus à traverser l'écran. Une large étendue à vitesse lente est la combinaison la plus lourde pour votre ordinateur ; sur un modeste, préférez 50 Hz.

### HF FAX en détail

La plupart des stations de fax utilisent les valeurs par défaut marquées ★ : **LPM** 120 (lignes par minute), **IOC** 576 (indice de coopération) et **Shift** 800 Hz ; ne les changez que pour une station connue pour en utiliser d'autres. Deux voyants sous l'image montrent les tons de début et de fin : **300 Hz phasing** s'allume en cyan au début d'une carte, **450 Hz stop** en rouge à sa fin, et **[PHASING]** dans l'en-tête signifie que le décodeur s'est calé sur une nouvelle carte. L'image défile vers le haut, la ligne la plus récente est donc toujours en bas.

### Bonnes habitudes avec les décodeurs

- FT8, FT4, FT2, JS8 et WSPR dépendent de l'horloge de votre ordinateur, pas de celle de la station : gardez-la synchronisée avec l'heure d'internet (NTP). Une horloge décalée de quelques secondes suffit à arrêter le décodage.
- Les décodeurs continuent de tourner quand la page est coupée ou sous squelch, et les commandes de bruit ne les atteignent jamais. Le seul affichage qui suit ce que vous entendez est l'analyseur audio, fait pour montrer le son filtré.
- Un seul décodeur tourne à la fois, mais le grabber QRSS peut tourner à côté.
- Un décodeur en marche garde son mode et sa bande passante pendant que vous accordez ; quand vous l'arrêtez, le mode et la bande passante reviennent à la valeur du plan de bandes pour la fréquence.
- Quand de nombreux auditeurs décodent en même temps, rien ne ralentit sur la station : les décodeurs travaillent dans le navigateur de chaque auditeur (DRM et RADE sur le serveur).

### Lire la sortie des décodeurs

**FT8, FT4 et FT2.** Chaque cycle apporte un lot de messages. Un message typique, `CQ DX AA1BB FN31`, est un appel CQ de AA1BB depuis le carré FN31, qui demande des stations lointaines. Un message long se termine par « … » : un clic sur sa ligne l'ouvre en entier, un autre le referme. Le champ **Farthest** montre la plus grande distance décodée dans cette session, en kilomètres.

**JS8** a deux listes. Les *messages encore en cours d'arrivée* sont en haut en vert avec un curseur clignotant : un message JS8 peut prendre quatre cycles, une minute entière en vitesse Normal, c'est donc là qu'une phrase se construit. Les *messages complets* remplissent la liste principale avec la fréquence audio, le SNR (dans une largeur de référence de 2500 Hz) et le texte, les indicatifs en vert. `SV1BTL KM17: HB` est un heartbeat, une station qui annonce qu'elle est sur l'air ; `KN4CRD: K0OG SNR -05` est un message dirigé, KN4CRD dit à K0OG qu'il l'entend à −5 dB. Un message grisé et en italique a expiré avant l'arrivée de sa dernière partie : le texte est réel mais peut être tronqué. JS8 a cinq vitesses (Slow 30 s, Normal 15 s, Fast 10 s, Turbo 6 s, Ultra 4 s) ; presque toute l'activité est en Normal, et JS8 est bien plus calme que FT8, donnez-lui donc cinq ou dix minutes sur 7,078 ou 14,078 MHz avant de conclure que quelque chose ne va pas. Laissez **Sync offset** sur **Auto**.

**WSPR.** Chaque spot montre la minute paire UTC, l'indicatif, le carré de l'émetteur, sa puissance en dBm, la fréquence audio exacte dans la bande passante WSPR et le SNR. Le premier créneau commence à la minute paire UTC suivante, donc une courte attente après l'activation est normale, et l'horloge de l'ordinateur doit être à environ une seconde près de l'UTC.

**CW.** L'en-tête du panneau donne le ton du signal en Hz et la vitesse estimée, par exemple `≈ 700 Hz · 22 WPM`, ou *scanning…* tant qu'aucun signal n'est trouvé. Sur un canal vide rien ne s'imprime, car le bruit seul ne donne pas de différence nette entre manipulation et repos. Les vitesses d'environ 8 à 40 WPM sont lues, manipulation Farnsworth comprise, et un signal qui s'évanouit puis revient continue d'être lu. Le curseur **Pitch** règle la note de 500 à 800 Hz (600 Hz tant que vous ne la changez pas), **Save** écrit le texte dans un fichier. Le décodeur préfère un signal propre ; des signaux forts voisins peuvent le troubler. Le **CW Browser** garde le récepteur en USB avec un filtre de 200–3000 Hz pendant qu'il tourne et vous rend votre propre mode et votre filtre quand vous l'arrêtez.

**NAVTEX.** Chaque message est encadré par `ZCZC` et `NNNN`. Les quatre caractères après `ZCZC` donnent la lettre de la station, le sujet (`A` signifie avertissements de navigation) et un numéro d'ordre, donc `ZCZC MA12` est le message 12 de la station M, un avertissement de navigation. Le tableau des horaires montre la lettre de chaque station, sa prochaine émission et un compte à rebours, ambre à moins de 2 minutes et rouge à moins de 30 secondes. Sur 518 et 490 kHz la portée est typiquement de 200 à 400 milles nautiques ; les canaux HF portent bien plus loin.

**SSTV.** La ligne d'état dit ce que fait le décodeur :

| État | Signification |
|---|---|
| `Waiting for VIS / AUTO lock` | à l'écoute ; rien d'identifié encore |
| `Martin M1? verifying sync…` | un candidat est vérifié sur les lignes suivantes |
| `Martin M1 lock (VIS)` | calé grâce à l'en-tête de l'image |
| `Martin M1 lock (AUTO)` | calé grâce au rythme des impulsions de synchronisation |
| `Martin M1 lock (MANUAL)` | lancé avec **⏺ Force** |
| `Candidate rejected (no sync)` | le candidat a échoué ; normal sur du bruit |
| `— sync lost, resetting` | le signal a disparu au milieu d'une image |
| `Frame complete` | l'image entière a été reçue |

Une image bien accordée a ses impulsions de synchronisation à 1200 Hz et son contenu entre 1500 Hz (noir) et 2300 Hz (blanc). Si vous voyez une image sur la cascade mais que le décodeur ne se cale pas (un mode inhabituel, un signal faible, un en-tête manqué), choisissez le mode à la main et appuyez sur **⏺ Force** : l'image commence à votre clic et se cale quand même sur une vraie impulsion de synchronisation s'il en trouve une. Changer de bande latérale à la main efface l'image et recommence.

Chapitre complet : [Décodeurs](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/DECODERS.md)

## 11. RADE et DRM

### FreeDV RADE

**RADE** est la voix numérique de FreeDV : une parole claire tirée de signaux HF faibles, dans environ 1,5 kHz. Les deux versions sont décodées sur le serveur de la station par un petit assistant qu'installe `install_rade.sh` (l'installateur le propose) :

- **RADE2** : RADE V2, le mode stable de FreeDV 3.0 et suivants, toujours en USB. Il continue de jouer jusqu'à environ −6 dB de SNR.
- **RADE1** : RADE V1 ; la première pression en USB, le défaut sur toutes les bandes, comme dans FreeDV ; la deuxième en LSB, pour une station qui émet encore ainsi ; la troisième l'arrête.

Appuyez sur le bouton et accordez la station sur sa fréquence USB (sur 40 m, 7.174 MHz). Le panneau montre quand le décodeur est synchronisé et le rapport signal sur bruit. Avec V2, une indication **Tune up / Tune down 62 Hz** apparaît quand la fréquence est décalée d'une porteuse. Tout autre bouton de mode coupe RADE. La liste **FreeDV Reporter** montre les stations à l'antenne en ce moment ; un clic sur l'une s'y accorde et choisit tout seul la bonne version de RADE. La parole V1 et V2 sort au même niveau. Le panneau affiche aussi les indicatifs lus dans les passages (*Heard INDICATIF · SNR · heure UTC*).

Le sysop tient les décodeurs à jour avec `./install_rade.sh`, `./update_rade.sh` (V2 seul) ou le bouton **SOFTWARE UPDATE** du Dashboard ; System Health montre si V1 et V2 sont prêts. Avec **FreeDV Reporter, receive only** coché dans System Health, la station est inscrite sur qso.freedv.org comme station en réception seule : une ligne pour chaque fréquence où des auditeurs décodent RADE, au plus 4, avec les indicatifs entendus.

Chapitre complet : [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RADE_README.md)

### NORA V2

**NORA V2** est une voix numérique neuronale de Pieter Ibelings, N4IP : de la parole à partir de signaux HF faibles en moins de 1 kHz en USB. Elle est décodée dans votre propre navigateur, pas sur le serveur, la station n'a donc rien à installer pour elle.

Appuyez sur **NORA** à côté du titre Mode (ou choisissez **Nora v2** dans la liste Decoder, après DRM) et accordez-vous sur la fréquence de la station (sur 40 m, 7,177 MHz) ; le décodeur la trouve jusqu'à environ 150 Hz d'écart. La première fois, le navigateur charge le décodeur (environ 7 Mo, gardés pour les visites suivantes). Le panneau montre quand le décodeur est synchronisé, le rapport signal/bruit et les indicatifs entendus. **NORA Map** liste les stations NORA en l'air, d'après hamdv.rfcake.com ; **RADE too**, cochée par défaut, ajoute les stations RADE, et un clic sur une fréquence s'y accorde et lance le bon décodeur.

Avec **NORA map (hamdv.rfcake.com), receive only** cochée sous System Health, la station apparaît sur cette carte comme station de réception seule tant que des auditeurs décodent NORA V2, comme sur FreeDV Reporter. C'est désactivé par défaut et séparé de FreeDV Reporter.

Chapitre complet : [RADE README — NORA V2](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RADE_README.md#nora-v2)

### Mondrian

**Mondrian**, du même auteur, est le mode le plus large : 2,3 kHz en USB (350–2650 Hz), avec un meilleur son quand il y a de la place et un bon signal. Appuyez sur **MOND** à côté de **NORA** (ou choisissez **Mondrian** dans la liste Decoder) et accordez-vous sur la fréquence de la station ; le décodeur la trouve jusqu'à environ 200 Hz d'écart. Il est décodé dans votre navigateur avec les poids de Mondrian Lite (3,2 Mo, chargés une fois) et partage la fenêtre de NORA, la liste **NORA Map** et l'inscription sur la carte.

Chapitre complet : [RADE README — Mondrian](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RADE_README.md#mondrian)

### PACE V1

**PACE V1**, du même auteur, est le mode pour les signaux faibles : une seule porteuse de 600 Hz seulement en USB (1200–1800 Hz), avec laquelle, dans les essais de l'auteur, la plupart des mots passent encore à −8 dB. Appuyez sur **PACE**, le deuxième bouton à côté du titre Mode, après AUTO (ou choisissez **PACE v1** dans la liste Decoder), et accordez-vous soigneusement sur la fréquence de la station ; le décodeur la trouve jusqu'à environ 50 Hz d'écart. Il est décodé dans votre navigateur avec les poids de l'auteur (6,9 Mo, chargés une fois) et partage la fenêtre de NORA, la liste **NORA Map** et l'inscription sur la carte (mode PACEV1).

Chapitre complet : [RADE README — PACE V1](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RADE_README.md#pace-v1)

### AUTO

**AUTO**, le premier bouton à côté du titre Mode (aussi sur `/mobile`), lance lui-même le bon décodeur de voix numérique. Il regarde les stations que la NORA map et FreeDV Reporter signalent à moins de 300 Hz de la fréquence (lignes mises à jour dans les 15 dernières minutes ; `/mobile` n'utilise que la NORA map), préfère la station qui émet maintenant ou le plus récemment, lance son décodeur et s'accorde sur la station. Un accord à la main à moins de 300 Hz est ramené sur la station ; quand rien n'est signalé, le récepteur passe en USB et le bouton devient orange. Une station un peu décalée est reçue là où elle est, pour ce passage seulement : la fréquence affichée ne bouge pas. Appuyez de nouveau sur **AUTO** pour l'arrêter ; le décodeur continue.

Chapitre complet : [RADE README — AUTO](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RADE_README.md#auto)

### Choisir un mode de voix numérique

| Mode | Largeur en USB | Décodé | Trouvé hors accord | Idéal pour |
|---|---|---|---|---|
| **RADE V1** | environ 1500 Hz (filtre 700–2200 Hz) | sur le serveur | se cale en environ 1,5 s | les stations FreeDV de la plupart des opérateurs |
| **RADE V2** | environ 800 Hz (filtre 1040–1930 Hz) | sur le serveur | environ ±30 Hz ; à une porteuse près, le panneau donne un conseil de 62 Hz | les signaux faibles, jusqu'à environ −6 dB de SNR |
| **NORA V2** | environ 800 Hz (1100–1900 Hz) | dans le navigateur | environ ±150 Hz | une parole étroite et robuste |
| **Mondrian** | 2,3 kHz (350–2650 Hz) | dans le navigateur | environ ±200 Hz | le meilleur son, quand il y a de la place et un bon signal |
| **PACE V1** | 600 Hz (1200–1800 Hz) | dans le navigateur | environ ±50 Hz | les signaux les plus faibles, la plupart des mots encore à −8 dB |

Tous se reçoivent en bande latérale supérieure ; seule une station RADE V1 qui émet encore en LSB demande une seconde pression sur **RADE1**. Quand vous ne connaissez pas le mode, **AUTO** le trouve dans les listes de stations.

### Son sans perte pour chaque décodeur de voix

Les décodeurs de voix numérique ont besoin du signal exactement tel qu'il a été reçu. Tous reçoivent un son FLAC sans perte, jamais de l'Opus : tant qu'un décodeur de voix tourne (RADE V1, RADE V2, NORA V2, Mondrian ou PACE V1), la page indique au serveur qu'elle ne prend pas l'Opus, et le serveur garde cet auditeur en FLAC, même sur une station dont `audio_compression` vaut `"opus"`, et le C-QUAM ne peut pas le passer en Opus entre-temps. Quand le décodeur s'arrête, l'auditeur revient au réglage de la station. Le sysop n'a rien à régler.

### Les décodeurs du 1er janvier 2027

L'auteur de PACE et Mondrian, Pieter Ibelings (N4IP), a amélioré les deux récepteurs le 1er janvier 2027, et cette station utilise les nouvelles versions. Le signal, les poids et la façon dont la page les utilise sont inchangés, donc anciennes et nouvelles stations fonctionnent ensemble, et les navigateurs récupèrent d'eux-mêmes les nouveaux décodeurs.

- **PACE V1 1.0.4** a moins de coupures après du son perdu (une carte son ou un ordinateur occupé qui perd ou ajoute quelques millisecondes), dans les échos forts, et quand un filtre de réception entame le signal. L'auteur demande un filtre qui garde au moins 1100 à 1900 Hz ; le bouton **PACE** règle exactement cette bande passante, donc si vous la rétrécissez à la main, ne descendez pas en dessous.
- **Mondrian** repère maintenant les porteuses stables posées sur le signal (une station de radiodiffusion, quelqu'un qui accorde) et en retire jusqu'à quatre à la fois, et il limite les craquements d'électricité statique. Dans un essai avec deux porteuses fortes sur un signal Mondrian, l'ancien récepteur ne se calait qu'un cinquième à un tiers du temps et ne lisait aucun indicatif ; le nouveau a gardé toute la parole et l'indicatif.

### Le panneau RADE et les indicatifs

| Voyant | Signification |
|---|---|
| rouge, *Connecting to sidecar…* | l'assistant RADE de la station est injoignable (port 9012) ou ne tourne pas |
| jaune, *Searching for signal…* | l'assistant est connecté, mais aucune trame RADE n'est encore trouvée |
| jaune, *V2 signal ~62 Hz off — tune up / down* | RADE V2 seulement : la station est décalée d'une porteuse ; le bouton **▲ / ▼ 62 Hz** réaccorde |
| vert, *Synced · SNR x.x dB* | décode : la parole joue |

FreeDV envoie l'indicatif de l'opérateur à chaque passage : RADE V1 à la fin du passage, RADE V2 toutes les quelques secondes pendant celui-ci. Un indicatif ne s'affiche que s'il est décodé sans erreur, donc avec un signal faible ou en fading certains passages n'en apportent aucun. Avec RADE V2 chaque passage commence 2 à 3 secondes en retard, car V2 garde le signal pendant qu'il se cale puis joue le début du passage. En dessous d'environ −2 dB de SNR le son de V2 est coupé, sauf si les deux dernières secondes ressemblent à du vrai V2 ; il joue alors jusqu'à environ −6 dB. Cela écarte le son déformé des fréquences de phonie LSB chargées écoutées en USB. Quand vous arrêtez un décodeur de voix, le mode et la bande passante reviennent à la valeur du plan de bandes.

### Quand la voix numérique reste muette

1. Vérifiez que quelqu'un émet : **FreeDV Reporter** et **NORA Map** montrent qui est sur l'air maintenant, et **AUTO** y va de lui-même.
2. Vérifiez la bande latérale : chaque mode ici est en USB ; seule une ancienne station RADE V1 peut demander RADE1 en LSB.
3. Accordez assez près : PACE à environ 50 Hz, RADE V2 à environ 30 Hz (ou appuyez sur le bouton 62 Hz qu'il propose), NORA V2 à environ 150 Hz.
4. Laissez-lui le temps : RADE V1 met jusqu'à 1,5 seconde à se caler, RADE V2 de 2 à 3 secondes, et les décodeurs du navigateur ont besoin de leurs fichiers la première fois (environ 7 Mo pour NORA V2 et PACE, 3,2 Mo pour Mondrian).
5. Mondrian a besoin de ses 2,3 kHz entiers et d'un bon signal ; sur un signal faible, essayez PACE ou RADE V2 si la station les propose.
6. Un voyant RADE rouge regarde le sysop : System Health montre si RADE V1 et V2 sont prêts, et redémarrer le récepteur démarre aussi l'assistant RADE.

### DRM

**DRM** (Digital Radio Mondiale) est la radiodiffusion numérique en ondes courtes et moyennes. Elle est décodée sur le serveur de la station ; elle joue donc dans tous les navigateurs, xHE-AAC compris.

1. Appuyez sur **DRM**. Le mode indique DRM et la bande passante couvre tout le canal de 10 kHz.
2. Choisissez une émission dans le sélecteur et cliquez sur **⇒ Tune**, ou accordez-vous vous-même au centre d'un canal DRM.
3. Regardez les voyants : dès qu'**Audio** est vert, le son sort.

Le sélecteur montre la grille du DRM Reception Project, renouvelée chaque heure, avec en tête les émissions dirigées vers cette station. Le panneau montre les voyants de synchronisation (Signal, Time, Frame, FAC, SDC, Audio), le **WMER** (à partir d'environ 10 dB l'audio se décode), MER, SNR, le mode de robustesse, la largeur, la QAM, la protection et le codec, et le nom, la langue et le message texte de la station. Tant que DRM est actif, l'audio propre du récepteur est coupé. Le sysop compile le décodeur avec `./setup-drm.sh` et fixe sur le Dashboard combien d'auditeurs DRM peuvent décoder en même temps (1–20).

| Voyant ou valeur | Signification |
|---|---|
| **Signal, Time, Frame, FAC, SDC, Audio** | les voyants de synchronisation : vert OK, ambre erreur de données, rouge erreur CRC, gris absent ; le son sort quand **Audio** est vert |
| **WMER** | la valeur qui prédit le décodage : à partir d'environ 10 dB le son se décode |
| **MER, SNR** | taux d'erreur de modulation et rapport signal/bruit, en dB |
| **Mode, BW, QAM, Prot** | mode de robustesse (A–E), largeur du canal, constellation et niveaux de protection |
| **Codec** | AAC, AAC+SBR ou xHE-AAC, tel que la station le signale |

Sur un signal faible ou en fading, une trame abîmée s'éteint en une courte réverbération et un silence au lieu d'une salve de bruit, et le décodeur se recale de lui-même quand le signal revient. « No decoder on the server for … » signifie que cette station ne peut pas décoder ce codec. Pour les sysops : `./setup-drm.sh` construit le décodeur (les installateurs le lancent et `update.sh` le propose), l'assistant démarre et s'arrête avec le récepteur, et `DRM_ENABLED=0` devant le script de démarrage le désactive.

Chapitre complet : [Décodeurs](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/DECODERS.md)

## 12. Réception en diversité, logiciels KiwiSDR, contrôle du transceiver

### Réception en diversité

Associez votre récepteur à un deuxième récepteur ailleurs et écoutez celui des deux qui a le meilleur signal sur le moment. Quand un site tombe dans un évanouissement, l'autre ne l'est généralement pas. C'est une sélection, avec un court fondu à chaque bascule, et le volume de la voix est égalisé pour qu'une bascule ne fasse pas de saut.

1. Ouvrez le panneau **Receive Diversity** sous les fenêtres des décodeurs.
2. Choisissez le type du deuxième récepteur : **PhantomSDR+** (`host:9000`), **KiwiSDR** (`host:8073`), **UberSDR** (son port web normal) ou **WebSDR** (`host:8901`).
3. Tapez son adresse, ou choisissez-en une enregistrée, et appuyez sur **Start**.
4. Accordez votre propre récepteur comme d'habitude ; le deuxième suit la fréquence, le mode et la bande passante.

Tout tourne dans le navigateur de l'auditeur ; seul un WebSDR comme partenaire a besoin du relais WebSDR de la station. Vous écoutez une à trois secondes derrière le temps réel, et les décodeurs continuent d'utiliser le récepteur local. Ce que vous gagnez, c'est la continuité sur un trajet à évanouissements, et souvent moins de bruit local, pas un signal plus fort.

**Lire le panneau.** À côté du titre, un mot dit où vous en êtes : `off` (gris), `Please wait…` (ambre : connexion en cours, ou connecté et encore en alignement), `Ready` (vert : relié, calé et suivant le meilleur site), ou l'erreur propre de l'autre récepteur en rouge, qui signifie qu'il a échoué et ne se rétablira pas seul. Ambre veut dire continuez d'attendre, rouge veut dire lisez le message. Un point coloré montre quel site vous entendez : vert pour votre propre récepteur, cyan pour l'autre. Le petit tableau en dessous donne :

| Ligne | Signification |
|---|---|
| **link** | la connexion au second récepteur ; `ready` est ce qu'il faut, un échec montre le texte d'erreur de l'autre serveur |
| **aligned** | le retard mesuré entre les deux flux une fois calés ensemble, ou `searching` |
| **corr** | à quel point les deux flux concordent, significatif une fois aligné |
| **remote audio** | le son qui arrive du second récepteur ; `none` en ambre veut dire que rien n'est décodé |
| **SNR local / remote** | les deux rapports signal/bruit comparés |
| **switches** | combien de fois il a changé de site |

L'alignement prend environ 15 secondes et c'est normal : les deux flux sont appariés par leurs enveloppes audio, et une seconde mesure doit confirmer la première avant que le résultat soit retenu. Il faut du signal aux deux bouts ; sous environ 10 dB de SNR sur un site il reste à `searching`, et une bande où il n'y a que du bruit ne s'aligne jamais.

**Remote SNR trim.** Ce curseur fait pencher le choix entre les deux sites ; il ne change rien d'autre. Accordez les deux sur un signal stable, attendez `aligned` et observez les deux SNR pendant une demi-minute. **+15** impose le site distant et **−15** le vôtre : écoutez chacun, car c'est le seul moyen d'entendre un site seul. Si le distant affiche, disons, 5 dB de moins mais sonne aussi bien, réglez **+5**. Des bascules constantes signifient que le réglage est trop proche de l'égalité. Commencez à 0 pour un autre PhantomSDR-Plus et un peu au-dessus de 0 pour un KiwiSDR ou un UberSDR ; s'il vous faut plus d'environ ±8 dB, un récepteur est vraiment moins bon pour ce trajet.

**Récepteurs enregistrés.** Chaque adresse utilisée est retenue par votre propre navigateur, dans une liste par type de récepteur ; le bouton **☰** l'ouvre. Les entrées se nomment, se réordonnent et se retirent ; **export** et **import** enregistrent les listes en fichier, et **QR** les montre en code que l'appareil photo d'un téléphone porte vers l'onglet **Div** de `/mobile`.

**Quand ça ne marche pas.** Si `link` ne quitte jamais *connecting*, l'adresse ou le port est faux (un UberSDR utilise son port web normal). Le texte après une erreur vient de l'autre récepteur : un serveur plein, une session refusée, ou un récepteur qui n'accepte pas de clients extérieurs ; certains KiwiSDR demandent un mot de passe. Si le son arrive mais ne s'aligne jamais, les deux récepteurs n'entendent pas la même chose : essayez une station de radiodiffusion forte. La diversité n'est pas cohérente (ni mise en phase ni annulation), ne fonctionne qu'avec deux récepteurs, et dans un mode stéréo comme C-QUAM le son passe sans être touché.

Chapitre complet : [Réception en diversité](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RECEIVE_DIVERSITY.md)

### Logiciels KiwiSDR

Avec `[kiwi_emulation] enabled = true` dans la configuration du récepteur, les logiciels écrits pour KiwiSDR (AetherSDR, kiwiclient, kiwirecorder et d'autres) se connectent directement à la station, sur le même port, avec un vrai changement de fréquence, la cascade, le S-mètre et l'IQ. C'est désactivé tant que vous ne l'activez pas.

Donnez au client la même adresse et le même port que ceux des auditeurs, sans chemin. Par exemple avec kiwirecorder :

```bash
python3 kiwirecorder.py -s your.receiver.example -p 9000 -f 7100 -m lsb --tlimit=30
python3 kiwirecorder.py -s your.receiver.example -p 9000 -f 6030 -m iq --tlimit=30
```

Un client Kiwi sonne plus maigre que la page web, parce que la page reconstruit le son dans le navigateur (graves, présence, compresseur et curseur de volume). `audio_gain = 55.0` sous `[kiwi_emulation]` comble l'écart pour les seuls clients Kiwi ; commencez à 55 à 60 dB et choisissez à l'oreille. Le S-mètre Kiwi reproduit étape par étape l'instrument de la page, de sorte qu'un client et la page montrent le même signal avec la même force.

Chapitre complet : [Émulation de client KiwiSDR](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/Aether_config.md)

### Contrôle du transceiver

Gardez votre propre transceiver et un récepteur sur la même fréquence, le même mode et la même largeur de filtre : tournez le bouton du poste et la cascade suit ; cliquez sur un signal et le poste s'y accorde ; le récepteur peut se couper pendant que vous émettez. Cela ne déplace que votre propre session d'écoute. Trois façons :

- **Desktop PhantomSDR+**, l'application de bureau pour Linux et Windows, avec son menu **Rig** : prise en charge intégrée des postes Icom, Yaesu, Kenwood, Elecraft, FlexRadio et QRP Labs, plus de 300 postes via Hamlib, rigctld ou flrig, et Icom LAN/WiFi. La version 7.0 pilote aussi 24 postes Icom, Kenwood et Yaesu plus anciens par un câble CI-V ou CAT, et montre la cascade et le S-mètre du poste lui-même quand il les envoie.
- Le bouton **TCI-CAT** de la page du récepteur : **TCI** pour ExpertSDR, AetherSDR, Thetis ou tout poste Hamlib via le pont fourni, ou **Direct USB** directement vers le poste par son câble USB (Chrome, Edge, Opera ou Firefox 151+, sur une page https://), avec **CAT Sync**, **Split** et **Mute on TX**.
- Le **CATsync Tool**, un programme Windows séparé qui synchronise fréquence et mode.

Sur la page du récepteur, **Direct USB** peut aussi allumer et éteindre le poste, et avec un Icom qui envoie son scope (l'IC-7300 et d'autres) un interrupteur **Rig scope** affiche ce scope en bande de cascade sous celle du récepteur, sur les mêmes fréquences. **Split** laisse le poste où il est pendant que vous accordez la page, et **Mute on TX** coupe la page pendant que vous émettez. La largeur de filtre et la coupure en émission fonctionnent aussi sur les récepteurs KiwiSDR, WebSDR et UberSDR, et sur tout récepteur PhantomSDR-Plus depuis la version 4.1.0 ; sur un PhantomSDR-Plus plus ancien, la fréquence et le mode suivent toujours, le filtre non.

### Direct USB en détail

**Direct USB** parle au poste par son câble USB, via le Web Serial du navigateur ; rien d'autre ne tourne sur votre ordinateur. Il faut Chrome, Edge, Opera ou Firefox 151 ou plus récent sur un ordinateur de bureau (Safari et les navigateurs de téléphone n'ont pas Web Serial), et une page `https://`, ou `http://localhost` sur l'ordinateur de la station ; sur une simple adresse `http://` le bouton est grisé avec la raison. Sous Linux votre utilisateur doit faire partie du groupe `dialout`.

1. Ouvrez **TCI-CAT** et choisissez **Connection: Direct USB**.
2. Choisissez le **Rig** (54 modèles par fabricant, ou *Other CI-V rig* / *Other Kenwood-compatible rig*). Son **Baud** habituel et, sur un Icom, son adresse **CI-V** (`94` pour l'IC-7300) sont remplis ; faites-les correspondre au menu du poste.
3. Cliquez sur **Choose port…** et choisissez le port du poste ; le navigateur le retient pour ce récepteur.
4. Activez **CAT Sync** : le port s'ouvre et la page va sur la fréquence, le mode et le filtre du poste.

| Quoi | Comment ça suit |
|---|---|
| Poste → page : fréquence | seul le cadran bouge ; le zoom et la luminosité restent, et la cascade ne défile que si la fréquence sort de l'écran |
| Poste → page : mode et filtre | USB, LSB, CW, AM, FM (modes de données en USB ou LSB) ; la bande passante prend la largeur de filtre du poste. Un décodeur en marche garde les siens |
| Page → poste | saisir une fréquence, un signet, un clic sur la cascade, un glissement de la bande passante et chaque changement de mode déplacent le poste ; sur un Icom le plus proche de FIL1/FIL2/FIL3 est sélectionné, les largeurs propres du poste ne sont jamais changées |
| Non géré | VFO B, RIT/XIT et décalages de transverter ; **Split** empêche seulement la page de déplacer le poste |

**DTR** et **RTS** restent désactivés : sur de nombreux câbles CAT ils mettent l'émetteur en marche ou réinitialisent le poste. Le port ne s'ouvre de lui-même que tant que CAT Sync est actif, donc ouvrir la fenêtre ne retire jamais le poste à WSJT-X ou à un logiciel de log ; **Disconnect** le libère pour eux. Débrancher le câble affiche *Link lost*, et le rebrancher reconnecte. Avec un IC-705 ou IC-905 choisissez *Serial Port A (CI-V)*, avec un IC-7610 ou IC-9700 le port *Enhanced* ; si le port choisi ne répond pas, la page essaie l'autre. Sous Windows la page n'ouvre pas d'IC-705, car le pilote d'Icom fige le navigateur ; utilisez-y TCI avec le pont Hamlib ou Desktop PhantomSDR+. Les postes Yaesu et les Icom qui n'envoient pas de scope affichent une barre **Rig S-meter** à la place de la bande du scope.

| Message | Que faire |
|---|---|
| *Could not open the port* | fermez l'autre programme qui le tient ; sous Linux `sudo usermod -aG dialout $USER`, puis déconnectez-vous et reconnectez-vous |
| *The rig did not answer at any usual speed* | le poste est éteint, ou le **CI-V** ou le type est faux ; **⏻ Power on** s'il est éteint |
| *The rig answers only at 19200 baud* | réglez le CI-V USB Baud Rate du poste sur 115200, pour que son scope tourne à pleine vitesse |
| Le cadran saute d'avant en arrière | un autre programme (Desktop PhantomSDR+, un logiciel de log) synchronise aussi le poste ; n'en utilisez qu'un à la fois |

Chapitre complet : [Contrôle du transceiver](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RIG_CONTROL.md)

## 13. Protéger la station

### Limites de connexion

Un récepteur public peut être submergé par une adresse qui ouvre de nombreuses sessions. Trois couches le défendent :

1. **Le récepteur** : des limites par adresse sous `[limits]` dans sa configuration :

```toml
[limits]
per_ip=3            # auditeurs en même temps depuis une adresse
per_ip_sockets=0    # sockets en même temps ; 0 veut dire per_ip * 4 + 4
per_ip_rate=40      # nouvelles connexions par minute depuis une adresse
per_ip_ban_s=600    # secondes de refus pour une adresse qui dépasse le débit
```

Tout est désactivé tant que vous ne le réglez pas ; trois auditeurs par adresse est un bon début. L'ordinateur de la station n'est jamais limité, et derrière `proxy.py` les limites comptent l'adresse réelle du visiteur.

2. **Le noyau** : `setup-firewall.sh` ajoute une couche nftables optionnelle qui écarte un afflux avant que le serveur ne lise un octet, et qui ne peut pas vous enfermer dehors de votre propre machine.
3. **Le navigateur** : un auditeur refusé apprend pourquoi, et la page ne réessaie pas toute seule.

Les blocages du panneau, d'adresses isolées et de réseaux entiers, s'y ajoutent.

**Ce que voit un auditeur refusé.** Une connexion audio qui tombe met fin à la session ; rien ne se reconnecte tout seul, c'est voulu. Un auditeur refusé par une limite (code de fermeture 4003) voit *This receiver refused the connection*, la raison, et la remarque que tous ceux qui partagent une connexion internet comptent pour une adresse. Un kick (code de fermeture 4001) met simplement fin à la session sans message : c'est le sysop qui termine une session, pas une punition, et un rechargement ramène l'auditeur. Un **ban** est le même kick avec un refus de 8, 16 ou 24 heures.

**Le voir agir.** `grep Refused spectrumserver.log` liste les adresses refusées, au plus une ligne par adresse toutes les cinq secondes, pour qu'un flot ne remplisse pas le disque. `sudo ./setup-firewall.sh --status` montre les règles de la couche noyau, et le `counter packets` de chaque règle est le nombre qu'elle a réellement rejeté ; tout à zéro signifie que rien n'a été bloqué.

**Choisir les nombres.** Rappelez-vous qu'un club, une école, un bureau ou un réseau mobile apparaît comme une seule adresse, et que tous ceux qui sont derrière partagent un même quota. Si un auditeur signale qu'il ne peut pas se connecter, vérifiez d'abord `grep Refused`.

Chapitre complet : [Limites de connexion](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/CONNECTION_LIMITS.md)

### Protection thermique

Un WebSDR occupe le processeur toute la journée. La protection thermique lit la température du processeur toutes les 2 secondes et monte une échelle : avertir, brider (baisser l'horloge du processeur de 20 %), arrêter le serveur, et le redémarrer une fois que le processeur est resté frais 5 minutes. Les seuils sont tirés de votre propre processeur.

| Mode | Avertit | Bride | Arrête | Redémarre |
|---|:--:|:--:|:--:|:--:|
| `log` (par défaut) | ✓ | — | — | — |
| `throttle` | ✓ | ✓ | — | — |
| `stop` | ✓ | ✓ | ✓ | — |
| `stop+restart` | ✓ | ✓ | ✓ | ✓ |

Elle est livrée en mode `log`, qui n'écrit dans `crash.log` que ce qu'elle aurait fait : rien n'est protégé tant que vous ne choisissez pas un mode. Vérifiez d'abord avec `python3 thermal_guard.py --once`, laissez-la en `log` quelques jours, puis armez-la : panneau → **Settings** → **THERMAL GUARD** → **MODE** → `stop+restart`, le mode recommandé pour une station publique sans surveillance. Après deux arrêts thermiques en une heure, elle ne redémarre plus d'elle-même et laisse le serveur arrêté pour que vous regardiez.

**Comment elle décide.** La protection ne fait confiance qu'aux vrais capteurs de CPU (`coretemp` sur Intel, `k10temp` ou `zenpower` sur AMD, `cpu_thermal` sur un Raspberry Pi). Chaque seuil est placé sous la température critique que publie votre propre CPU :

| Votre CPU indique | warn (−12 °C) | throttle (−8 °C) | stop (−5 °C) | resume (−25 °C) |
|---|---|---|---|---|
| Intel, critique 100 °C | 88 | 92 | 95 | 75 |
| AMD Ryzen, critique 95 °C | 83 | 87 | 90 | 70 |
| Raspberry Pi, critique 85 °C | 73 | 77 | 80 | 60 |

Rien ne se passe sur une seule mesure chaude : warn et throttle doivent tenir 30 secondes, stop 60 secondes, et un redémarrage attend 5 minutes sous la température resume.

**La tester.** N'attendez pas une canicule pour savoir si votre script d'arrêt fonctionne. Dans **Settings → THERMAL GUARD → TEST TEMPERATURE**, saisissez une valeur au-dessus de votre seuil d'arrêt (par exemple 97 sur un Intel), enregistrez, et observez la carte thermique du Dashboard et l'onglet CRASH. En mode `log` cela montre toute l'échelle sans aucun risque ; en mode `stop+restart` le serveur s'arrête vraiment et revient environ cinq minutes après que vous avez vidé le champ, faites-le donc quand personne n'écoute. **Videz le champ ensuite**, sinon la protection continue de lire votre nombre au lieu du capteur.

**Le savoir après coup.** La protection agit sans demander, et c'est tout l'intérêt sur une station sans surveillance. Chaque action est écrite dans `crash.log` (onglet CRASH) ; la carte du Dashboard montre la température, l'étape et les arrêts de la dernière heure, la page Graphs la forme de l'événement, et une alerte peut vous prévenir aussitôt. `grep THERMAL crash.log` quand vous vous connectez : vide signifie qu'il n'y a rien à savoir.

Chapitre complet : [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/THERMAL_GUARD.md)

### Statistiques

Le serveur de statistiques optionnel collecte les statistiques des auditeurs pour la page publique **Statistics** ; la page **Visitors** du panneau tient des statistiques privées pour le sysop : visiteurs, sessions, heures d'écoute, heures les plus chargées et pays.

Chapitre complet : [Serveur de statistiques](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_fr.md)

## 14. Dépannage

### Pour les auditeurs

| Problème | Essayez |
|---|---|
| Pas de son | Appuyez sur le bouton de démarrage ; vérifiez que l'onglet du navigateur et l'ordinateur ne sont pas muets ; cliquez sur un signal fort ; essayez un autre mode ; rechargez la page (F5). |
| Son déformé | Baissez le volume, prenez le bon mode (un signal AM en AM), resserrez le filtre. |
| Le son se coupe ou traîne | Montez le tampon d'un cran ; préférez le Wi-Fi ou le câble aux données mobiles ; fermez les autres onglets. |
| La cascade s'arrête | Vérifiez la connexion, fermez les autres onglets, rechargez la page. |
| Un décodeur n'affiche rien | Accordez-vous sur la fréquence que propose son panneau, dans le mode indiqué ; pour FT8, FT4 et WSPR, vérifiez l'horloge de votre ordinateur. |
| *Disconnected … without activity* | Le Time Limiter de la station ; appuyez sur **Connect again**. |
| *You disconnected* / *The sleep timer disconnected you* | Votre propre **⏻ Disconnect** ou la minuterie de sommeil ; appuyez sur **Connect again**. |
| *This receiver refused the connection* | La limite de connexions de la station (tous ceux qui partagent votre connexion internet comptent pour une adresse), ou une page périmée ; fermez les autres onglets ouverts sur la même station et rechargez. |

### Pour les sysops

| Problème | Vérifiez |
|---|---|
| L'installation a échoué | Lisez `install.txt` : il montre quelle étape a échoué et pourquoi. Relancez l'installateur après correction. |
| Le récepteur ne démarre pas | `tail -f logwebsdr.txt` ; le récepteur est-il branché ? Lancez `./stop-websdr.sh`, puis de nouveau le script de démarrage. |
| Le périphérique n'est pas trouvé | Débranchez-le et rebranchez-le ; déconnectez-vous et reconnectez-vous après l'installation (droits de groupe). Un RTL-SDR ne doit pas être tenu par le pilote DVB-T du noyau, ni un RSP1A par le pilote msi2500 du noyau ; `logwebsdr.txt` montre quel pilote le script de démarrage a choisi. |
| Pas de page depuis d'autres ordinateurs | Le pare-feu, et la redirection du port public (9000) sur la box. |
| Port déjà utilisé | Un autre programme ou une deuxième copie du récepteur : `./stop-websdr.sh`, puis redémarrez. |
| Pas de périphérique OpenCL | `clinfo` n'en liste aucun : installez le paquet OpenCL du pilote graphique, ou tournez avec `accelerator = "none"`. |
| Processeur chargé, l'audio coupe pour tous | Utilisez OpenCL ; réduisez le nombre de créneaux d'envoi de spots ; vérifiez la protection thermique et la page Graphs. |
| Le panneau d'administration ne s'ouvre pas | `sudo systemctl status phantomsdr-admin phantomsdr-proxy` ; redémarrez-les. |
| https ne fonctionne pas | `bash setup-https.sh --status` ; ports 443 et 80 redirigés, le nom DNS pointe vers votre adresse. |
| Quelque chose ne va pas après une mise à jour | `./update.sh --restore LAST`, ou **⬆ SOFTWARE UPDATE… → Go Back…** sur le Dashboard. |
| La compilation s'arrête après une mise à jour | Une ancienne installation a besoin de bibliothèques plus récentes : relancez `./install.sh`. |

### Plus pour les auditeurs

| Problème | Essayez |
|---|---|
| **AI** pulse et rien ne change | Il charge son module (environ 1,3 Mo) la première fois ; attendez quelques secondes. |
| La parole sonne « mouillée » avec AI | Baissez le curseur AI ; sur les stations très faibles une force moindre garde une parole naturelle. |
| Le début des mots est coupé en FM | Baissez le seuil SQ, ou désactivez SQ pendant l'écoute d'une station faible. |
| Le bouton **3D** ou le globe de propagation manque | Votre navigateur n'a pas WebGL2 ; mettez-le à jour, ou activez l'accélération matérielle. |
| Il n'y a pas de bouton **IQ** | La station a désactivé l'IQ pour les auditeurs. |
| L'IQ reste à 12 kHz | Toutes les places pour l'IQ plus large sont prises ; la page redemande toutes les 30 secondes. |
| L'indication **QUAM** ne passe pas au vert | La station est en AM simple, ou le signal subit un fading ou est partagé avec une autre station ; la stéréo commence environ 2 secondes après l'accord. |
| Le texte RTTY est illisible | Essayez **Invert mark / space** ; le RTTY amateur et le Maritime FSK le laissent décoché, Weather et Naval RTTY le veulent coché. |
| Pas de marques d'activité | Activez-les dans le coin du spectre et zoomez à 3,5 MHz ou moins ; une station plus ancienne n'en a pas. |
| La voix numérique est muette | Voir *Quand la voix numérique reste muette* au chapitre 11. |
| FT8, FT4 ou WSPR ne décodent rien | Synchronisez l'horloge de votre ordinateur avec l'heure d'internet. |

### Plus pour les sysops

| Problème | Vérifiez |
|---|---|
| Fedora ou openSUSE : le panneau ou le proxy ne démarre pas au boot | SELinux interdit à systemd d'ouvrir des journaux dans votre dossier personnel : `./setup_admin.sh --selinux`, puis redémarrez les deux services. |
| Fedora ou openSUSE : personne de l'extérieur ne peut se connecter | firewalld rejette le port public : `./setup_admin.sh --firewall`. |
| Le panneau reste *activating*, le journal dit *address already in use* | Une copie lancée à la main tient le port : `./manage_admin.sh stop`, puis `sudo systemctl restart phantomsdr-admin phantomsdr-proxy`. |
| La cascade est vide à travers le proxy | `sdr_host` dans `admin_config.json` doit être `127.0.0.1` ; redémarrez le panneau après la modification. |
| **Kick** dit *no connections* | `sudo setcap cap_net_admin+ep $(which ss)` |
| L'état affiche toujours OFFLINE | Settings → SDR Process Name doit correspondre au nom que montre `ps`. |
| L'envoi des spots ne démarre pas | Lisez `autorun.log` : d'habitude le lien `autorun/node_modules` manquant (`ln -sfn ../frontend/node_modules autorun/node_modules`) ou un `taskset` manquant (paquet util-linux). |
| L'envoi des spots tourne mais ne décode rien (`504`, `tap closed 1006`) | La prise audio n'atteint pas le récepteur ; fixez-la dans `autorun.json` avec `"server": { "host": "127.0.0.1", "port": <votre port> }`, puis Stop et Start. |
| Test Telegram : *Forbidden* | Ouvrez d'abord votre bot et appuyez sur **Start** ; utilisez votre propre Id obtenu auprès de @userinfobot, pas celui du bot. |
| Test e-mail : *Sender address rejected* | Mettez une adresse complète dans **FROM**, ou faites de **USER** une adresse complète. |
| Aucune alerte quand un récepteur s'est arrêté | Il faut environ une minute (deux vérifications), une alerte se répète au plus toutes les 5 minutes, et la case de l'événement doit être cochée. |
| Voyant RADE rouge pour tous les auditeurs | `ps aux | grep rade_helper` ; redémarrez le récepteur avec son script de démarrage, qui démarre aussi l'assistant ; System Health montre si V1 et V2 sont prêts. |
| `lpcnet_demo: No such file or directory` | La construction de RADE V1 n'a pas abouti : relancez `./install_rade.sh`. |
| Un nouveau thème n'apparaît pas dans le panneau | Redémarrez le panneau, puis rechargez la page avec **Ctrl+F5**. |
| La page Visitors est vide | Elle lit `logs/users_*.jsonl` ; vérifiez que ces fichiers existent pour les jours choisis. |

Chapitres complets : [Guide d'installation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/INSTALLATION.md), [Guide de l'utilisateur](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/USER_GUIDE.md)

## 15. Les commandes en un coup d'œil

Lancez-les depuis le dossier `PhantomSDR-Plus`.

### Installer et configurer

| Commande | Ce qu'elle fait |
|---|---|
| `bash install.sh` | installateur complet pour Ubuntu/Debian (`install_fedora.sh`, `install_arch.sh`, `install_opensuse.sh` pour les autres) |
| `bash configure-station.sh` | repose les questions de la station et réécrit chaque fichier de configuration |
| `bash configure-station.sh --show` | affiche les réponses actuelles |
| `bash configure-station.sh --proxy-guide` | guide pour une station derrière votre propre reverse proxy |
| `./add-receiver.sh` | ajoute un récepteur de plus |
| `./setup-rtlsdr.sh`, `./setup-rsp1a.sh`, `./setup-airspyhf.sh`, `./setup-fobos.sh`, `./setup-hackrf.sh`, `./setup-rx888-udev.sh` | installent ou réinstallent le pilote d'un récepteur |
| `./install_rade.sh` | installe ou met à jour les décodeurs FreeDV RADE |
| `./setup-drm.sh` | compile le décodeur DRM |
| `bash setup-https.sh` | met en place https:// avec Caddy (`--status` le vérifie) |
| `bash setup-autostart.sh` | démarre le récepteur au boot (`--status`, `--remove`) |

### Fonctionnement

| Commande | Ce qu'elle fait |
|---|---|
| `./start-rx888mk2.sh` (ou le script de démarrage de votre récepteur) | démarre ou redémarre le récepteur avec son watchdog |
| `./start-all.sh` | démarre chaque récepteur de `receivers.toml` |
| `INSTANCE=vhf ./start-rtl.sh` | démarre le récepteur supplémentaire installé dans `instances/vhf/` |
| `./stop-websdr.sh` | arrête chaque récepteur (`./stop-websdr.sh vhf` seulement celui-là) |
| `RADE_ENABLED=0 ./start-rx888mk2.sh` | démarre sans l'assistant RADE (`DRM_ENABLED=0` sans DRM) |
| `tail -f logwebsdr.txt` | suit le journal du récepteur |
| `./recompile.sh --both` | recompile le serveur et la page (`--backend`, `--frontend`) |

### Mettre à jour

| Commande | Ce qu'elle fait |
|---|---|
| `bash update.sh` | indique ce qui changerait, puis demande |
| `./update.sh --check` | rapport seul (sortie 10 = une mise à jour attend) |
| `./update.sh --apply --yes` | met à jour sans demander ; vos fichiers modifiés sont gardés |
| `./update.sh --restore LAST` | remet la version d'avant la dernière mise à jour |
| `./update.sh --from FILE` | met à jour depuis un `.zip`/`.tar.gz` ou un dossier téléchargé |
| `./update_rade.sh` | met à jour le décodeur RADE V2 (`--revert` remet le précédent) |

### Panneau d'administration et protection

| Commande | Ce qu'elle fait |
|---|---|
| `./setup_admin.sh` | met en place le panneau d'administration |
| `./setup_admin.sh --sudoers` | permet au panneau de redémarrer les services de la station (une fois, avant de mettre à jour depuis le panneau) |
| `sudo systemctl restart phantomsdr-admin phantomsdr-proxy` | redémarre le panneau et le proxy ; les récepteurs continuent de tourner |
| `sudo journalctl -u phantomsdr-admin -f` | suit le journal du panneau |
| `python3 thermal_guard.py --once` | montre ce que mesure la protection thermique et ses seuils |
| `./setup-firewall.sh` | la protection optionnelle contre les afflux dans le noyau (nftables) |
| `./waterfall.sh` | change le niveau minimal par défaut de la cascade |
| `./smeter_theme.sh` | choisit l'aspect par défaut du S-mètre |

Chapitre complet : [Annexe](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/Appendix.md)

## 16. Pour aller plus loin

La documentation complète est sur GitHub, en sept langues : <https://github.com/sv1btl/PhantomSDR-Plus/tree/main/docs>

| Chapitre | Sujet |
|---|---|
| [Guide d'installation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/INSTALLATION.md) | prérequis, installateurs, configuration, récepteurs, mise à jour, dépannage |
| [Panneau d'administration](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/ADMIN_PANEL_SETUP.md) | chaque page du panneau |
| [Guide de l'utilisateur](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/USER_GUIDE.md) | chaque commande de la page du récepteur |
| [Décodeurs](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/DECODERS.md) | chaque décodeur, ses fréquences et ses réglages |
| [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RADE_README.md) | FreeDV RADE V1 et V2 |
| [Plusieurs récepteurs](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/MULTI_RECEIVER.md), [Deux ordinateurs](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/TWO_COMPUTERS.md), [HTTPS](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/HTTPS.md) | stations plus grandes et accès sécurisé |
| [Réception en diversité](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RECEIVE_DIVERSITY.md), [Contrôle du transceiver](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RIG_CONTROL.md), [Émulation KiwiSDR](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/Aether_config.md) | écouter avec deux récepteurs, avec votre propre poste, avec des logiciels KiwiSDR |
| [Limites de connexion](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/CONNECTION_LIMITS.md), [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/THERMAL_GUARD.md), [Serveur de statistiques](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_fr.md) | protéger et surveiller la station |
| [Annexe](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/Appendix.md) | chaque commande dans un tableau |
