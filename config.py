import os

# ---------------------------------------------------------------------------
# CONFIGURATION — modifie ces valeurs selon ton installation
# ---------------------------------------------------------------------------

# Fichier M3U local des chaînes TV (format standard #EXTINF + URL)
M3U_FILE = os.environ.get("TV_M3U_FILE", r"C:\Users\NIX3S\Documents\TVTest\french.m3u")

# Dossier contenant tes vidéos / photos personnelles
VIDEO_FOLDER = os.environ.get("TV_VIDEO_FOLDER", r"D:\Videos")
VIDEO_EXTENSIONS = (".mp4", ".mkv", ".avi", ".mov")
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif")

# Jeux disponibles : nom affiché -> chemin de l'exécutable
GAMES = {
    "GTA V": r"D:\Jeux\GTA5.exe",
    "Minecraft": r"D:\Jeux\Minecraft.exe",
    "CS:GO": r"D:\Jeux\CSGO.exe",
}

# Apps de streaming : nom affiché -> URL ouverte dans un nouvel onglet Chrome
# (l'extension chrome fournie améliore la navigation clavier sur ces sites)
STREAMING_APPS = {
    "Netflix": "https://www.netflix.com",
    "YouTube": "https://www.youtube.com",
    "Disney +": "https://www.disneyplus.com",
    "Amazon Prime Video": "https://www.primevideo.com",
}

# Port du serveur (PC et téléphone doivent être sur le même wifi)
SERVER_PORT = 8080
