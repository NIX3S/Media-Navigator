"""
Serveur unique pour le Media Navigator.

Deux pages :
  - "/"        : écran TV, à ouvrir en plein écran sur le PC
  - "/remote"  : télécommande, à ouvrir depuis le navigateur du téléphone

Deux sources de chaînes TV :
  - "local" : ton fichier M3U (config.M3U_FILE)
  - "iptv"  : le catalogue public iptv-org, choisi par pays
              (voir iptv_catalog.py)

Lancement (Windows, natif — pas WSL, voir README) :
    pip install -r requirements.txt
    python server.py
Puis sur le PC : Chrome plein écran sur http://localhost:8080/
Sur le téléphone (même wifi) : http://<IP-du-PC>:8080/remote
"""

import os

from flask import Flask, abort, jsonify, render_template, request, send_from_directory
from flask_socketio import SocketIO

import actions
import channels as channels_mod
import config
import iptv_catalog

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-key-change-me"

# async_mode="threading" : serveur de dev Werkzeug + threads standards.
# Évite de dépendre d'eventlet/gevent (pénibles à installer sous Windows).
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

LOCAL_CHANNELS = channels_mod.load_channels(config.M3U_FILE)

state = {
    "mode": "menu",         # menu | tv | games | streaming | files
    "channel_source": "local",  # "local" | "iptv"
    "country_code": None,       # code pays iptv-org si channel_source == "iptv"
    "channel_index": 0,
}


def active_channels():
    """Retourne la liste [(nom, url)] actuellement sélectionnée (locale ou iptv-org)."""
    if state["channel_source"] == "iptv" and state["country_code"]:
        return iptv_catalog.get_channels_for_country(state["country_code"])
    return LOCAL_CHANNELS


def current_channel():
    chans = active_channels()
    if not chans:
        return None
    index = state["channel_index"] % len(chans)
    name, url = chans[index]
    return {
        "index": index,
        "name": name,
        "url": url,
        "total": len(chans),
        "source": state["channel_source"],
        "country_code": state["country_code"],
    }


def broadcast_state():
    # Appelé sur l'instance SocketIO (pas le helper flask_socketio.emit()),
    # donc part par défaut vers TOUS les clients connectés (écran TV +
    # éventuelles télécommandes) sans avoir besoin d'un paramètre broadcast
    # (ce paramètre n'existe d'ailleurs plus dans les versions récentes de
    # flask-socketio / python-socketio et fait planter le serveur si on le
    # passe).
    socketio.emit(
        "state_update",
        {"mode": state["mode"], "channel": current_channel()},
    )


# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------

@app.route("/")
def tv_screen():
    return render_template("tv.html")


@app.route("/remote")
def remote_screen():
    return render_template("remote.html")


# --------------------------------------------------------------------------
# API en lecture seule
# --------------------------------------------------------------------------

@app.route("/api/games")
def api_games():
    return {"games": [{"name": n} for n in config.GAMES]}


@app.route("/api/streams")
def api_streams():
    return {"streams": [{"name": n} for n in config.STREAMING_APPS]}


@app.route("/api/files")
def api_files():
    try:
        names = sorted(os.listdir(config.VIDEO_FOLDER))
    except FileNotFoundError:
        names = []
    files = [n for n in names if n.lower().endswith(config.VIDEO_EXTENSIONS)]
    photos = [n for n in names if n.lower().endswith(config.IMAGE_EXTENSIONS)]
    return {"files": files, "photos": photos}


@app.route("/media/<path:filename>")
def media(filename):
    target = os.path.abspath(os.path.join(config.VIDEO_FOLDER, filename))
    if not target.startswith(os.path.abspath(config.VIDEO_FOLDER)):
        abort(403)
    return send_from_directory(config.VIDEO_FOLDER, filename)


@app.route("/api/countries")
def api_countries():
    """Liste des pays disponibles côté iptv-org (mise en cache, voir iptv_catalog.py)."""
    return {"countries": iptv_catalog.get_countries()}


