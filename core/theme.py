"""
ShadowOps Console - Themes
"""

THEMES = {
    "cyber_green": {
        "name": "Cyber Green",
        "BG_DARK": "#0A0A0F",
        "BG_SECONDARY": "#12121A",
        "BG_CARD": "#16161F",
        "BG_HOVER": "#1E1E2A",
        "NEON_PRIMARY": "#00FF9F",
        "NEON_SECONDARY": "#00D4FF",
        "NEON_ACCENT": "#A855F7",
        "NEON_RED": "#FF2E63",
        "NEON_YELLOW": "#F0E130",
        "TEXT_PRIMARY": "#E8E8F0",
        "TEXT_SECONDARY": "#8B8BA0",
        "TEXT_MUTED": "#5A5A70",
        "BORDER_COLOR": "#2A2A3A",
    },
    "blood_red": {
        "name": "Blood Red",
        "BG_DARK": "#0D0A0A",
        "BG_SECONDARY": "#1A1212",
        "BG_CARD": "#1F1616",
        "BG_HOVER": "#2A1E1E",
        "NEON_PRIMARY": "#FF2E63",
        "NEON_SECONDARY": "#FF6B6B",
        "NEON_ACCENT": "#FF9F43",
        "NEON_RED": "#FF2E63",
        "NEON_YELLOW": "#F0E130",
        "TEXT_PRIMARY": "#F0E8E8",
        "TEXT_SECONDARY": "#A08B8B",
        "TEXT_MUTED": "#705A5A",
        "BORDER_COLOR": "#3A2A2A",
    },
    "matrix": {
        "name": "Matrix",
        "BG_DARK": "#000000",
        "BG_SECONDARY": "#0A0F0A",
        "BG_CARD": "#0F1A0F",
        "BG_HOVER": "#1A2A1A",
        "NEON_PRIMARY": "#00FF41",
        "NEON_SECONDARY": "#00CC33",
        "NEON_ACCENT": "#39FF14",
        "NEON_RED": "#FF003C",
        "NEON_YELLOW": "#C6FF00",
        "TEXT_PRIMARY": "#00FF41",
        "TEXT_SECONDARY": "#00AA2A",
        "TEXT_MUTED": "#00661A",
        "BORDER_COLOR": "#1A3A1A",
    },
    "cyber_blue": {
        "name": "Cyber Blue",
        "BG_DARK": "#0A0A12",
        "BG_SECONDARY": "#10101C",
        "BG_CARD": "#141428",
        "BG_HOVER": "#1C1C36",
        "NEON_PRIMARY": "#00D4FF",
        "NEON_SECONDARY": "#7B61FF",
        "NEON_ACCENT": "#00FFD1",
        "NEON_RED": "#FF2E63",
        "NEON_YELLOW": "#F0E130",
        "TEXT_PRIMARY": "#E0E8FF",
        "TEXT_SECONDARY": "#8B8BB0",
        "TEXT_MUTED": "#5A5A80",
        "BORDER_COLOR": "#2A2A4A",
    },
}

_current = "cyber_green"


def set_theme(theme_key: str):
    global _current
    if theme_key in THEMES:
        _current = theme_key
        _apply_current_theme()


def get_theme() -> dict:
    return THEMES[_current]


def get_current_theme_key() -> str:
    return _current


def _apply_current_theme():
    """Push current theme colors into module-level names so 'from theme import *' works."""
    global BG_DARK, BG_SECONDARY, BG_CARD, BG_HOVER
    global NEON_GREEN, NEON_CYAN, NEON_PURPLE, NEON_RED, NEON_YELLOW
    global TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED, BORDER_COLOR, BORDER_ACTIVE
    global SUCCESS, WARNING, ERROR, INFO

    t = THEMES[_current]
    BG_DARK = t["BG_DARK"]
    BG_SECONDARY = t["BG_SECONDARY"]
    BG_CARD = t["BG_CARD"]
    BG_HOVER = t["BG_HOVER"]
    NEON_GREEN = t["NEON_PRIMARY"]
    NEON_CYAN = t["NEON_SECONDARY"]
    NEON_PURPLE = t["NEON_ACCENT"]
    NEON_RED = t["NEON_RED"]
    NEON_YELLOW = t["NEON_YELLOW"]
    TEXT_PRIMARY = t["TEXT_PRIMARY"]
    TEXT_SECONDARY = t["TEXT_SECONDARY"]
    TEXT_MUTED = t["TEXT_MUTED"]
    BORDER_COLOR = t["BORDER_COLOR"]
    BORDER_ACTIVE = t["NEON_PRIMARY"]
    SUCCESS = t["NEON_PRIMARY"]
    WARNING = t["NEON_YELLOW"]
    ERROR = t["NEON_RED"]
    INFO = t["NEON_SECONDARY"]


# Apply default theme at import time
_apply_current_theme()

FONT_FAMILY = "Consolas"
FONT_FAMILY_UI = "Segoe UI"


def get_font(size=13, weight="normal", family=None):
    return (family or FONT_FAMILY_UI, size, weight)


def get_mono_font(size=13, weight="normal"):
    return (FONT_FAMILY, size, weight)
