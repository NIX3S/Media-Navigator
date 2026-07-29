<div align="center">

# 📺 Media Navigator

### Un serveur media centralisé avec télécommande mobile synchronisée

*Un seul serveur Python (Flask + Socket.IO) pour piloter TV, vidéos, jeux et streaming depuis votre téléphone, en temps réel et sans rechargement de page.*

***







</div>

***

# 📖 Présentation

**Media Navigator** est un serveur media local conçu pour centraliser et piloter l'ensemble de vos contenus (TV, vidéos, jeux, streaming) depuis une interface unique affichée sur votre téléviseur, avec une télécommande mobile synchronisée en temps réel.

Le projet remplace tous les anciens fichiers dispersés (TVTEST.py, app.py, 4_GPT.py, telecommande.py, Main.py, Testflask.py, etc.) par une architecture propre et modulaire.

Fonctionnalités principales :

- **Écran TV** : interface optimisée pour affichage en plein écran sur PC branché à la télé
- **Télécommande mobile** : interface tactile synchronisée en temps réel via WebSocket
- **Chaînes TV** : lecture de fichiers M3U locaux + catalogue IPTV mondial (iptv-org)
- **Vidéos/Photos** : navigation dans un dossier local
- **Jeux** : lancement rapide d'exécutables configurés
- **Streaming** : accès direct aux apps web (Netflix, YouTube, Disney+, Prime Video...)
- **Synchronisation temps réel** : plus de rechargement de page toutes les 2-4 secondes

***

# ✨ Pourquoi Media Navigator ?

Les solutions media existantes (Kodi, Plex, etc.) sont souvent :

- complexes à configurer
- limitées dans leurs fonctionnalités
- dépendantes de services cloud
- peu flexibles pour intégrer des sources personnalisées

Media Navigator propose une approche différente :

- **100% local** : aucun contenu ne quitte votre réseau
- **Temps réel** : WebSocket pour une réactivité instantanée
- **Modulaire** : chaque fonctionnalité est isolée dans un module
- **Extensible** : ajouter une commande prend 5 minutes
- **Léger** : un seul serveur Python, deux pages HTML

***

# 🌟 Fonctionnalités

## 📺 Écran TV

Interface optimisée pour affichage en plein écran (F11) sur le PC branché à la télé.

Fonctionnalités :

- navigation dans les chaînes TV (locales + IPTV monde)
- lecture de vidéos et photos
- lancement de jeux
- accès aux apps de streaming
- indicator de connexion WebSocket (🟢/🔴 en bas à droite)

***

## 📱 Télécommande mobile

Interface tactile à ouvrir depuis le navigateur du téléphone (même réseau wifi que le PC).

Fonctionnalités :

- toutes les commandes accessibles en un clic
- synchronisation temps réel avec l'écran TV
- badge de connexion (🟢 Connecté / 🟡 En cours / 🔴 Erreur)
- navigation par pavé numérique, CH+/CH-, volume

***

## 📡 Chaînes TV

Deux sources de chaînes sont supportées :

### Chaînes locales

- votre fichier M3U personnel (`config.M3U_FILE`)
- chargement et parsing via `channels.py`

***

### IPTV monde

