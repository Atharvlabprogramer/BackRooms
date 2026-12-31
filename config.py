"""Central configuration: paths, design tokens, world constants, settings persistence.

Settings are stored in saves/settings.json. Only settings that change a real
engine/renderer value are exposed (see graphics/presets.py).
"""
import json
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
ASSETS = PROJECT_ROOT / "assets"
SAVES = PROJECT_ROOT / "saves"
SAVES.mkdir(exist_ok=True)
SETTINGS_FILE = SAVES / "settings.json"
PROGRESS_FILE = SAVES / "progress.json"

GAME_TITLE = "THE EXIT DOESN'T EXIST"

# ---- Design tokens (from the specification) -------------------------------
def hex_rgb(h, alpha=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (alpha,)

PALETTE = {
    "wallpaper": "#C4B66A", "yellow": "#A99A52", "yellow_dark": "#625C38",
    "carpet": "#665B45", "shadow": "#11120F", "fluor_white": "#E8E1C9",
    "concrete": "#77756B", "rust": "#79523C", "emergency": "#9D2929",
    "portal_cyan": "#42D9F0", "portal_violet": "#8654C7",
    "ui_bg": "#11110F", "ui_bg2": "#1B1B18", "ui_panel": "#20201C",
    "text": "#E7E3D5", "text2": "#A8A496", "text_muted": "#6F6D63",
    "warning": "#C99B43", "danger": "#A84040", "success": "#729477",
    "highlight": "#D3C58B",
}

# ---- World constants -------------------------------------------------------
CELL = 3.0           # metres per grid cell
WALL_H = 3.0         # ceiling height in metres
PLAYER_RADIUS = 0.28

# ---- Default settings ------------------------------------------------------
DEFAULT_SETTINGS = {
    "preset": "liminal",          # nightmare | liminal | custom
    "resolution": [1280, 720],
    "fullscreen": False,
    "vsync": True,
    "fps_limit": 0,               # 0 = unlimited
    "msaa": 0,                    # 0, 2, 4, 8 (applied at startup)
    "anisotropy": 1,
    "show_fps": True,
    "fov": 75,
    "mouse_sensitivity": 1.0,
    "invert_y": False,
    "head_bob": 1.0,
    "camera_sway": 1.0,
    "subtitles": True,
    "fog_density": 0.035,
    "render_distance": 90,        # camera far plane in metres
    "dust_count": 120,
    "fixture_limit": 4,           # simultaneous real point lights
    "flicker": True,
    "volume_master": 0.9,
    "volume_music": 0.6,
    "volume_ambience": 0.7,
    "volume_monster": 0.9,
    "volume_footsteps": 0.8,
    "volume_effects": 0.9,
}


def load_settings():
    s = dict(DEFAULT_SETTINGS)
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            s.update({k: v for k, v in json.load(f).items() if k in DEFAULT_SETTINGS})
    except (OSError, ValueError):
        pass
    return s


def save_settings(s):
    tmp = SETTINGS_FILE.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(s, f, indent=2)
    os.replace(tmp, SETTINGS_FILE)


def load_progress():
    try:
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def save_progress(data):
    tmp = PROGRESS_FILE.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, PROGRESS_FILE)


def delete_progress():
    try:
        PROGRESS_FILE.unlink()
    except OSError:
        pass
