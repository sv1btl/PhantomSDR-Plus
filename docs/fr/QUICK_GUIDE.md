# PhantomSDR-Plus — Guide rapide

Ce guide réunit l'essentiel dans un document court : comment installer et faire fonctionner une station, comment utiliser le panneau d'administration et comment écouter avec la page du récepteur. Chaque sujet se termine par un lien vers son chapitre complet sur GitHub, où se trouvent tous les détails.

Les exemples utilisent les ports que propose `install.sh` : **9000** pour la page publique, **9001** pour le récepteur principal, **9010** pour le panneau d'administration. Votre station peut en utiliser d'autres.

## 1. Ce qu'est PhantomSDR-Plus

PhantomSDR-Plus fait d'un ordinateur équipé d'un récepteur SDR un **WebSDR** public : de nombreux auditeurs, chacun dans son navigateur, accordent le même récepteur indépendamment, avec une chute d'eau en direct, l'audio dans tous les modes courants et plus de vingt décodeurs dans la page.

### Récepteurs pris en charge

| Récepteur | Usage typique |
|---|---|
| RX-888 MkII | HF 0–30 MHz, toute la bande à la fois |
| RTL-SDR (aussi Blog V4) | VHF/UHF, par exemple 2 m ou la bande FM |
| SDRplay RSP1A | HF ou VHF |
| Airspy HF+ | HF et une partie de la VHF |
| HackRF One | large bande |
| RigExpert Fobos | HF ou VHF |

Un ordinateur peut faire fonctionner plusieurs récepteurs, chacun avec son bouton dans l'en-tête de la page, et deux ordinateurs peuvent partager une adresse publique.

### Ce qu'il faut

- Un ordinateur Linux 64 bits : Ubuntu 22.04 / 24.04 / 26.04, Debian 12 / 13, Fedora, Arch ou openSUSE Tumbleweed.
- Au moins un processeur double cœur et 4 Go de RAM ; quatre cœurs ou plus, 8 Go et une carte graphique OpenCL sont recommandés. La HF 0–30 MHz avec un RX-888 est le cas le plus lourd.
- Une bonne connexion internet : chaque auditeur reçoit un flux continu d'audio et de chute d'eau.
- Pour https://, un nom DNS (un nom de DNS dynamique gratuit suffit).

