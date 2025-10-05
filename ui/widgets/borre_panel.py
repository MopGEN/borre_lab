import textwrap
import tkinter as tk


class BorrePanel(tk.Frame):
    """Side panel with a two-line speech bubble for Borre's guidance."""

    _MOOD_STYLES = {
        "neutral": {"emoji": "🙂", "border": "#9fa4af"},
        "good": {"emoji": "😄", "border": "#2e8b57"},
        "warn": {"emoji": "⚠️", "border": "#cc8b00"},
        "bad": {"emoji": "😟", "border": "#c23b22"},
    }

    def __init__(self, parent, *, width: int = 240):
        super().__init__(parent, width=width)
        self.configure(padx=16, pady=20)

        self._wrapper = textwrap.TextWrapper(width=36, break_long_words=False, break_on_hyphens=False)

        title = tk.Label(self, text="Borre", font=("Arial", 16, "bold"))
        title.pack(anchor="w")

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
            wraplength=width - 72,
            bg="#f5f6fa",
        )
        self.dialog_label.grid(row=0, column=1, sticky="w")

        self.set_dialog("Hola, en que te ayudo?", mood="neutral")

    def set_dialog(self, text: str, *, mood: str = "neutral") -> None:
        """Update the dialog bubble text and mood."""
        mood_config = self._MOOD_STYLES.get(mood, self._MOOD_STYLES["neutral"])
        self.emoji_label.configure(text=mood_config["emoji"])

        border_color = mood_config["border"]
        self.bubble.configure(highlightbackground=border_color, highlightcolor=border_color)

        prepared = self._prepare_text(text)
        self.dialog_label.configure(text=prepared)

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
