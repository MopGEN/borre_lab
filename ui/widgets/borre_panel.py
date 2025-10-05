import textwrap
import tkinter as tk
from typing import Dict


class BorrePanel(tk.Frame):
    """Side panel with a two-line speech bubble for Borre's guidance."""

    _MOOD_STYLES: Dict[str, Dict[str, str]] = {
        "neutral": {"emoji": "🙂", "border": "#9fa4af", "border_high": "#cbd5f5"},
        "good": {"emoji": "😄", "border": "#2e8b57", "border_high": "#34d399"},
        "warn": {"emoji": "⚠️", "border": "#cc8b00", "border_high": "#facc15"},
        "bad": {"emoji": "😟", "border": "#c23b22", "border_high": "#f87171"},
    }

    _PALETTES = {
        "normal": {
            "panel_bg": "#ffffff",
            "bubble_bg": "#f5f6fa",
            "text": "#101828",
        },
        "high": {
            "panel_bg": "#101828",
            "bubble_bg": "#0f172a",
            "text": "#f8fafc",
        },
    }

    _FONTS = {
        "s": {"title": ("Arial", 14, "bold"), "dialog": ("Arial", 11), "wrapper": 34},
        "m": {"title": ("Arial", 16, "bold"), "dialog": ("Arial", 12), "wrapper": 32},
        "l": {"title": ("Arial", 18, "bold"), "dialog": ("Arial", 14), "wrapper": 30},
    }

    def __init__(self, parent, *, width: int = 240):
        super().__init__(parent, width=width)
        self.configure(padx=16, pady=20)

        self._wrapper = textwrap.TextWrapper(width=32, break_long_words=False, break_on_hyphens=False)
        self._high_contrast = False
        self._font_variant = "m"
        self._current_text = ""
        self._current_mood = "neutral"
        self._bubble_wrap = width - 72

        self.title_label = tk.Label(self, text="Borre", font=("Arial", 16, "bold"))
        self.title_label.pack(anchor="w")

        self.bubble = tk.Frame(self, bg="#f5f6fa", padx=16, pady=12, highlightthickness=2)
        self.bubble.pack(fill="x", pady=(12, 0))
        self.bubble.grid_columnconfigure(1, weight=1)

        self.emoji_label = tk.Label(self.bubble, text="🙂", font=("Segoe UI Emoji", 20), bg="#f5f6fa")
        self.emoji_label.grid(row=0, column=0, sticky="n", padx=(0, 12))

        self.dialog_label = tk.Label(
            self.bubble,
            text="",
            font=("Arial", 12),
            justify="left",
            wraplength=self._bubble_wrap,
            bg="#f5f6fa",
        )
        self.dialog_label.grid(row=0, column=1, sticky="w")

        self.apply_preferences(high_contrast=False, font_variant="m")
        self.set_dialog("Hola, en que te ayudo?", mood="neutral")

    def apply_preferences(self, *, high_contrast: bool, font_variant: str) -> None:
        """Adjust typography and palette according to accessibility toggles."""
        self._high_contrast = high_contrast
        self._font_variant = font_variant if font_variant in self._FONTS else "m"

        palette = self._PALETTES["high" if high_contrast else "normal"]
        fonts = self._FONTS[self._font_variant]

        self.configure(bg=palette["panel_bg"])
        self.title_label.configure(bg=palette["panel_bg"], fg=palette["text"], font=fonts["title"])

        self.bubble.configure(bg=palette["bubble_bg"])
        self.emoji_label.configure(bg=palette["bubble_bg"], fg=palette["text"])
        self.dialog_label.configure(bg=palette["bubble_bg"], fg=palette["text"], font=fonts["dialog"])

        self._wrapper.width = fonts["wrapper"]
        self.dialog_label.configure(wraplength=self._bubble_wrap)

        if self._current_text:
            self.set_dialog(self._current_text, mood=self._current_mood)

    def set_dialog(self, text: str, *, mood: str = "neutral") -> None:
        """Update the dialog bubble text and mood."""
        mood_config = self._MOOD_STYLES.get(mood, self._MOOD_STYLES["neutral"])
        self.emoji_label.configure(text=mood_config["emoji"])

        border_key = "border_high" if self._high_contrast else "border"
        border_color = mood_config.get(border_key, mood_config["border"])
        self.bubble.configure(highlightbackground=border_color, highlightcolor=border_color)

        prepared = self._prepare_text(text)
        self.dialog_label.configure(text=prepared)

        self._current_text = text
        self._current_mood = mood

    def _prepare_text(self, text: str) -> str:
        """Clamp text content to a maximum of two lines."""
        sanitized = " ".join(text.split())
        if not sanitized:
            return ""

        lines = self._wrapper.wrap(sanitized)
        if len(lines) <= 2:
            return "\n".join(lines)

        first_line = lines[0]
        remainder = " ".join(lines[1:])
        second_line = textwrap.shorten(remainder, width=self._wrapper.width, placeholder="...")
        return f"{first_line}\n{second_line}"