Chapitre complet : [Guide d'installation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/INSTALLATION.md)

## 2. Installation

### Lancer l'installateur

```bash
cd ~
git clone https://github.com/sv1btl/PhantomSDR-Plus
cd PhantomSDR-Plus
bash install.sh
```

Utilisez le script de votre système ; ils font tous le même travail :

| Système | Script |
|---|---|
| Ubuntu, Debian | `install.sh` |
| Fedora | `install_fedora.sh` |
| Arch | `install_arch.sh` |
| openSUSE Tumbleweed | `install_opensuse.sh` |

L'installateur pose d'abord quelques questions, demande une fois le mot de passe sudo, puis travaille seul : de vingt minutes à plus d'une heure, selon l'ordinateur et selon que RADE est installé ou non. À la fin, il démarre le récepteur et affiche l'adresse qu'utilisent les auditeurs. Chaque exécution écrit un rapport, `install.txt`, avec le résultat de chaque étape.

> **PhantomSDR-Plus tourne déjà ?** Ne le réinstallez pas — mettez-le à jour (chapitre 6).

### Les questions de la station

| # | Question |
|---|---|
| 1 | Quel récepteur — celui qui est branché est reconnu et proposé |
| 2 | Que recevoir — choix tout prêts, ou votre propre fréquence centrale et fréquence d'échantillonnage |
| 3 | Votre station — indicatif, nom, e-mail, locator, ville, antenne |
| 4 | Internet — votre adresse publique ou nom DNS, inscriptions aux annuaires, https |
| 5 | Ports et extras — panneau d'administration, FreeDV RADE, DRM, statistiques, relais WebSDR, démarrage avec l'ordinateur |

Les réponses sont enregistrées dans `station.conf`. Pour les modifier plus tard, reposez les mêmes questions ; ENTRÉE garde chaque réponse :

```bash
bash configure-station.sh          # reposer les questions
bash configure-station.sh --show   # afficher les réponses actuelles
```

### Un seul port sur le routeur

Tout ce qu'utilisent les auditeurs passe par un port public, donc lui seul est redirigé sur le routeur :

| Port | Quoi | Ouvert sur le routeur |
|---|---|---|
| 9000 | la page du récepteur (`proxy.py`), avec `/admin`, `/rade`, `/drm`, `/stats`, `/relay` | **oui, celui-ci seulement** |
| 9001 | le récepteur (spectrumserver) | non |
| 9010 | panneau d'administration | non |
| 9011 | statistiques | non |
| 9012 | décodeur FreeDV RADE | non |
| 9013 | relais de diversité WebSDR | non |
| 9015 | décodeur DRM | non |

Pour https://, redirigez aussi les ports 443 et 80 (chapitre 5).

### Extras proposés par l'installateur

- Décodage de la voix numérique **FreeDV RADE** (`install_rade.sh`, aussi exécutable plus tard).
- Décodage de la radio numérique ondes courtes **DRM**.
- **Autorun spot reporter** : décodage FT8/FT4/WSPR en arrière-plan, avec envoi vers PSK Reporter et WSPRnet.
- **Serveur de statistiques** et **relais WebSDR** (pour la réception en diversité avec des WebSDR).
- **Démarrage avec l'ordinateur.**

Chapitre complet : [Guide d'installation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/INSTALLATION.md)

## 3. Faire fonctionner la station

### Démarrer et arrêter

Chaque récepteur a un script de démarrage à son nom :

```bash
./start-rx888mk2.sh     # ou start-rtl.sh, start-rsp1a.sh, start-airspyhf.sh, …
./stop-websdr.sh        # arrête n'importe quel récepteur
```

Le script de démarrage fait tourner le récepteur en arrière-plan sous un watchdog qui le relance s'il s'arrête, donc **Ctrl+C ne l'arrête pas** — utilisez `./stop-websdr.sh`. La progression est écrite dans `logwebsdr.txt` :

```bash
tail -f logwebsdr.txt
```

Attendez `Server started normally`. Ouvrez ensuite `http://localhost:9000` sur la station, ou `http://YOUR_SERVER_IP:9000` depuis un autre appareil de votre réseau.

### Démarrage avec l'ordinateur

```bash
bash setup-autostart.sh            # le script de démarrage de station.conf
bash setup-autostart.sh --remove   # ne plus démarrer avec l'ordinateur
```

Le récepteur démarre alors avec l'ordinateur sans que personne ne soit connecté, et s'arrête proprement à l'extinction.

### Recompiler

Après une modification du code ou de la page, recompilez avec :

```bash
./recompile.sh --both       # ou --backend / --frontend
```

Chapitre complet : [Guide d'installation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/INSTALLATION.md)

## 4. Le panneau d'administration

### L'ouvrir

L'installateur met le panneau en place si vous répondez oui ; sinon lancez `./setup_admin.sh`. Ouvrez :

```
http://YOUR_SERVER_IP:9000/admin
```

Le premier mot de passe est **`admin`**. À la première connexion, un assistant d'une étape demande un nouveau mot de passe — changez-le tout de suite. Le panneau et le proxy tournent comme services systemd, `phantomsdr-admin` et `phantomsdr-proxy` :

```bash
sudo systemctl restart phantomsdr-admin
```

### Les pages

| Page | Ce qu'elle fait |
|---|---|
| **Dashboard** | État du serveur, CPU et mémoire, log récent, un terminal ; **System Health** (chaque récepteur en service ou non, espace disque, dernier plantage) ; **UPDATES** (mettre à jour PhantomSDR-Plus et RADE, ou revenir à la version précédente) ; les cartes DRM et réception en diversité |
| **Users** | Chaque auditeur : nom ou indicatif, position, adresse, fréquence, mode, décodeur, durée de connexion, carte. **Kick** déconnecte ; **Ban ▾** bannit 8, 16 ou 24 heures, ou un réseau entier (numéro AS ou nom du fournisseur) ; **Time Limiter** |
| **Receivers** | Chaque récepteur, ce qu'il couvre, son gain et s'il est en service ; modifier ses réglages, démarrer, arrêter, renommer, supprimer, en ajouter un |
| **Markers** | Vos propres marqueurs de fréquence, les listes d'émissions HFCC et EiBi, une liste noire |
| **Chat** | Le journal du chat ; supprimer des messages ou tout effacer |
| **Waterfall Message** | Un texte pour un récepteur ou tous : un bandeau, un texte défilant ou écrit dans la chute d'eau |
| **Spot Reporting** | Le décodeur autorun FT8/FT4/JS8/WSPR : bandes, modes, heures, envois |
| **Graphs** | Fréquence, charge et température du CPU et auditeurs, jusqu'à 24 heures |
| **Visitors** | Statistiques privées des visiteurs sur 1 à 31 jours |
| **Settings** | Mot de passe, dossiers, ports, boutons démarrer/arrêter, la carte **HTTPS**, **Thermal Guard**, **Alerts** (e-mail et/ou Telegram quand un récepteur s'arrête ou redémarre, que le CPU surchauffe ou qu'un plantage est enregistré) et **Backup & restore** des réglages de la station |
| **Site Info**, **Config**, **Logs** | Nom, position et description de la station ; modifier les fichiers de configuration ; lire n'importe quel log |

Un bouton **THEME** dans la barre du haut change l'apparence. Le panneau fonctionne aussi sur un téléphone.

### Time Limiter

Sur la page **Users**, la carte **TIME LIMITER** déconnecte les auditeurs qui n'utilisent plus la page : **Off** (par défaut), 15, 30, 60 ou 120 minutes. Utiliser la page, c'est un clic, une touche, un toucher, la molette ou un bouton CAT ; écouter seulement, ou un décodeur qui tourne seul, ne compte pas. L'auditeur est averti une minute avant (*« Are you still there? »* avec **I'm here**) et peut ensuite appuyer sur **Connect again** — personne n'est banni. Les auditeurs sur l'ordinateur de la station ou sur son réseau local ne sont jamais déconnectés.

Chapitre complet : [Panneau d'administration](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/ADMIN_PANEL_SETUP.md)

## 5. Plus de récepteurs, deux ordinateurs, https

### Un second récepteur sur le même ordinateur

```bash
./add-receiver.sh
```

Il demande quel récepteur et ce qu'il doit couvrir, installe son pilote, écrit ses réglages, l'ajoute à `receivers.toml` et le démarre. La page **Receivers** du panneau fait de même avec **ADD NEW RECEIVER**. Les auditeurs voient alors un bouton par récepteur dans l'en-tête de la page ; le changement se fait sans recharger, et **Show All** affiche les chutes d'eau des autres récepteurs sous la leur.

Chapitre complet : [Plusieurs récepteurs](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/MULTI_RECEIVER.md)

### Deux ordinateurs derrière une adresse

Un récepteur sur un second ordinateur du même réseau peut partager l'adresse publique : le `proxy.py` de l'ordinateur public passe chaque auditeur au récepteur choisi. En bref :

- Sur le second ordinateur, dans le `config-….toml` de son récepteur, sous `[server]`, mettez `port=9001`, `host="0.0.0.0"` et `trusted_proxy="<adresse locale de l'ordinateur public>"`.
- Sur l'ordinateur public, ajoutez à `receivers.toml` un bloc avec `host = "<adresse du second ordinateur>"`, puis `sudo systemctl restart phantomsdr-proxy`.
- Sur le routeur, ne redirigez que le port de l'ordinateur public.

Avec `trusted_proxy`, le second récepteur voit l'adresse et la position propres de chaque visiteur, et le panneau de l'ordinateur public liste, éjecte, bannit et limite dans le temps les auditeurs des deux. Installez la même version de PhantomSDR-Plus sur les deux ordinateurs.

Chapitre complet : [Deux ordinateurs, une adresse](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/TWO_COMPUTERS.md)

### https://

Avec https://, le navigateur affiche le cadenas et donne à la page sa meilleure voie audio. Il faut un nom DNS et les ports 443 et 80 redirigés vers la station, en plus du 9000. Choisissez https parmi les questions de la station, ou sur une station qui tourne déjà :

```bash
bash setup-https.sh
bash setup-https.sh --status
```

Il installe Caddy, qui obtient un certificat Let's Encrypt gratuit et le renouvelle seul. L'adresse http continue de fonctionner.

Chapitre complet : [Accès sécurisé (HTTPS)](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/HTTPS.md)

## 6. Garder la station à jour

### Depuis le panneau d'administration

La carte **UPDATES** du Dashboard indique si GitHub a une version plus récente et met à jour d'un bouton ; elle affiche le log et peut revenir à la version précédente. Le décodeur RADE V2 s'y met à jour aussi.

### En ligne de commande

```bash
cd ~/PhantomSDR-Plus
bash update.sh
```

Il montre ce qui changerait et demande **Update these files now?** (ENTRÉE veut dire non). Répondez `y` : il arrête les services de la station, garde une copie de chaque fichier remplacé dans `update-backups/`, écrit les nouveaux fichiers, recompile ce qui a changé et redémarre tout.

- **Vos propres fichiers ne sont jamais touchés** : `station.conf`, les `config-….toml` des récepteurs, les marqueurs, `admin_config.json`, les informations de la station, la liste de fréquences, l'historique du chat, les logs.
- Pour un fichier que vous avez modifié vous-même (un script de démarrage, par exemple), il vous demande : garder le vôtre, prendre le nouveau ou garder les deux.
- **Annuler** la dernière mise à jour : `./update.sh --restore LAST`.
- Une ancienne installation sans `update.sh` le télécharge une fois :

```bash
curl -fLO https://raw.githubusercontent.com/sv1btl/PhantomSDR-Plus/main/update.sh
```

Les décodeurs RADE se mettent à jour avec `./install_rade.sh` (ou `./update_rade.sh` pour le seul V2).

Chapitre complet : [Guide d'installation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/INSTALLATION.md)

## 7. Écouter — la page du récepteur

### Premiers pas

Ouvrez l'adresse de la station dans un navigateur, appuyez sur le bouton de démarrage et **cliquez sur un signal** de la chute d'eau : le récepteur s'y accorde et l'audio démarre. Tapez une fréquence dans la case de fréquence, ou utilisez les boutons de bande.

### Accorder

- **Clic** sur la chute d'eau pour accorder ; **glisser** pour déplacer la vue.
- La **molette** au-dessus de la chute d'eau zoome ; avec **Ctrl** ou **Maj**, elle accorde.
- Les **flèches** accordent depuis n'importe où : Haut/Bas ±10 Hz, Gauche/Droite ±100 Hz ; avec **Maj** ±1 kHz / ±10 kHz, avec **Ctrl** ±100 kHz / ±500 kHz.
- Sur l'affichage de fréquence, la molette ou un clic sur un chiffre le modifie.
- **Échap** ferme la fenêtre ouverte.

### Modes

| Mode | Pour |
|---|---|
| **AM**, **QUAM** | radiodiffusion AM ; QUAM joue la stéréo AM C-QUAM |
| **USB**, **LSB** | phonie amateur (USB au-dessus de 10 MHz, LSB en dessous) et modes numériques (USB) |
| **CW**, **CW-L** | code Morse |
| **FM**, **WBFM** | FM étroite (phonie VHF) ; FM de radiodiffusion large bande |
| **IQ** | le signal brut, pour les logiciels de décodage |
| **RADE**, **DRM** | voix numérique FreeDV ; Digital Radio Mondiale (chapitre 9) |

La bande passante se modifie en faisant glisser ses bords sur la chute d'eau ou dans la fenêtre **IF Filters**.

### Réglages audio

- **AGC** — **Auto** (par défaut), **Fast**, **Medium** ou **Slow** : à quelle vitesse le niveau revient quand un signal faiblit.
- **Réducteurs de bruit** — **NR** (réduction de bruit), **NB** (noise blanker, pour les clics et impulsions), **NS** (suppression du bruit de fond), **AN** (notch automatique, pour les porteuses), **SQL** (squelch automatique) et **AI** (réduction de bruit par IA). Ils se combinent librement et n'agissent jamais sur les décodeurs.
- **Tampon** — si l'audio coupe, montez le tampon d'un cran ; avec une bonne connexion, gardez-le bas pour moins de retard.
- **Mute** et le curseur de **volume**.

### L'affichage

- **S-mètre**, analogique ou numérique, avec maintien **Peak**.
- **Chute d'eau** avec **Auto Adj.** pour les couleurs, spectre 3D, superposition du plan de bandes, marqueurs de fréquence (un clic sur un marqueur accorde et, pour les modes numériques, lance son décodeur) et marqueurs d'activité.
- **Courbe de force du signal** et un analyseur audio.

### Encore sur la page

- **Votre nom ou indicatif** — visible des autres auditeurs et dans le chat.
- **Chat** avec les autres auditeurs.
- **Bookmarks** — enregistrer des fréquences avec un nom, et les partager.
- **Users** — qui écoute et d'où.
- **EiBi schedule** et **Band propagation** — ce qui émet et quelles bandes sont ouvertes.
- **Enregistrement** de l'audio, ou de l'audio avec la chute d'eau.
- **Thème clair** — le bouton soleil/lune passe d'une page claire à une page sombre.
- **Receivers** — sur une station à plusieurs récepteurs, un bouton pour chacun.

### Sur un téléphone

- **`/mobile`** — une page simplifiée sans chute d'eau, environ moitié moins de données : saisie de fréquence, modes, S-mètre, bandes, bookmarks, utilisateurs, chat.
- **La vue étendue** — la page complète en disposition téléphone, avec la chute d'eau ; la fréquence reste au milieu.

### Lecteurs d'écran

La page s'utilise avec un lecteur d'écran : raccourcis avec **Alt+Maj**, et les textes des décodeurs et le chat sont lus.

Chapitre complet : [Guide de l'utilisateur](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/USER_GUIDE.md)

## 8. Décodeurs

Chaque décodeur tourne dans le navigateur de l'auditeur, si bien que chacun peut décoder un signal différent. Lancez-en un avec son bouton dans la rangée **Decoders**, ou mettez **Decoder** sur **ON** et choisissez dans la liste. Son panneau s'ouvre sous les commandes ; le bouton à nouveau, ou **— Select decoder —**, l'arrête. Un clic sur un marqueur de fréquence d'un mode numérique lance aussi son décodeur, et **Decoder ID** reconnaît le mode d'un signal inconnu.

| Décodeur | Ce qu'il décode | Mode habituel |
|---|---|---|
| **FT8**, **FT4**, **FT2** | modes numériques amateurs pour signaux faibles | USB |
| **JS8** | messages clavier JS8Call | USB |
| **WSPR** | balises de propagation à signaux faibles | USB |
| **CW** | code Morse, avec un **CW Browser** qui décode tous les signaux à la fois | CW |
| **QRSS** | balises CW très lentes, en image | USB |
| **FLDIGI** | RTTY, PSK31/63/125, Olivia, Contestia, MFSK, DominoEX, THOR, THROB, Hellschreiber, MT63, FST4W, MSK144, ALE 2G, Packet et APRS | USB (Packet 1200 Bd : FM) |
| **SSTV** | images de télévision à balayage lent | USB |
| **HF FAX** | cartes de fax météo | USB |
| **NAVTEX** | messages de sécurité maritime | USB |
| **SERVICES** | messages d'avions HFDL, RTTY maritime et météo, DSC, signaux horaires, selcall, modes utilitaires | USB |
| **DRM** | radiodiffusion numérique (décodée sur le serveur) | DRM |
| **RADE** | voix numérique FreeDV (décodée sur le serveur) | USB |

Conseils :

- Accordez-vous sur la fréquence que propose le panneau du décodeur, dans le mode indiqué ; la plupart des modes numériques utilisent l'USB.
- Tant qu'un décodeur est ouvert, l'AGC reste sur Slow, et les réducteurs de bruit ne l'atteignent pas : réglez-les librement à l'oreille.
- Les spots FT8, FT4, JS8 et WSPR peuvent être envoyés à PSK Reporter et WSPRnet avec l'indicatif de la station par l'autorun spot reporter (chapitre 4, Spot Reporting).

Chapitre complet : [Décodeurs](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/DECODERS.md)

## 9. RADE et DRM

### FreeDV RADE

**RADE** est le mode de voix numérique de FreeDV : une parole claire tirée de signaux HF faibles, dans environ 1,5 kHz. Les deux versions sont décodées sur le serveur de la station par un petit programme d'appoint, installé avec `install_rade.sh` (l'installateur le propose) :

- **RADE-v2U** — RADE V2, le mode de FreeDV 3.0 et suivants, toujours en USB.
- **RADE-v1U** / **RADE-v1L** — RADE V1, en USB ou LSB.

Appuyez sur le bouton, accordez-vous sur la station à sa fréquence USB, et le panneau indique quand le décodeur est synchronisé et le rapport signal/bruit. En V2, une indication **Tune up / Tune down** apparaît quand la fréquence est décalée d'environ 62 Hz. Un clic sur une station de la liste **FreeDV Reporter** s'y accorde et choisit lui-même la bonne version de RADE. Mettez les décodeurs à jour avec `./install_rade.sh` ou depuis le Dashboard du panneau.

Chapitre complet : [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RADE_README.md)

### DRM

**DRM** (Digital Radio Mondiale) est la radiodiffusion numérique en ondes courtes et moyennes. Appuyez sur **DRM**, choisissez une émission et cliquez sur **⇒ Tune**, ou accordez-vous au centre d'un canal DRM ; dès que **Audio** est vert, le son sort. Le DRM est décodé sur le serveur ; l'opérateur fixe sur le Dashboard combien d'auditeurs DRM sont possibles en même temps.

Chapitre complet : [Décodeurs](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/DECODERS.md)

## 10. Réception en diversité, logiciels KiwiSDR, contrôle du transceiver

### Réception en diversité

Combinez le récepteur avec un second récepteur ailleurs — un autre PhantomSDR-Plus, un KiwiSDR, un UberSDR ou un WebSDR — et entendez toujours le site qui a le meilleur signal. Quand l'un subit un fading, l'autre généralement pas. Tout tourne dans le navigateur de l'auditeur ; seul un WebSDR comme partenaire a besoin du relais WebSDR sur la station.

Chapitre complet : [Réception en diversité](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RECEIVE_DIVERSITY.md)

### Logiciels KiwiSDR

Avec `[kiwi_emulation]` activé dans la configuration du récepteur, les logiciels écrits pour KiwiSDR — AetherSDR, kiwiclient et d'autres — se connectent directement à la station, sur le même port. C'est désactivé tant que vous ne l'activez pas.

Chapitre complet : [Émulation de client KiwiSDR](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/Aether_config.md)

### Contrôle du transceiver

Gardez votre propre transceiver et un récepteur sur la même fréquence, le même mode et le même filtre : tournez le bouton du transceiver et la chute d'eau suit, cliquez sur un signal et le transceiver s'y accorde, et le récepteur peut se taire pendant que vous émettez. Seule votre propre session d'écoute bouge. Trois façons :

- **Desktop PhantomSDR+**, l'application de bureau, avec son menu **Rig** (Linux et Windows).
- Le bouton **TCI-CAT** de la page du récepteur, pour ExpertSDR, AetherSDR, Thetis, ou tout transceiver Hamlib via une petite passerelle.
- **CATsync Tool**, un programme Windows séparé.

Chapitre complet : [Contrôle du transceiver](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RIG_CONTROL.md)

## 11. Protéger la station

### Limites de connexion

Un récepteur public peut être submergé par une adresse qui ouvre de nombreuses sessions. La configuration du récepteur a des limites par adresse sous `[limits]` : `per_ip` (auditeurs par adresse), `per_ip_sockets` et `per_ip_rate`. Un auditeur refusé voit pourquoi, et la page ne réessaie pas d'elle-même. Les bannissements du panneau, y compris ceux de réseaux entiers, s'y ajoutent.

Chapitre complet : [Limites de connexion](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/CONNECTION_LIMITS.md)

### Protection thermique

Un WebSDR occupe le CPU toute la journée. Le thermal guard arrête le serveur si le CPU surchauffe et le redémarre une fois refroidi, avec des seuils tirés de votre propre CPU. Il est livré en mode journal seulement : rien n'est protégé tant que vous ne choisissez pas un mode — panneau → **Settings** → **THERMAL GUARD** → **MODE** → `stop+restart`.

Chapitre complet : [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/THERMAL_GUARD.md)

### Statistiques

Le serveur de statistiques facultatif rassemble les statistiques des auditeurs pour la page publique **Statistics** ; la page **Visitors** du panneau garde des statistiques privées pour l'opérateur.

Chapitre complet : [Serveur de statistiques](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_fr.md)

## 12. Dépannage

### Pour les auditeurs

| Problème | Essayez |
|---|---|
| Pas de son | Appuyez sur le bouton de démarrage ; vérifiez que l'onglet et l'ordinateur ne sont pas en sourdine ; cliquez sur un signal fort ; essayez un autre mode ; rechargez la page (F5). |
| Son déformé | Baissez le volume, utilisez le bon mode (signal AM en AM), resserrez le filtre. |
| Le son coupe ou arrive en retard | Montez le tampon d'un cran ; préférez le Wi-Fi ou le câble aux données mobiles ; fermez les autres onglets. |
| La chute d'eau s'arrête | Vérifiez la connexion, fermez les autres onglets, rechargez la page. |
| *Disconnected … without activity* | Le Time Limiter de la station ; appuyez sur **Connect again**. |

### Pour les opérateurs

| Problème | Vérifiez |
|---|---|
| L'installation a échoué | Lisez `install.txt` : il indique quelle étape a échoué et pourquoi. Relancez l'installateur après la correction. |
| Le récepteur ne démarre pas | `tail -f logwebsdr.txt` ; le récepteur est-il branché ? Lancez `./stop-websdr.sh`, puis de nouveau le script de démarrage. |
| L'appareil est introuvable | Débranchez-le et rebranchez-le ; déconnectez-vous puis reconnectez-vous après l'installation (droits de groupe). Pour un RTL-SDR, le pilote DVB-T du noyau ne doit pas le tenir. |
| Pas de page depuis d'autres ordinateurs | Le pare-feu, et la redirection du port public (9000) sur le routeur. |
| Port déjà utilisé | Un autre programme ou une seconde copie du récepteur : `./stop-websdr.sh`, puis redémarrez. |
| Le panneau ne s'ouvre pas | `sudo systemctl status phantomsdr-admin phantomsdr-proxy` ; redémarrez-les. |
| https ne fonctionne pas | `bash setup-https.sh --status` ; ports 443 et 80 redirigés, le nom DNS pointant vers votre adresse. |
| Après une mise à jour, quelque chose ne va pas | `./update.sh --restore LAST`, ou **back to previous** sur le Dashboard. |

Chapitres complets : [Guide d'installation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/INSTALLATION.md), [Guide de l'utilisateur](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/USER_GUIDE.md)

## 13. Pour aller plus loin

La documentation complète est sur GitHub, en sept langues : <https://github.com/sv1btl/PhantomSDR-Plus/tree/main/docs>

| Chapitre | Sujet |
|---|---|
| [Guide d'installation](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/INSTALLATION.md) | prérequis, installateurs, configuration, récepteurs, mise à jour, dépannage |
| [Panneau d'administration](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/ADMIN_PANEL_SETUP.md) | chaque page du panneau |
| [Guide de l'utilisateur](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/USER_GUIDE.md) | chaque commande de la page du récepteur |
| [Décodeurs](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/DECODERS.md) | chaque décodeur, ses fréquences et ses réglages |
| [RADE README](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RADE_README.md) | FreeDV RADE V1 et V2 |
| [Plusieurs récepteurs](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/MULTI_RECEIVER.md), [Deux ordinateurs](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/TWO_COMPUTERS.md), [HTTPS](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/HTTPS.md) | stations plus grandes et accès sécurisé |
| [Réception en diversité](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RECEIVE_DIVERSITY.md), [Contrôle du transceiver](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/RIG_CONTROL.md), [Émulation KiwiSDR](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/Aether_config.md) | écouter avec deux récepteurs, avec son transceiver, avec des logiciels KiwiSDR |
| [Limites de connexion](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/CONNECTION_LIMITS.md), [Thermal Guard](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/THERMAL_GUARD.md), [Serveur de statistiques](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/sdr-stats/readme_fr.md) | protéger et surveiller la station |
| [Annexe](https://github.com/sv1btl/PhantomSDR-Plus/blob/main/docs/fr/Appendix.md) | chaque commande dans un tableau |
