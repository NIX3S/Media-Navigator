"""
Actions exécutées sur le PC en réponse aux commandes de la télécommande.
Remplace telecommande.py (parties clavier/souris/volume) + les lancements
de jeux et d'apps de streaming dispersés dans TVTEST.py / en_cours3.py / etc.
"""

import os
import time
import webbrowser

import config

# pynput/pyautogui pilotent le clavier/la souris RÉELS du système sur lequel
# le script tourne. Sous WSL, ce système est une VM Linux séparée qui n'a
# pas accès au clavier/écran/souris de Windows : ces imports plantent (pas
# de serveur X) ou, s'ils réussissent, agiraient sur un faux écran WSL, pas
# sur ta télé. On protège donc ces imports pour que le reste du serveur
# (chaînes, jeux, streaming, pages web) continue de fonctionner même sans
# eux, avec juste un avertissement au démarrage.
try:
    import pyautogui
    from pynput.keyboard import Controller as KeyboardController, Key
    from pynput.mouse import Button, Controller as MouseController

    keyboard = KeyboardController()
    mouse = MouseController()
    DESKTOP_CONTROL_AVAILABLE = True
except Exception as e:  # noqa: BLE001 - on veut vraiment tout attraper ici
    print(
        "[actions] Contrôle clavier/souris indisponible sur ce système "
        f"({e}). Les commandes clavier/souris/volume seront ignorées. "
        "Pour un contrôle réel du PC, lance server.py directement sous "
        "Windows (pas sous WSL)."
    )
    DESKTOP_CONTROL_AVAILABLE = False
    keyboard = None
    mouse = None
    Key = None
    Button = None
    pyautogui = None

# pygetwindow permet de retrouver et ramener au premier plan une fenêtre
# précise (ex: Chrome) par son titre — nécessaire quand un jeu ou une autre
# appli a pris le focus, car Ctrl+1 tout seul ne suffit pas dans ce cas
# (voir focus_main_tab ci-dessous).
try:
    import pygetwindow as gw

    WINDOW_CONTROL_AVAILABLE = True
except Exception as e:  # noqa: BLE001
    print(f"[actions] pygetwindow indisponible ({e}), impossible de retrouver la fenêtre Chrome par titre.")
    gw = None
    WINDOW_CONTROL_AVAILABLE = False

KEY_MAP = (
    {
        "up": Key.up,
        "down": Key.down,
        "left": Key.left,
        "right": Key.right,
        "enter": Key.enter,
        "esc": Key.esc,
        "space": Key.space,
        "backspace": Key.backspace,
        "tab": Key.tab,
        "f11": Key.f11,
    }
    if DESKTOP_CONTROL_AVAILABLE
    else {}
)


def send_key(key_name):
    """Simule l'appui d'une touche (flèches, entrée, echap, ou un caractère brut)."""
    if not DESKTOP_CONTROL_AVAILABLE:
        return
    mapped = KEY_MAP.get(key_name)
    try:
        if mapped is not None:
            keyboard.press(mapped)
            keyboard.release(mapped)
        elif key_name:
            keyboard.press(key_name)
            keyboard.release(key_name)
    except Exception as e:
        print(f"[actions] Erreur send_key({key_name}): {e}")


def handle_mouse(data):
    """Déplace la souris (pavé tactile du téléphone) ou simule un clic."""
    if not DESKTOP_CONTROL_AVAILABLE:
        return
    mouse_action = data.get("mouse_action")
    try:
        if mouse_action == "move":
            sensitivity = float(data.get("sensitivity", 0.5))
            dx = float(data.get("x", 0)) * sensitivity
            dy = float(data.get("y", 0)) * sensitivity
            x, y = mouse.position
            mouse.position = (x + dx, y + dy)
        elif mouse_action == "left_click":
            mouse.click(Button.left)
        elif mouse_action == "right_click":
            mouse.click(Button.right)
    except Exception as e:
        print(f"[actions] Erreur handle_mouse: {e}")


def type_text(text):
    """Tape du texte au clavier (ex: recherche sur Netflix/YouTube)."""
    if not DESKTOP_CONTROL_AVAILABLE or not text:
        return
    keyboard.type(text)


def change_volume(delta):
    """delta > 0 -> volume +, delta < 0 -> volume -."""
    if not DESKTOP_CONTROL_AVAILABLE:
        return
    key = "volumeup" if delta >= 0 else "volumedown"
    pyautogui.press(key)


def launch_game(name):
    """Lance un exécutable configuré dans config.GAMES."""
    path = config.GAMES.get(name)
    if not path:
        print(f"[actions] Jeu inconnu : {name}")
        return
    if not os.path.exists(path):
        print(f"[actions] Chemin introuvable pour {name} : {path}")
        return
    if hasattr(os, "startfile"):
        os.startfile(path)  # Windows uniquement
    else:
        print(
            f"[actions] os.startfile indisponible sur ce système, "
            f"impossible de lancer {name}. Nécessite Windows natif."
        )


def open_stream(name):
    """Ouvre une app de streaming (URL web) dans un nouvel onglet Chrome."""
    url = config.STREAMING_APPS.get(name)
    if url:
        webbrowser.open_new_tab(url)
    else:
        print(f"[actions] App de streaming inconnue : {name}")


def focus_main_tab():
    """
    Ramène l'écran TV au premier plan : d'abord la fenêtre Chrome elle-même
    (utile si un jeu ou une autre appli avait pris le focus), puis Ctrl+1
    pour revenir au premier onglet (utile si un nouvel onglet de streaming
    avait pris le focus À L'INTÉRIEUR de Chrome).

    Limites connues, à garder en tête si ça ne marche pas à tous les coups :
      - suppose que l'onglet TV (http://localhost:8080/) est le tout premier
        onglet ouvert dans Chrome (voir README) ;
      - si plusieurs fenêtres Chrome sont ouvertes, on prend la première
        trouvée, ce qui peut être la mauvaise ;
      - un jeu lancé en plein écran EXCLUSIF (pas juste "sans bordure") peut
        empêcher Windows de rendre focus à une autre fenêtre par la méthode
        normale (win.activate()) — certains jeux n'y répondent qu'avec un
        vrai Alt+Tab. Si tu constates ce cas précis, dis-le-moi, on ajoutera
        un Alt+Tab simulé en secours.
    """
    if not DESKTOP_CONTROL_AVAILABLE:
        return

    if WINDOW_CONTROL_AVAILABLE:
        try:
            chrome_windows = [w for w in gw.getAllWindows() if "Chrome" in w.title]
            if chrome_windows:
                win = chrome_windows[0]
                if win.isMinimized:
                    win.restore()
                win.activate()
                time.sleep(0.3)  # laisser Windows finir de changer le focus
        except Exception as e:
            print(f"[actions] Impossible de ramener la fenêtre Chrome au premier plan : {e}")

    try:
        keyboard.press(Key.ctrl)
        keyboard.press("1")
        keyboard.release("1")
        keyboard.release(Key.ctrl)
    except Exception as e:
        print(f"[actions] Erreur focus_main_tab: {e}")
