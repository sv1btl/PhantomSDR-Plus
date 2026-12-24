# Deux ordinateurs, une adresse — Manuel du sysop

**Deux ordinateurs PhantomSDR-Plus sur le même réseau, accessibles par une seule adresse publique, avec des boutons sur la page pour passer de l'un à l'autre.**

Ce n'est pas un cluster : les deux ordinateurs ne partagent pas leur processeur et ne se fondent pas en un seul récepteur. Chacun garde sa propre radio, sa cascade, son chat et son panneau d'administration. Pour plusieurs récepteurs sur **un** ordinateur, voir [Plusieurs récepteurs](MULTI_RECEIVER.md).

Les exemples utilisent `192.168.1.10` pour l'ordinateur public, `192.168.1.20` pour le second, le nom DNS `myname.ddns.net` et les ports que propose `install.sh`. Mettez les vôtres à la place. Donnez aux deux ordinateurs une adresse locale fixe et installez la même version de PhantomSDR-Plus sur les deux.

---

## Fonctionnement

```
visiteur ──► routeur ──► proxy.py (192.168.1.10:9000) ──┬──► récepteur principal  127.0.0.1:9001
                                                        └──► second récepteur  192.168.1.20:9001
```

Tous les visiteurs arrivent sur l'ordinateur public. Son `proxy.py` lit `receivers.toml` et transmet chaque visiteur au récepteur choisi :

- `http://myname.ddns.net:9000/?rx=main` — récepteur principal
- `http://myname.ddns.net:9000/?rx=second` — second récepteur

Une adresse sans `?rx=` ouvre le dernier récepteur utilisé par le visiteur et, à la première visite, le principal.

---

## 1. Le second ordinateur (192.168.1.20)

Dans le `config-….toml` qu'utilise son récepteur, réglez `port` là où il se trouve déjà sous `[server]` et ajoutez-y la ligne `trusted_proxy` ; n'ajoutez pas de seconde section `[server]` :

```toml
[server]
port=9001
trusted_proxy="192.168.1.10"
```

Si `[server]` contient une ligne `host="127.0.0.1"`, remplacez-la par `host="0.0.0.0"`, sinon l'ordinateur public ne peut pas atteindre le récepteur.

`trusted_proxy` est l'adresse locale de l'ordinateur public. De cette seule adresse ce récepteur croit l'adresse propre du visiteur, que `proxy.py` transmet, et il permet au seul panneau d'administration de cet ordinateur de lire sa liste d'auditeurs, d'éjecter, de lever les bannissements et de régler le Time Limiter. Chaque visiteur apparaît ainsi avec sa propre position, et les limites par IP et le Time Limiter comptent chaque visiteur séparément. Plusieurs adresses se séparent par des virgules. N'exécutez pas `setup-firewall.sh` ici : c'est l'ordinateur public qui fait face à internet.

Dans `frontend/site_information.json` et dans `frontend/dist/site_information.json`, mettez :

```json
"siteReceiverId": "second",
"siteReceiversList": "",
"siteIP": "http://myname.ddns.net:9000",
```

`siteReceiverId` doit être identique à l'`id` de `receivers.toml` ci-dessous. Redémarrez le récepteur. Si cet ordinateur a un pare-feu, autorisez `192.168.1.10` à atteindre le port 9001.

---

## 2. L'ordinateur public (192.168.1.10)

Vérifiez d'abord qu'il atteint le second :

```bash
curl -I http://192.168.1.20:9001/
```

N'importe quelle réponse HTTP convient. Créez ensuite `receivers.toml` dans le dossier PhantomSDR-Plus ; si le fichier existe déjà, ajoutez seulement le second bloc :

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

Ne mettez pas de `launcher` dans le second bloc : cet ordinateur ne démarre pas ce récepteur. Ne mettez pas non plus d'`url`, et les boutons restent sur l'adresse ouverte par le visiteur, http ou https. Redémarrez le proxy :

```bash
sudo systemctl restart phantomsdr-proxy
```

---

## 3. Le routeur

Redirigez le port public (TCP 9000) vers `192.168.1.10`. Ne redirigez rien vers `192.168.1.20`.

---

## 4. Uniquement https://, sans port dans l'adresse

Les deux mêmes récepteurs peuvent se trouver derrière `https://myname.ddns.net/` seulement :

