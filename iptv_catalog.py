"""
Intégration du catalogue public iptv-org (https://github.com/iptv-org/iptv).

Deux appels distants seulement :
  - la liste des pays (une fois, mise en cache en mémoire pour toute la
    durée de vie du serveur — elle ne change pour ainsi dire jamais)
  - la playlist M3U d'un pays donné, récupérée à la demande la première
    fois qu'il est sélectionné, puis mise en cache (un pays comme la
    France peut avoir des dizaines de chaînes : pas question de re-
    télécharger le fichier à chaque zap).

Attention : ce sont des flux publics communautaires, pas un service
officiel. La disponibilité et la légalité d'un flux donné dans ton pays
ne sont pas garanties par iptv-org — voir leur README.
"""

import requests

import channels as channels_mod

COUNTRIES_URL = "https://iptv-org.github.io/api/countries.json"
COUNTRY_PLAYLIST_URL = "https://iptv-org.github.io/iptv/countries/{code}.m3u"

REQUEST_TIMEOUT = 12  # secondes

_countries_cache = None       # liste [{"code","name","flag"}], triée par nom
_channels_cache = {}          # code pays -> liste [(nom, url)]


def get_countries():
    """Retourne la liste des pays disponibles (triée par nom), depuis le cache si possible."""
    global _countries_cache
    if _countries_cache is not None:
        return _countries_cache

    try:
        resp = requests.get(COUNTRIES_URL, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        _countries_cache = sorted(
            (
                {
                    "code": c["code"].lower(),
                    "name": c["name"],
                    "flag": c.get("flag", ""),
                }
                for c in data
            ),
            key=lambda c: c["name"],
        )
    except (requests.RequestException, ValueError, KeyError) as e:
        print(f"[iptv_catalog] Impossible de récupérer la liste des pays : {e}")
        _countries_cache = []

    return _countries_cache


def get_channels_for_country(code):
    """Retourne la liste [(nom, url)] des chaînes d'un pays (cache après le premier appel)."""
    code = (code or "").lower().strip()
    if not code:
        return []

    if code in _channels_cache:
        return _channels_cache[code]

    url = COUNTRY_PLAYLIST_URL.format(code=code)
    try:
        resp = requests.get(url, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        result = channels_mod.parse_m3u_text(resp.text)
        print(f"[iptv_catalog] {len(result)} chaîne(s) récupérée(s) pour '{code}'")
    except requests.RequestException as e:
        print(f"[iptv_catalog] Impossible de récupérer les chaînes pour '{code}' : {e}")
        result = []

    _channels_cache[code] = result
    return result