@app.route("/api/channels")
def api_channels():
    """Liste des chaînes actuellement actives (source locale ou pays iptv-org en cours)."""
    chans = active_channels()
    return {
        "source": state["channel_source"],
        "country_code": state["country_code"],
        "channels": [{"index": i, "name": n} for i, (n, _u) in enumerate(chans)],
    }


@app.route("/api/select-source")
def api_select_source():
    """
    Bascule la source de chaînes.
    ?source=local
    ?source=iptv&country=fr
    Répond immédiatement avec la nouvelle liste de chaînes (pratique pour
    remplir un <select> côté télécommande sans attendre un aller-retour
    WebSocket), et notifie aussi l'écran TV en temps réel.
    """
    source = request.args.get("source", "local")
    if source == "iptv":
        code = request.args.get("country", "").lower()
        if not code:
            return jsonify({"error": "paramètre 'country' manquant"}), 400
        # Déclenche le téléchargement (ou lit le cache) avant de changer
        # l'état, pour ne jamais afficher une liste vide sur l'écran TV le
        # temps du fetch.
        iptv_catalog.get_channels_for_country(code)
        state["channel_source"] = "iptv"
        state["country_code"] = code
    else:
        state["channel_source"] = "local"
        state["country_code"] = None

    state["channel_index"] = 0
    state["mode"] = "tv"
    broadcast_state()
    return api_channels()


# --------------------------------------------------------------------------
# Commandes envoyées par la télécommande (WebSocket)
# --------------------------------------------------------------------------

@socketio.on("command")
def handle_command(data):
    action = data.get("action")
    print(f"[server] Commande reçue : {data}")  # diagnostic — visible dans la console du serveur
    chans = active_channels()

    if action == "mode":
        state["mode"] = data.get("mode", "menu")
        if state["mode"] == "menu":
            # On a pu ouvrir une app de streaming dans un nouvel onglet
            # Chrome (ex: YouTube), qui a pris le focus. On ramène l'onglet
            # TV au premier plan pour que "Menu" ait un effet visible.
            actions.focus_main_tab()

    elif action == "channel_delta":
        if chans:
            state["mode"] = "tv"
            state["channel_index"] = (
                state["channel_index"] + int(data.get("delta", 0))
            ) % len(chans)

    elif action == "channel_set":
        num = data.get("num")
        if chans and isinstance(num, int) and 0 <= num < len(chans):
            state["mode"] = "tv"
            state["channel_index"] = num

    elif action == "key":
        actions.send_key(data.get("key"))

    elif action == "nav":
        # Navigation dans le menu à l'écran (flèches/entrée/retour) : un
        # simple événement diffusé à l'écran TV, qui gère lui-même la
        # surbrillance/sélection. Volontairement PAS une vraie touche
        # clavier simulée (contrairement à "key" ci-dessus) : ça marche
        # même si la fenêtre Chrome de l'écran TV n'a pas le focus Windows.
        socketio.emit("nav", {"direction": data.get("direction")})

    elif action == "mouse":
        actions.handle_mouse(data)

    elif action == "text":
        actions.type_text(data.get("text", ""))

    elif action == "volume":
        actions.change_volume(float(data.get("delta", 0)))

    elif action == "game_launch":
        actions.launch_game(data.get("name"))

    elif action == "stream_open":
        actions.open_stream(data.get("name"))

    elif action == "file_play":
        state["mode"] = "files"
        socketio.emit("play_file", {"filename": data.get("name")})

    broadcast_state()


@socketio.on("connect")
def handle_connect(auth=None):
    # Signature avec "auth=None" : les versions récentes de python-socketio
    # passent toujours un argument (les données d'auth, ou None) au handler
    # "connect". Un handler sans paramètre plante à chaque connexion.
    print(f"[server] Client connecté (sid={request.sid})")
    broadcast_state()


@socketio.on("disconnect")
def handle_disconnect():
    print(f"[server] Client déconnecté (sid={request.sid})")


if __name__ == "__main__":
    socketio.run(
        app,
        host="0.0.0.0",
        port=config.SERVER_PORT,
        debug=False,
        allow_unsafe_werkzeug=True,
    )