```
visiteur ──► routeur 443 ──► Caddy / nginx ──► proxy.py (192.168.1.10:9014) ──► récepteur principal / second récepteur
```

Il y a deux proxys, chacun avec son rôle : celui de https (Caddy, nginx …) détient le certificat, et `proxy.py` choisit le récepteur. Le proxy https doit tout envoyer à `proxy.py` sur le port 9014, jamais directement à un récepteur.

- **Pas encore de proxy https :** exécutez `bash setup-https.sh` sur l'ordinateur public. Il installe Caddy et obtient le certificat.
- **Votre propre reverse proxy :** exécutez `bash configure-station.sh` sur l'ordinateur public et choisissez **3** à la question https ; `bash configure-station.sh --proxy-guide` affiche les réglages à y mettre. Voir [Votre propre reverse proxy](HTTPS.md#votre-propre-reverse-proxy).
- **Routeur :** redirigez TCP 80 et 443 vers l'ordinateur où tourne le proxy https, et supprimez la redirection du port 9000.
- **Second ordinateur :** mettez `"siteIP": "https://myname.ddns.net"` dans les deux fichiers de l'étape 1. Il n'a pas besoin de son propre certificat.

Vérifiez avec `bash setup-https.sh --status`, puis depuis l'extérieur de votre réseau, par exemple avec un téléphone en données mobiles.

Sans le port public 9000, vous perdez ce qui ne fonctionne qu'en http simple :

- les entrées de websdr.org et de sdr-list.xyz utilisent l'adresse http et risquent de ne plus fonctionner ;
- les programmes Kiwi ne peuvent pas se connecter de l'extérieur ;
- les stations qui n'utilisent que http ne peuvent pas prendre votre récepteur comme partenaire de diversité ;
- les anciens liens avec `:9000` ne fonctionnent plus.

---

## Bon à savoir

- **Panneaux d'administration.** Chaque ordinateur garde le sien. Démarrez, arrêtez et mettez à jour le second récepteur depuis son propre panneau. La page **Users** de l'ordinateur public liste les auditeurs des deux ordinateurs, avec leur position et sur la carte ; la colonne **RX** indique le récepteur de chacun.
- **Éjecter, bannir et le Time Limiter** depuis le panneau de l'ordinateur public : ils agissent sur les deux ordinateurs. Un Time Limiter enregistré là est envoyé chaque minute au second récepteur et remplace celui réglé sur son propre panneau.
- **Liste des auditeurs.** L'onglet **Users** de chaque récepteur montre ses propres auditeurs avec leur propre position, de même que les noms sur la chute d'eau.
- **RADE, DRM et statistiques** viennent de l'ordinateur public pour les deux récepteurs.
- **Les programmes Kiwi** arrivent toujours sur le récepteur principal.
- **Annuaires.** Désactivez les entrées propres au second récepteur dans sa configuration : `register_online=false` sous `[websdr]` et `enabled=false` sous `[websdr.org]`.

---

## Dépannage

| Symptôme | À vérifier |
|---|---|
| `curl` ne reçoit aucune réponse | Le second récepteur est arrêté, a `host="127.0.0.1"`, ou un pare-feu bloque le port 9001. |
| Le second bouton manque | Le proxy n'affiche pas un récepteur qu'il ne peut pas atteindre : refaites le test avec `curl`. Après avoir créé `receivers.toml`, redémarrez le proxy. |
| Le quatrième auditeur est refusé sur le second récepteur, ou tous les auditeurs du second récepteur apparaissent comme Local | `trusted_proxy` manque ou n'est pas l'adresse locale de l'ordinateur public ; corrigez-le et redémarrez le récepteur. |
| La page **Users** de l'ordinateur public indique *Not listed: SECOND: … does not let this computer in* | Le second ordinateur a une version plus ancienne (mettez-le à jour), ou `trusted_proxy` y manque. *no answer* signifie que le second récepteur est arrêté ou qu'un pare-feu bloque le port 9001. |
| La page du second récepteur met le principal en évidence | Le second ordinateur a une version plus ancienne, qui ne se fie qu'à `siteReceiverId` : donnez-lui l'`id` de `receivers.toml`, ou mettez cet ordinateur à jour. |
| Les réglages ont disparu après `configure-station.sh` sur le second ordinateur | Il réécrit `siteIP` : remettez l'adresse publique dans les deux fichiers. |
