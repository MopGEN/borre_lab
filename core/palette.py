"""Design tokens for color themes, typography, spacing, and states.

Objetivo UX: brindar un lenguaje visual accesible (AA) con un tono cyberpunk amable
para niñas y niños de 8 a 12 años.
"""

# Core color tokens (friendly cyberpunk palette)
BG_BASE = "#F4F7FB"
PANEL = "#E9EEF7"
BORDER = "#B8C3E0"
TEXT = "#1A2340"
TEXT_MUTE = "#526197"
ACCENT = "#6EE7F2"  # cyan highlight
ACCENT_ALT = "#A78BFA"  # lavender secondary accent
STATE_OK = "#34D399"
STATE_ERR = "#FB7185"

# Selected state tokens (normal contrast)
SELECT_BG = "#FFFFFF"
SELECT_FG = TEXT
SELECT_BORDER = ACCENT

# Selected state tokens (high contrast)
HC_SELECT_BG = "#0B1220"
HC_SELECT_FG = "#FFFFFF"
HC_SELECT_BORDER = ACCENT

# Borre panel card tokens
BORRE_CARD_BG = "#0E1525"
HC_BORRE_CARD_BG = "#0B1220"
BORRE_CARD_BORDER = ACCENT

# Corner radii tuned for tactile, rounded components
RADIUS_SM = 8
RADIUS_MD = 12
RADIUS_LG = 16

# Soft shadow tuples (x, y, blur, alpha)
SHADOW_SM = (0, 1, 2, 0.06)
SHADOW_MD = (0, 2, 8, 0.08)

# Spacing scale for layout rhythm
SPACE = {"xs": 6, "sm": 12, "md": 16, "lg": 24, "xl": 32}

# Typography base sizes (pixel values)
TYPE = {"label": 11, "body": 13, "h3": 16, "h2": 20, "h1": 28}


# Theme dictionaries consumed by UI components
NORMAL_CONTRAST_THEME = {
    "background": BG_BASE,
    "surface": PANEL,
    "text_primary": TEXT,
    "text_secondary": TEXT_MUTE,
    "accent": ACCENT,
    "accent_alt": ACCENT_ALT,
    "accent_on": TEXT,
    "border": BORDER,
    "status_ok": STATE_OK,
    "status_err": STATE_ERR,
    "shadow_sm": SHADOW_SM,
    "shadow_md": SHADOW_MD,
    "select_bg": SELECT_BG,
    "select_fg": SELECT_FG,
    "select_border": SELECT_BORDER,
    "borre_card_bg": BORRE_CARD_BG,
    "borre_card_border": BORRE_CARD_BORDER,
}

# High-contrast variant geared for dark-mode accessibility
HC_THEME = {
    "background": "#111827",
    "surface": "#1F2937",
    "text_primary": "#F9FAFB",
    "text_secondary": "#E5E7EB",
    "accent": "#67E8F9",
    "accent_alt": "#C4B5FD",
    "accent_on": "#0B1120",
    "border": "#374151",
    "status_ok": STATE_OK,
    "status_err": STATE_ERR,
    "shadow_sm": SHADOW_SM,
    "shadow_md": SHADOW_MD,
    "select_bg": HC_SELECT_BG,
    "select_fg": HC_SELECT_FG,
    "select_border": HC_SELECT_BORDER,
    "borre_card_bg": HC_BORRE_CARD_BG,
    "borre_card_border": BORRE_CARD_BORDER,
}

HIGH_CONTRAST_THEME = HC_THEME.copy()

THEMES = {
    "normal": NORMAL_CONTRAST_THEME,
    "high_contrast": HC_THEME,
}

# Typography scaling helpers
TYPE_SCALE = {"S": 0.95, "M": 1.0, "L": 1.15}


def scale_type(base_type: dict, size_key: str) -> dict:
    """Return a scaled copy of the typography map without mutating the input."""
    if not isinstance(base_type, dict):
        raise TypeError("base_type must be a dict of typography sizes")

    key = (size_key or "M").upper()
    factor = TYPE_SCALE.get(key, TYPE_SCALE["M"])

    scaled = {}
    for name, value in base_type.items():
        if isinstance(value, (int, float)):
            scaled[name] = max(1, int(round(value * factor)))
        else:
            scaled[name] = value
    return scaled

# Accessibility font scale (S/M/L) mapped to body-headline progression
def _make_typography_scale() -> dict:
    scale = {}
    offsets = {"S": 6, "M": 8, "L": 10}
    base_keys = {"S": "body", "M": "h3", "L": "h2"}
    for key in ("S", "M", "L"):
        scaled_type = scale_type(TYPE, key)
        base_key = base_keys[key]
        base_size = scaled_type.get(base_key, TYPE["body"])
        scale[key] = {
            "font_size": base_size,
            "line_height": base_size + offsets[key],
        }
    return scale


TYPOGRAPHY_SCALE = _make_typography_scale()

# Legacy aliases kept for compatibility with existing imports
PADDING_XS = SPACE["xs"]
PADDING_SM = SPACE["sm"]
PADDING_MD = SPACE["md"]
PADDING_LG = SPACE["lg"]

BORDER_RADIUS_SM = RADIUS_SM
BORDER_RADIUS_MD = RADIUS_MD
BORDER_RADIUS_LG = RADIUS_LG

__all__ = [
    "BG_BASE",
    "PANEL",
    "BORDER",
    "TEXT",
    "TEXT_MUTE",
    "ACCENT",
    "ACCENT_ALT",
    "STATE_OK",
    "STATE_ERR",
    "SELECT_BG",
    "SELECT_FG",
    "SELECT_BORDER",
    "HC_SELECT_BG",
    "HC_SELECT_FG",
    "HC_SELECT_BORDER",
    "BORRE_CARD_BG",
    "HC_BORRE_CARD_BG",
    "BORRE_CARD_BORDER",
    "RADIUS_SM",
    "RADIUS_MD",
    "RADIUS_LG",
    "SHADOW_SM",
    "SHADOW_MD",
    "SPACE",
    "TYPE",
    "NORMAL_CONTRAST_THEME",
    "HIGH_CONTRAST_THEME",
    "THEMES",
    "HC_THEME",
    "TYPE_SCALE",
    "scale_type",
    "TYPOGRAPHY_SCALE",
    "PADDING_XS",
    "PADDING_SM",
    "PADDING_MD",
    "PADDING_LG",
    "BORDER_RADIUS_SM",
    "BORDER_RADIUS_MD",
    "BORDER_RADIUS_LG",
]
