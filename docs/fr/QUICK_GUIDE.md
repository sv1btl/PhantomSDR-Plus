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

Chapitre complet : [Deux ordinateurs, une adresse](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/TWO_COMPUTERS.md)

### https://

Avec https://, le navigateur affiche le cadenas, et la page obtient sa meilleure voie audio (l'AudioWorklet du navigateur exige une page sécurisée). Il faut un nom DNS et les ports 443 et 80 redirigés vers la station, en plus du 9000. Choisissez https dans les questions de la station, ou sur une station en marche :

```bash
bash setup-https.sh
bash setup-https.sh --status
```

Il installe Caddy, qui obtient un certificat Let's Encrypt gratuit et le renouvelle tout seul, et remet les visiteurs à `proxy.py` sur le port 9014. L'adresse http continue de fonctionner pour websdr.org, les clients Kiwi et les partenaires qui n'ont que http. Une station qui a déjà son propre reverse proxy (nginx, Nginx Proxy Manager, Apache, Traefik) obtient à la place un guide avec `bash configure-station.sh --proxy-guide` : redirigez tout le site vers `http://<cet ordinateur>:9014/`.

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

### Clavier et lecteurs d'écran

La page fonctionne avec NVDA, JAWS, Narrator, VoiceOver, TalkBack, Orca et ChromeVox ; chaque commande a un nom parlé et les fenêtres prennent et rendent le focus. Raccourcis qui marchent partout : **Alt + Maj + F** dit la fréquence, le mode et la largeur de bande ; **Alt + Maj + S** la force du signal, le SNR et la pointe ; **Alt + Maj + R** lit à voix haute le texte des décodeurs ; **Alt + Maj + C** lit les nouveaux messages du chat ; **Alt + Ctrl** ouvre le pavé numérique ; **Alt + Maj + D** ouvre la déconnexion et la minuterie de sommeil ; **Alt + Maj + H** dit les raccourcis. Les touches **l**, **u**, **a**, **q** et **f** changent le mode.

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

### DRM

**DRM** (Digital Radio Mondiale) est la radiodiffusion numérique en ondes courtes et moyennes. Elle est décodée sur le serveur de la station ; elle joue donc dans tous les navigateurs, xHE-AAC compris.

1. Appuyez sur **DRM**. Le mode indique DRM et la bande passante couvre tout le canal de 10 kHz.
2. Choisissez une émission dans le sélecteur et cliquez sur **⇒ Tune**, ou accordez-vous vous-même au centre d'un canal DRM.
3. Regardez les voyants : dès qu'**Audio** est vert, le son sort.

Le sélecteur montre la grille du DRM Reception Project, renouvelée chaque heure, avec en tête les émissions dirigées vers cette station. Le panneau montre les voyants de synchronisation (Signal, Time, Frame, FAC, SDC, Audio), le **WMER** (à partir d'environ 10 dB l'audio se décode), MER, SNR, le mode de robustesse, la largeur, la QAM, la protection et le codec, et le nom, la langue et le message texte de la station. Tant que DRM est actif, l'audio propre du récepteur est coupé. Le sysop compile le décodeur avec `./setup-drm.sh` et fixe sur le Dashboard combien d'auditeurs DRM peuvent décoder en même temps (1–20).

Chapitre complet : [Décodeurs](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/DECODERS.md)

## 12. Réception en diversité, logiciels KiwiSDR, contrôle du transceiver

### Réception en diversité

Associez votre récepteur à un deuxième récepteur ailleurs et écoutez celui des deux qui a le meilleur signal sur le moment. Quand un site tombe dans un évanouissement, l'autre ne l'est généralement pas. C'est une sélection, avec un court fondu à chaque bascule, et le volume de la voix est égalisé pour qu'une bascule ne fasse pas de saut.

1. Ouvrez le panneau **Receive Diversity** sous les fenêtres des décodeurs.
2. Choisissez le type du deuxième récepteur : **PhantomSDR+** (`host:9000`), **KiwiSDR** (`host:8073`), **UberSDR** (son port web normal) ou **WebSDR** (`host:8901`).
3. Tapez son adresse, ou choisissez-en une enregistrée, et appuyez sur **Start**.
4. Accordez votre propre récepteur comme d'habitude ; le deuxième suit la fréquence, le mode et la bande passante.

Tout tourne dans le navigateur de l'auditeur ; seul un WebSDR comme partenaire a besoin du relais WebSDR de la station. Vous écoutez une à trois secondes derrière le temps réel, et les décodeurs continuent d'utiliser le récepteur local. Ce que vous gagnez, c'est la continuité sur un trajet à évanouissements, et souvent moins de bruit local, pas un signal plus fort.

Chapitre complet : [Réception en diversité](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RECEIVE_DIVERSITY.md)

### Logiciels KiwiSDR

Avec `[kiwi_emulation] enabled = true` dans la configuration du récepteur, les logiciels écrits pour KiwiSDR (AetherSDR, kiwiclient, kiwirecorder et d'autres) se connectent directement à la station, sur le même port, avec un vrai changement de fréquence, la cascade, le S-mètre et l'IQ. C'est désactivé tant que vous ne l'activez pas.

Chapitre complet : [Émulation de client KiwiSDR](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/Aether_config.md)

### Contrôle du transceiver

Gardez votre propre transceiver et un récepteur sur la même fréquence, le même mode et la même largeur de filtre : tournez le bouton du poste et la cascade suit ; cliquez sur un signal et le poste s'y accorde ; le récepteur peut se couper pendant que vous émettez. Cela ne déplace que votre propre session d'écoute. Trois façons :

- **Desktop PhantomSDR+**, l'application de bureau pour Linux et Windows, avec son menu **Rig** : prise en charge intégrée des postes Icom, Yaesu, Kenwood, Elecraft, FlexRadio et QRP Labs, plus de 300 postes via Hamlib, rigctld ou flrig, et Icom LAN/WiFi. La version 7.0 pilote aussi 24 postes Icom, Kenwood et Yaesu plus anciens par un câble CI-V ou CAT, et montre la cascade et le S-mètre du poste lui-même quand il les envoie.
- Le bouton **TCI-CAT** de la page du récepteur : **TCI** pour ExpertSDR, AetherSDR, Thetis ou tout poste Hamlib via le pont fourni, ou **Direct USB** directement vers le poste par son câble USB (Chrome, Edge, Opera ou Firefox 151+, sur une page https://), avec **CAT Sync**, **Split** et **Mute on TX**.
- Le **CATsync Tool**, un programme Windows séparé qui synchronise fréquence et mode.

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