- catalogue public [iptv-org/iptv](https://github.com/iptv-org/iptv)
- sélection par pays depuis la télécommande (onglet TV → "🌍 IPTV monde")
- navigation au CH+/CH-/pavé numérique comme d'habitude
- mise en cache en mémoire après le premier appel (`iptv_catalog.py`) pour éviter de re-télécharger à chaque zap

> ⚠️ **Important** : ce sont des flux publics communautaires, pas un service officiel. iptv-org ne garantit ni la disponibilité, ni la légalité d'un flux donné selon votre pays. Voir leur README pour plus de détails. Nécessite un accès internet sur le PC qui fait tourner `server.py`.

***

## 🎬 Vidéos et Photos

- navigation dans un dossier local configuré (`config.VIDEO_FOLDER`)
- affichage des vignettes
- lecture directe dans le navigateur

***

## 🎮 Jeux

- lancement rapide d'exécutables configurés
- dictionnaire `GAMES` dans `config.py` : nom → chemin de l'exécutable

***

## 📺 Streaming

- accès direct aux apps web (Netflix, YouTube, Disney+, Prime Video...)
- dictionnaire `STREAMING_APPS` dans `config.py` : nom → URL
- **Extension Chrome optionnelle** : navigation aux flèches haut/bas entre les catégories sur Netflix, Disney+ et Prime Video

***

# 🏗️ Architecture

```text
media-navigator/
│
├── server.py               # Serveur Flask + Socket.IO (routes web + commandes WebSocket)
├── config.py               # Configuration (M3U, dossiers, jeux, apps streaming)
├── requirements.txt
│
├── channels.py             # Lecture du fichier M3U
├── iptv_catalog.py         # Catalogue IPTV mondial (mise en cache)
├── actions.py              # Clavier / souris / volume / lancement de jeux et apps
│
├── templates/
│   ├── tv.html             # Interface écran TV
│   └── remote.html         # Interface télécommande mobile
│
└── extension/              # Extension Chrome (optionnelle)
    ├── manifest.json
    ├── content.js
    └── styles.css
```

***

## Modules isolés

Chaque fonctionnalité est isolée dans un module :

| Module | Description |
|--------|-------------|
| `channels.py` | Lecture et parsing du fichier M3U |
| `iptv_catalog.py` | Catalogue IPTV mondial (mise en cache mémoire) |
| `actions.py` | Simulation clavier / souris / volume / lancement de jeux et apps |
| `server.py` | Routes web + commandes WebSocket |
| `templates/tv.html` | Interface affichée sur le PC (écran TV) |
| `templates/remote.html` | Interface affichée sur le téléphone (télécommande) |

> Les fichiers `getWindow.py`, `bringwindow.py`, `killproc.py`, `emulator_wii.py`, `navigateur.py` ne sont pas repris ici — ce sont des utilitaires ponctuels (gestion de fenêtres, ADB, Selenium) qui n'ont pas leur place dans le cœur de l'appli.

***

# 🧩 Flux de synchronisation

```text
Téléphone (remote.html)
        │
        │ Clic bouton
        │ cmd("mon_action", {...})
        ▼
Serveur (server.py)
        │
        │ handle_command()
        │ socketio.emit(...)
        ▼
PC (tv.html)
        │
        │ Réaction instantanée
        ▼
Affichage TV mis à jour
```

> **Plus de `setInterval`** qui recharge la page toutes les 2-4 secondes comme dans les anciennes versions. Tout passe par WebSocket pour une réactivité instantanée.

***

# 📋 Prérequis

Avant de lancer Media Navigator, assurez-vous de disposer de :

| Logiciel | Version recommandée |
|----------|--------------------|
| Python | 3.8+ |
| pip | dernière version |
| Navigateur Web | Chrome, Firefox, Edge (PC et mobile) |

***

# 🚀 Installation

## 1. Installer les dépendances

```bash
pip install -r requirements.txt
```

***

## 2. Configurer

Ouvrez `config.py` et adaptez à votre PC :

| Paramètre | Description | Exemple |
|-----------|-------------|---------|
| `M3U_FILE` | Chemin vers votre fichier M3U local (chaînes TV) | `"C:/Users/.../playlist.m3u"` |
| `VIDEO_FOLDER` | Dossier de vos vidéos/photos | `"D:/Videos"` |
| `GAMES` | Dictionnaire nom → chemin de l'exécutable | `{"RetroArch": "C:/Games/RetroArch.exe"}` |
| `STREAMING_APPS` | Dictionnaire nom → URL | `{"Netflix": "https://netflix.com"}` |

***

## 3. Lancer le serveur

```bash
python server.py
```

***

## 4. Ouvrir l'écran TV

Sur le PC :

1. Ouvrez Chrome sur `http://localhost:8080/`
2. Passez en plein écran (F11)

***

## 5. Ouvrir la télécommande

Sur le téléphone (même réseau wifi) :

1. Trouvez l'adresse IP locale du PC (`ipconfig` sous Windows → IPv4 Address, ex: `192.168.1.42`)
2. Ouvrez `http://192.168.1.42:8080/remote`

***

# 📱 Extension Chrome (optionnelle)

Le dossier `extension/` corrige un mélange de fichiers (le JS était dans `styles.css`, le JSON dans `content.js`, etc.).

## Installation

1. Allez sur `chrome://extensions`
2. Activez le **"mode développeur"**
3. Cliquez sur **"Charger l'extension non empaquetée"**
4. Sélectionnez le dossier `extension/`

## Utilisation

L'extension permet de naviguer aux flèches haut/bas entre les catégories sur Netflix, Disney+ et Prime Video.

***

# 🔧 Dépannage

## La télécommande ne réagit pas aux clics

Depuis cette version, la page `/remote` affiche un badge en haut :

### 🟢 Connecté au serveur

La connexion WebSocket fonctionne.

Si les boutons ne font toujours rien :

1. Ouvrez la console du serveur (la fenêtre où tourne `python server.py`)
2. Chaque commande cliquée doit afficher `[server] Commande reçue : {...}`
3. Si rien n'apparaît, la commande ne part pas du téléphone
4. Regardez la console du navigateur du téléphone si vous pouvez y accéder (ex: `chrome://inspect` depuis un PC relié en USB)

***

### 🟡 Connexion en cours / 🔴 Erreur de connexion

Le téléphone n'arrive pas à établir la connexion WebSocket avec le serveur.

**Vérifiez dans l'ordre** :

1. **Même réseau wifi** : le téléphone et le PC sont bien sur le même réseau (pas de VPN actif sur l'un des deux, pas d'"isolation clients" activée sur votre box)
2. **Adresse IP correcte** : l'IP utilisée est la bonne et n'a pas changé (`ipconfig` côté PC → IPv4 Address). Une IP obtenue en DHCP peut changer après un redémarrage.
3. **Pare-feu Windows** : le port 8080 n'est pas bloqué (à la première exécution, Windows demande en général d'autoriser Python sur les réseaux privés — vérifiez que vous avez bien cliqué "Autoriser")
4. **Console du serveur** : aucune erreur au démarrage ou lors de la connexion

