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
}

HIGH_CONTRAST_THEME = {
    "background": "#0A1025",
    "surface": "#121C38",
    "text_primary": "#F8FAFF",
    "text_secondary": "#C5D1FF",
    "accent": ACCENT_ALT,
    "accent_alt": ACCENT,
    "accent_on": "#0C162C",
    "border": "#6EE7F2",
    "status_ok": STATE_OK,
    "status_err": STATE_ERR,
    "shadow_sm": SHADOW_SM,
    "shadow_md": SHADOW_MD,
}

# Accessibility font scale (S/M/L) mapped to body-headline progression
TYPOGRAPHY_SCALE = {
    "S": {"font_size": TYPE["body"], "line_height": TYPE["body"] + 6},
    "M": {"font_size": TYPE["h3"], "line_height": TYPE["h3"] + 8},
    "L": {"font_size": TYPE["h2"], "line_height": TYPE["h2"] + 10},
}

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
    "RADIUS_SM",
    "RADIUS_MD",
    "RADIUS_LG",
    "SHADOW_SM",
    "SHADOW_MD",
    "SPACE",
    "TYPE",
    "NORMAL_CONTRAST_THEME",
    "HIGH_CONTRAST_THEME",
    "TYPOGRAPHY_SCALE",
    "PADDING_XS",
    "PADDING_SM",
    "PADDING_MD",
    "PADDING_LG",
    "BORDER_RADIUS_SM",
    "BORDER_RADIUS_MD",
    "BORDER_RADIUS_LG",
]
