from __future__ import annotations

import textwrap
import tkinter as tk
from pathlib import Path
from typing import Dict, Optional, Tuple

from PIL import Image, ImageTk

from core.palette import (
    SPACE,
    THEMES,
    TYPE,
    scale_type,
    TYPE_SCALE,
    PANEL,
    ACCENT,
    BORDER,
    RADIUS_MD,
)


class BorrePanel(tk.Frame):
    """Side panel that displays Borre's sprite and a two-line dialog bubble."""

    _SPRITE_KEYS = [
        "idle",
        "think",
        "speak",
        "happy",
        "celebrate",
        "hint",
        "oops",
    ]

    _MOOD_TO_STATE = {
        "neutral": "idle",
        "good": "happy",
        "warn": "hint",
        "bad": "oops",
        "idle": "idle",
        "think": "think",
        "speak": "speak",
        "happy": "happy",
        "celebrate": "celebrate",
        "hint": "hint",
        "oops": "oops",
    }

    def __init__(
        self,
        parent,
        *,
        width: int = 240,
        assets_dir: str | Path = "assets/borre",
    ) -> None:
        super().__init__(parent, width=width)
        self._assets_dir = Path(assets_dir)
        self._current_state = "idle"
        self._current_text = ""
        self._current_theme: Dict[str, str] = THEMES["normal"]
        self._current_type_tokens: Dict[str, int] = scale_type(TYPE, "M")
        self._wrapper = textwrap.TextWrapper(width=32, break_long_words=False, break_on_hyphens=False)

        self._sprites_raw: Dict[str, Image.Image] = {}
        self._sprite_cache: Dict[Tuple[str, int], ImageTk.PhotoImage] = {}
        self._current_sprite_image: Optional[ImageTk.PhotoImage] = None

        self.configure(padx=SPACE["lg"], pady=SPACE["lg"])

        self.columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0, relief="flat", height=180)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        self.dialog_frame = tk.Frame(self, bd=0, highlightthickness=0)
        self.dialog_frame.grid(row=1, column=0, sticky="ew", pady=(SPACE["md"], 0))
        self.dialog_frame.columnconfigure(0, weight=1)

        self.title_label = tk.Label(self.dialog_frame, text="Borre", anchor="w")
        self.title_label.grid(row=0, column=0, sticky="w")

        self.bubble = tk.Label(
            self.dialog_frame,
            text="",
            justify="left",
            anchor="w",
            wraplength=width - SPACE["lg"] * 2,
            bd=0,
            highlightthickness=2,
            padx=SPACE["md"],
            pady=SPACE["sm"],
        )
        self.bubble.grid(row=1, column=0, sticky="ew", pady=(SPACE["sm"], 0))

        self._load_sprites()
        self.restyle(THEMES["normal"], scale_type(TYPE, "M"))
        self.set_state("idle")
        self.set_dialog("Hola, ¿en qué te ayudo?", mood="neutral")

    # ------------------------------------------------------------------
    # Public API
    def set_state(self, name: str) -> None:
        """Change the currently displayed sprite without reloading from disk."""
        state = self._MOOD_TO_STATE.get(name, name)
        if state not in self._sprites_raw:
            print("[BorrePanel] missing:", state)
            state = "idle"
        if state not in self._sprites_raw and self._sprites_raw:
            # fallback to any available sprite
            state = next(iter(self._sprites_raw.keys()))
        if not self._sprites_raw:
            return
        if state != self._current_state:
            self._current_state = state
        self._render_current_sprite()

    def set_dialog(self, text: str, mood: Optional[str] = None) -> None:
        """Display a dialog message, optionally updating the sprite mood."""
        if mood is not None:
            self.set_state(mood)
        self._current_text = text or ""
        prepared = self._prepare_text(self._current_text)
        self.bubble.configure(text=prepared)

    def restyle(self, theme: Dict[str, str], type_tokens: Dict[str, int]) -> None:
        """Update colors and typography using the provided design tokens."""
        self._current_theme = theme
        self._current_type_tokens = type_tokens

        panel_bg = theme.get("surface", theme.get("background", PANEL))
        bubble_bg = theme.get("surface", PANEL)
        border_color = theme.get("border", BORDER)
        accent = theme.get("accent", ACCENT)
        text_primary = theme.get("text_primary", "#1A2340")
        text_secondary = theme.get("text_secondary", text_primary)

        heading_size = type_tokens.get("h3", TYPE["h3"])
        body_size = type_tokens.get("body", TYPE["body"])

        self.configure(bg=panel_bg)
        self.canvas.configure(bg=panel_bg)
        self.dialog_frame.configure(bg=panel_bg)
        self.title_label.configure(
            bg=panel_bg,
            fg=text_secondary,
            font=("Arial", max(heading_size, 12), "bold"),
        )

        wraplength = max(120, self.winfo_width() - SPACE["lg"] * 2)
        self.bubble.configure(
            bg=bubble_bg,
            fg=text_primary,
            font=("Arial", max(body_size, 10)),
            wraplength=wraplength,
            highlightbackground=accent,
            highlightcolor=accent,
        )

        self._wrapper.width = max(16, int(wraplength / 7))

        if self._current_text:
            self.set_dialog(self._current_text)
        self._render_current_sprite()

    # ------------------------------------------------------------------
    # Backwards compatibility helpers
    def apply_preferences(self, *, high_contrast: bool, font_variant: str) -> None:
        """Legacy hook used by existing frames to restyle the panel."""
        mode = "high_contrast" if high_contrast else "normal"
        theme = THEMES.get(mode, THEMES["normal"])
        key = (font_variant or "m").upper()
        if key not in TYPE_SCALE:
            key = "M"
        type_tokens = scale_type(TYPE, key)
        self.restyle(theme, type_tokens)

    # ------------------------------------------------------------------
    # Internal helpers
    def _load_sprites(self) -> None:
        if self._sprites_raw:
            return
        for key in self._SPRITE_KEYS:
            sprite_path = self._assets_dir / f"borre_{key}.png"
            if not sprite_path.exists():
                print("[BorrePanel] missing:", key)
                continue
            try:
                image = Image.open(sprite_path).convert("RGBA")
            except OSError:
                print("[BorrePanel] failed to open:", sprite_path)
                continue
            self._sprites_raw[key] = image
        if "idle" not in self._sprites_raw and self._sprites_raw:
            # Ensure we always have a fallback labelled idle
            first_key, first_image = next(iter(self._sprites_raw.items()))
            self._sprites_raw["idle"] = first_image
        elif not self._sprites_raw:
            # Create a 1x1 transparent pixel to avoid crashes
            self._sprites_raw["idle"] = Image.new("RGBA", (1, 1), (0, 0, 0, 0))

    def _prepare_text(self, text: str) -> str:
        sanitized = " ".join(text.split())
        if not sanitized:
            return ""
        wrapped = self._wrapper.wrap(sanitized)
        if len(wrapped) <= 2:
            return "\n".join(wrapped)
        first = wrapped[0]
        remainder = " ".join(wrapped[1:])
        second = textwrap.shorten(remainder, width=self._wrapper.width, placeholder="…")
        return f"{first}\n{second}"

    def _on_canvas_configure(self, event: tk.Event) -> None:
        if event.width <= 0:
            return
        self._render_current_sprite()

    def _get_photo(self, state: str, width: int) -> Optional[ImageTk.PhotoImage]:
        image = self._sprites_raw.get(state) or self._sprites_raw.get("idle")
        if image is None:
            return None
        target_width = max(1, width)
        base_width = image.width
        if target_width >= base_width:
            cache_key = (state, base_width)
            if cache_key not in self._sprite_cache:
                self._sprite_cache[cache_key] = ImageTk.PhotoImage(image)
            return self._sprite_cache[cache_key]
        cache_key = (state, target_width)
        if cache_key not in self._sprite_cache:
            ratio = target_width / base_width
            new_height = max(1, int(image.height * ratio))
            resized = image.resize((target_width, new_height), Image.LANCZOS)
            self._sprite_cache[cache_key] = ImageTk.PhotoImage(resized)
        return self._sprite_cache[cache_key]

    def _render_current_sprite(self) -> None:
        if not self._sprites_raw:
            return
        canvas_width = max(1, self.canvas.winfo_width() or self.canvas.winfo_reqwidth())
        canvas_height = self.canvas.winfo_height() or self.canvas.winfo_reqheight()
        padding = SPACE["sm"]
        available_width = max(1, canvas_width - padding * 2)
        photo = self._get_photo(self._current_state, available_width)
        if photo is None:
            return

        self.canvas.delete("sprite")
        x = canvas_width // 2
        y = max(photo.height() // 2 + padding, canvas_height // 2)
        self.canvas.configure(height=max(photo.height() + padding * 2, canvas_height))
        self.canvas.create_image(x, y, image=photo, anchor="center", tags="sprite")
        self._current_sprite_image = photo