***

## Indicator de connexion TV

L'écran TV affiche désormais une petite pastille en bas à droite (🟢/🔴) pour vérifier que lui-même est bien connecté au serveur.

Utile pour savoir si le problème vient de la télécommande, de l'écran, ou des deux.

***

# 🐛 Bugs corrigés depuis la version précédente

| Bug | Correction |
|-----|------------|
| `socketio.emit(..., broadcast=True)` faisait planter le serveur | Le paramètre `broadcast` n'existe plus dans les versions récentes de flask-socketio/python-socketio. Un `emit()` appelé directement sur l'instance `socketio` part déjà vers tous les clients par défaut, donc le paramètre a simplement été retiré. |
| Le handler `connect` devait accepter un argument (`auth=None`) | Les versions récentes de python-socketio le lui passent toujours. L'argument a été ajouté. |

***

# 🛠️ Étendre le projet

Pour ajouter une commande (ex: un bouton "Netflix rechercher") :

## 1. Ajouter un bouton dans `remote.html`

```html
<button onclick="cmd('mon_action', {param: 'valeur'})">Mon Action</button>
```

***

## 2. Gérer la commande dans `server.py`

Dans `handle_command()` :

```python
if command == 'mon_action':
    # Votre logique ici
    pass
```

***

C'est tout ! Chaque fonctionnalité est isolée dans un module, donc vous ne modifiez que ce dont vous avez besoin.

***

# ⚠️ Limites à connaître

- **Extension Chrome** : ne fonctionne que sur Chrome/Edge (pas Firefox, Safari)
- **IPTV monde** : nécessite un accès internet sur le PC, les flux ne sont pas garantis (disponibilité, légalité selon votre pays)
- **WebSocket** : nécessite que le téléphone et le PC soient sur le même réseau wifi (pas de traversée de NAT automatique)
- **Pare-feu Windows** : peut bloquer le port 8080 à la première exécution (autoriser Python sur les réseaux privés)

***

# 🛣️ Roadmap

## Fonctionnalités actuelles

- [x] Écran TV optimisé plein écran
- [x] Télécommande mobile synchronisée
- [x] Chaînes TV locales (M3U)
- [x] IPTV mondial (iptv-org)
- [x] Vidéos et photos locales
- [x] Lancement de jeux
- [x] Apps de streaming (Netflix, YouTube...)
- [x] Extension Chrome pour navigation Netflix/Disney+/Prime
- [x] Indicateurs de connexion WebSocket
- [x] Mise en cache du catalogue IPTV

***

## Évolutions prévues

