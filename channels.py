"""
Chargement et parsing des chaînes au format M3U.

Une seule fonction de parsing (`parse_m3u_text`) est réutilisée pour :
  - le fichier M3U local (`load_channels`)
  - les playlists distantes iptv-org récupérées par pays (`iptv_catalog.py`)

Format attendu (standard M3U) :
    #EXTINF:-1 tvg-id="..." tvg-logo="...",Nom de la chaîne
    https://.../flux.m3u8
"""


def parse_m3u_text(text):
    """Parse le contenu texte d'un M3U et retourne une liste de tuples (nom, url)."""
    channels = []
    pending_name = None
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF"):
            pending_name = line.split(",", 1)[-1].strip()
        elif line.startswith("http") and pending_name:
            channels.append((pending_name, line))
            pending_name = None
    return channels


def load_channels(m3u_file):
    """Charge et parse un fichier M3U local. Retourne [] si le fichier est introuvable."""
    try:
        with open(m3u_file, "r", encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        print(f"[channels] Fichier M3U introuvable : {m3u_file}")
        return []

    channels = parse_m3u_text(text)
    print(f"[channels] {len(channels)} chaîne(s) chargée(s) depuis {m3u_file}")
    return channels