- [ ] Support de sous-titres pour les vidéos
- [ ] Historique des chaînes regardées
- [ ] Favoris de chaînes
- [ ] Recherche dans le catalogue IPTV
- [ ] Support de Chromecast / AirPlay
- [ ] Mode "kiné" (navigation sans télécommande, juste avec l'écran TV)
- [ ] Intégration de l'émulateur Android TV (via `emulator_wii.py` si demandé)

***

# 💡 Bonnes pratiques

Quelques recommandations pour tirer le meilleur parti de Media Navigator :

- **garder le PC et le téléphone sur le même réseau** : essentiel pour que WebSocket fonctionne
- **fixer l'IP du PC en DHCP statique** : évite que l'adresse change après un redémarrage (à configurer dans votre box)
- **autoriser Python dans le pare-feu** : à la première exécution, cliquez bien "Autoriser" quand Windows demande
- **utiliser l'extension Chrome** : très pratique pour naviguer dans Netflix/Disney+/Prime sans clavier
- **mettre en cache le catalogue IPTV** : le premier chargement peut prendre quelques secondes, mais les suivants sont instantanés
- **tester la connexion WebSocket** : les indicateurs 🟢/🟡/🔴 aident à diagnostiquer rapidement les problèmes

***

# ❓ FAQ

## Pourquoi utiliser Flask + Socket.IO plutôt que du simple HTTP ?

Socket.IO permet une communication bidirectionnelle en temps réel entre le serveur et les clients. Contrairement à du polling HTTP (requêtes répétées toutes les 2-4 secondes comme dans les anciennes versions), WebSocket maintient une connexion ouverte et pousse les mises à jour instantanément.

***

## Les données quittent-elles mon réseau ?

Non.

Tout fonctionne en local. Seul le catalogue IPTV nécessite un accès internet pour télécharger la liste des chaînes (une fois, mise en cache ensuite), mais les flux vidéo sont streamés directement depuis leur source vers votre PC.

***

## Puis-je utiliser Media Navigator sans fichier M3U ?

Oui.

Le module IPTV monde fonctionne indépendamment. Vous pouvez aussi n'utiliser que les fonctionnalités vidéos, jeux et streaming.

***

## Que faire si l'extension Chrome ne fonctionne pas ?

Vérifiez que :

1. Vous êtes bien sur Chrome ou Edge (pas Firefox, Safari)
2. L'extension est bien activée (`chrome://extensions`)
3. Vous êtes sur un site supporté (Netflix, Disney+, Prime Video)
4. La console de l'extension (`chrome://extensions` → "inspecter" sur l'extension) n'affiche pas d'erreur

***

## Puis-je ajouter mes propres apps de streaming ?

Oui.

Ajoutez simplement une entrée dans `STREAMING_APPS` dans `config.py` :

```python
STREAMING_APPS = {
    "Netflix": "https://netflix.com",
    "MonApp": "https://mon-app.com",
}
```

***

# 📚 Documentation

| Fichier | Description |
|---------|-------------|
| **server.py** | Serveur Flask + Socket.IO (routes web + commandes WebSocket) |
| **config.py** | Configuration (M3U, dossiers, jeux, apps streaming) |
| **channels.py** | Lecture et parsing du fichier M3U |
| **iptv_catalog.py** | Catalogue IPTV mondial (mise en cache mémoire) |
| **actions.py** | Simulation clavier / souris / volume / lancement de jeux et apps |
| **templates/tv.html** | Interface écran TV |
| **templates/remote.html** | Interface télécommande mobile |
| **extension/** | Extension Chrome pour navigation Netflix/Disney+/Prime |

***

# 🙏 Remerciements

Media Navigator s'appuie sur plusieurs projets open source remarquables.
Merci notamment à leurs auteurs et communautés :

- [Flask](https://flask.palletsprojects.com/)
- [Socket.IO](https://socket.io/)
- [iptv-org](https://github.com/iptv-org/iptv)
- [python-socketio](https://github.com/miguelgrinberg/python-socketio)

***

# 📄 Licence

Ce projet est distribué sous licence **MIT**.

Vous êtes libre de :

- utiliser
- modifier
- distribuer
- adapter

le projet conformément aux conditions de cette licence.

***

# ❤️ À propos

Media Navigator est avant tout un outil personnel conçu pour centraliser et piloter l'ensemble de ses contenus media (TV, vidéos, jeux, streaming) depuis une interface unique, sans dépendre de solutions toutes faites souvent limitées ou coûteuses.

L'objectif est de proposer une solution simple, modulaire et entièrement locale, permettant d'afficher un écran TV optimisé sur un PC branché à la télé, de le piloter en temps réel depuis un téléphone via WebSocket, et d'intégrer facilement de nouvelles fonctionnalités au fil des besoins.

Le projet continuera d'évoluer au rythme des besoins et des nouvelles fonctionnalités utiles.

***

<div align="center">

## ⭐ Si ce projet vous plaît, n'hésitez pas à lui attribuer une étoile sur GitHub !

**Bon divertissement avec Media Navigator ! 📺**

</div>
