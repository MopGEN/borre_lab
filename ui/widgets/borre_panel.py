from __future__ import annotations

import tkinter as tk
from pathlib import Path
from typing import Dict, Optional, Tuple

from PIL import Image, ImageTk

from core.palette import ACCENT, PANEL, SPACE, THEMES, TYPE, TYPE_SCALE, scale_type, RADIUS_MD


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

    _EVENT_STATE_MAP = {
        "intro": "idle",
        "reset": "idle",
        "compare": "think",
        "explore": "think",
        "pause": "think",
        "swap": "happy",
        "success": "happy",
        "hint": "hint",
        "error": "oops",
        "no_swap": "oops",
        "wrong": "oops",
        "finished": "celebrate",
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

        self._sprites_raw: Dict[str, Image.Image] = {}
        self._img: Dict[str, tk.PhotoImage] = {}
        self._photo_cache: Dict[Tuple[str, int, str, bool], ImageTk.PhotoImage] = {}
        self._current_sprite_image: Optional[ImageTk.PhotoImage] = None

        self._bubble_border_color = ACCENT
        self._flash_job: Optional[str] = None
        self._shake_job: Optional[str] = None
        self._base_dialog_padx = 0
        self._last_error_display = False
        self._animations_enabled = True
        self.use_matte = True
        self._matte_cache: Dict[Tuple[str, int, str], Image.Image] = {}
        self._card_bg = "#0E1525"
        self._card_border = ACCENT

        self.configure(padx=SPACE["lg"], pady=SPACE["lg"])
        self.columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0, relief="flat", height=200)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        self.grid_rowconfigure(1, weight=1)

        self.dialog_frame = tk.Frame(self, bd=0, highlightthickness=0)
        self.dialog_frame.grid(row=1, column=0, sticky="nsew", pady=(SPACE["md"], 0))
        self.dialog_frame.columnconfigure(0, weight=1)
        self.dialog_frame.grid_rowconfigure(1, weight=1)

        self.title_label = tk.Label(self.dialog_frame, text="Borre", anchor="w")
        self.title_label.grid(row=0, column=0, sticky="w")

        self.bubble = tk.Label(
            self.dialog_frame,
            text="",
            justify="left",
            anchor="nw",
            wraplength=width - SPACE["lg"] * 2,
            bd=0,
            highlightthickness=2,
            padx=SPACE["md"],
            pady=SPACE["sm"],
        )
        self.bubble.grid(row=1, column=0, sticky="nsew", pady=(SPACE["sm"], 0))
        self.dialog_frame.bind("<Configure>", self._update_wraplength)
        self.bubble.bind("<Configure>", self._update_wraplength)

        self._base_dialog_padx = int(self.dialog_frame.grid_info().get("padx", 0) or 0)

        self.restyle(THEMES["normal"], scale_type(TYPE, "M"))
        self.set_state("idle")
        self.set_dialog("Hola, ¿en qué te ayudo?", mood="neutral")

    # ------------------------------------------------------------------
    # Public API
    def set_animations_enabled(self, flag: bool) -> None:
        """Enable or disable micro animations such as flashes or shakes."""
        self._animations_enabled = bool(flag)
        if not self._animations_enabled:
            self._cancel_flash()
            self._cancel_shake()
            self._restore_border_color()
            self._set_dialog_padx(self._base_dialog_padx)

    def _update_wraplength(self, event: Optional[tk.Event] = None) -> None:
        try:
            width = self.dialog_frame.winfo_width()
        except tk.TclError:
            return
        if width <= 1:
            width = self.dialog_frame.winfo_reqwidth()
        inner = max(220, width - 24)
        inner = min(inner, 520)
        self.bubble.configure(wraplength=inner)

    def set_state(self, name: str) -> None:
        """Change the currently displayed sprite without reloading from disk."""
        key = (name or "").lower()
        state = self._MOOD_TO_STATE.get(key, key)
        if state not in self._SPRITE_KEYS:
            state = "idle"
        try:
            self._ensure_photo(state)
        except FileNotFoundError:
            print("[BorrePanel] missing:", state)
            state = "idle"
            try:
                self._ensure_photo(state)
            except FileNotFoundError:
                pass
        self._current_state = state
        self._render_current_sprite()

    def set_dialog(self, text: str, mood: Optional[str] = None) -> None:
        """Display a dialog message, optionally updating the sprite mood."""
        if mood is not None:
            self.set_state(mood)
        self._current_text = text or ""
        self._last_error_display = False
        prepared = self._prepare_text(self._current_text)
        self.bubble.configure(text=prepared)
        self.after_idle(self._update_wraplength)

    def restyle(self, theme: Dict[str, str], type_tokens: Dict[str, int]) -> None:
        """Update colors and typography using the provided design tokens."""
        self._current_theme = theme
        self._current_type_tokens = type_tokens

        panel_bg = theme.get("surface", theme.get("background", PANEL))
        bubble_bg = theme.get("surface", PANEL)
        accent = theme.get("accent", ACCENT)
        card_bg = theme.get("borre_card_bg", panel_bg)
        card_border = theme.get("borre_card_border", accent)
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
        )
        self._set_base_border_color(accent)
        self._card_bg = card_bg
        self._card_border = card_border
        self._photo_cache.clear()
        self._matte_cache.clear()

        if self._current_text:
            self.set_dialog(self._current_text)
        self._render_current_sprite()

    def notify(self, event_type: str) -> None:
        """React to high-level events with appropriate sprite changes and cues."""
        if not event_type:
            return
        event = event_type.lower()
        state = self._EVENT_STATE_MAP.get(event)
        if state is None:
            return

        error_events = {"error", "no_swap", "wrong"}
        hint_events = {"hint"}

        if state not in self._sprites_raw:
            fallback = "think" if (event in error_events or event in hint_events) else "idle"
            if fallback in self._sprites_raw:
                state = fallback

        self.set_state(state)
        self._cancel_flash()
        self._cancel_shake()

        if event not in error_events:
            self._reset_dialog_text()

        if event in {"swap", "success"}:
            success_color = self._current_theme.get("status_ok", ACCENT)
            self._flash_border(success_color, duration=240)
        elif event in hint_events:
            hint_color = self._current_theme.get("accent_alt", self._current_theme.get("accent", ACCENT))
            self._flash_border(hint_color, duration=260)
        elif event in error_events:
            error_color = self._current_theme.get("status_err", "#FB7185")
            self._apply_error_text_cue()
            self._flash_border(error_color, duration=280)
            self._shake()
        elif event == "finished":
            celebrate_color = self._current_theme.get("status_ok", ACCENT)
            self._flash_border(celebrate_color, duration=300)

    # ------------------------------------------------------------------
    # Backwards compatibility hook
    def apply_preferences(self, *, high_contrast: bool, font_variant: str) -> None:
        """Legacy entry point used by existing frames to restyle the panel."""
        mode = "high_contrast" if high_contrast else "normal"
        theme = THEMES.get(mode, THEMES["normal"])
        key = (font_variant or "m").upper()
        if key not in TYPE_SCALE:
            key = "M"
        type_tokens = scale_type(TYPE, key)
        self.restyle(theme, type_tokens)

    # ------------------------------------------------------------------
    # Internal helpers
    def _ensure_photo(self, state: str) -> tk.PhotoImage:
        photo = self._img.get(state)
        if photo is None:
            path = self._assets_dir / f"borre_{state}.png"
            if not path.exists():
                if state != "idle":
                    return self._ensure_photo("idle")
                photo = tk.PhotoImage(width=1, height=1)
                self._img[state] = photo
                return photo
            try:
                photo = tk.PhotoImage(file=str(path))
            except tk.TclError:
                if state != "idle":
                    return self._ensure_photo("idle")
                photo = tk.PhotoImage(width=1, height=1)
            self._img[state] = photo
        return photo

    def _ensure_raw_image(self, state: str) -> Optional[Image.Image]:
        image = self._sprites_raw.get(state)
        if image is not None:
            return image
        path = self._assets_dir / f"borre_{state}.png"
        if not path.exists():
            return None
        try:
            image = Image.open(path).convert("RGBA")
        except OSError:
            return None
        self._sprites_raw[state] = image
        return image


    def _prepare_text(self, text: str) -> str:
        sanitized = " ".join(text.split())
        return sanitized

    def _on_canvas_configure(self, event: tk.Event) -> None:
        if event.width <= 0:
            return
        self._render_current_sprite()

    def _get_photo(self, state: str, width: int, card_bg: str) -> Optional[ImageTk.PhotoImage]:
        image = self._ensure_raw_image(state)
        fallback_used = False
        if image is None and state != "idle":
            image = self._ensure_raw_image("idle")
            fallback_used = True
        if image is None:
            image = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
            state = "idle"
        target_width = max(1, int(width))
        base_width = image.width
        if target_width >= base_width:
            scaled = image
        else:
            ratio = target_width / base_width
            new_height = max(1, int(image.height * ratio))
            scaled = image.resize((target_width, new_height), Image.LANCZOS)

        final_width = scaled.width
        cache_state = "idle" if fallback_used else state
        cache_key = (cache_state, final_width, card_bg, self.use_matte)
        cached = self._photo_cache.get(cache_key)
        if cached is not None:
            return cached

        source = scaled if scaled is not image else image
        if self.use_matte and "A" in source.getbands():
            matte_key = (state, final_width, card_bg)
            composite = self._matte_cache.get(matte_key)
            if composite is None:
                rgba = self._hex_to_rgba(card_bg)
                base = Image.new("RGBA", source.size, rgba)
                base.alpha_composite(source)
                composite = base
                self._matte_cache[matte_key] = composite
            work_image = composite
        else:
            if source.mode != "RGBA":
                work_image = source.convert("RGBA")
            elif source is image:
                work_image = source.copy()
            else:
                work_image = source

        photo = ImageTk.PhotoImage(work_image)
        photo._pil_image = work_image  # type: ignore[attr-defined]
        self._photo_cache[cache_key] = photo
        return photo

    def _draw_card_background(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        radius: int,
        fill: str,
        outline: str,
        *,
        border_width: int = 2,
    ) -> None:
        tags = "card"
        r = max(0, min(radius, int((x2 - x1) / 2), int((y2 - y1) / 2)))
        if r <= 0:
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline=outline, width=border_width, tags=tags)
            return

        # Fill center and sides
        self.canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline="", tags=tags)
        self.canvas.create_rectangle(x1, y1 + r, x2, y2 - r, fill=fill, outline="", tags=tags)

        # Fill corners
        corner_specs = [
            (x2 - 2 * r, y1, x2, y1 + 2 * r, 0),
            (x1, y1, x1 + 2 * r, y1 + 2 * r, 90),
            (x1, y2 - 2 * r, x1 + 2 * r, y2, 180),
            (x2 - 2 * r, y2 - 2 * r, x2, y2, 270),
        ]
        for spec in corner_specs:
            self.canvas.create_arc(*spec[:4], start=spec[4], extent=90, style="pieslice", fill=fill, outline="", tags=tags)

        # Outline straight segments
        lines = [
            (x1 + r, y1, x2 - r, y1),
            (x2, y1 + r, x2, y2 - r),
            (x2 - r, y2, x1 + r, y2),
            (x1, y2 - r, x1, y1 + r),
        ]
        for x_start, y_start, x_end, y_end in lines:
            self.canvas.create_line(
                x_start,
                y_start,
                x_end,
                y_end,
                fill=outline,
                width=border_width,
                capstyle="round",
                tags=tags,
            )

        for spec in corner_specs:
            self.canvas.create_arc(
                *spec[:4],
                start=spec[4],
                extent=90,
                style="arc",
                outline=outline,
                width=border_width,
                tags=tags,
            )

    def _render_current_sprite(self) -> None:
        canvas_width = max(1, self.canvas.winfo_width() or self.canvas.winfo_reqwidth())
        margin = SPACE["sm"]
        inner_padding = SPACE["md"]

        card_left = margin
        card_right = canvas_width - margin
        if card_right <= card_left:
            card_right = card_left + 10

        available_width = max(1, int(card_right - card_left - inner_padding * 2))
        photo = self._get_photo(self._current_state, available_width, self._card_bg)
        if photo is None:
            return

        card_height = photo.height() + inner_padding * 2
        card_top = margin
        card_bottom = card_top + card_height
        canvas_height = max(card_bottom + margin, self.canvas.winfo_height(), self.canvas.winfo_reqheight())
        self.canvas.configure(height=int(canvas_height))

        self.canvas.delete("card")
        self.canvas.delete("sprite")
        radius = int(min(RADIUS_MD, (card_right - card_left) / 2, (card_bottom - card_top) / 2))
        self._draw_card_background(
            card_left,
            card_top,
            card_right,
            card_bottom,
            radius,
            self._card_bg,
            self._card_border,
        )

        x = (card_left + card_right) / 2
        y = card_top + inner_padding + photo.height() / 2
        self.canvas.create_image(x, y, image=photo, anchor="center", tags="sprite")
        self._current_sprite_image = photo

    @staticmethod
    def _hex_to_rgba(value: str) -> Tuple[int, int, int, int]:
        color = value.strip().lstrip("#")
        if len(color) == 6:
            r = int(color[0:2], 16)
            g = int(color[2:4], 16)
            b = int(color[4:6], 16)
            return r, g, b, 255
        if len(color) == 8:
            r = int(color[0:2], 16)
            g = int(color[2:4], 16)
            b = int(color[4:6], 16)
            a = int(color[6:8], 16)
            return r, g, b, a
        return 0, 0, 0, 255

    def _set_base_border_color(self, color: str) -> None:
        self._bubble_border_color = color
        self._update_highlight(color)

    def _update_highlight(self, color: str) -> None:
        self.bubble.configure(highlightbackground=color, highlightcolor=color)

    def _restore_border_color(self) -> None:
        self._update_highlight(self._bubble_border_color)

    def _flash_border(self, color: str, *, duration: int = 240) -> None:
        if not color:
            return
        self._update_highlight(color)
        if not self._animations_enabled:
            return

        def restore() -> None:
            self._restore_border_color()
            self._flash_job = None

        self._flash_job = self.after(duration, restore)

    def _cancel_flash(self) -> None:
        if self._flash_job is not None:
            try:
                self.after_cancel(self._flash_job)
            finally:
                self._flash_job = None
        self._restore_border_color()

    def _shake(self, magnitude: int = 6, interval: int = 40) -> None:
        if not self._animations_enabled:
            return

        offsets = [magnitude, -magnitude, magnitude // 2, -magnitude // 2, 0]

        def apply(index: int = 0) -> None:
            if index >= len(offsets):
                self._set_dialog_padx(self._base_dialog_padx)
                self._shake_job = None
                return
            self._set_dialog_padx(self._base_dialog_padx + offsets[index])
            self._shake_job = self.after(interval, apply, index + 1)

        apply()

    def _cancel_shake(self) -> None:
        if self._shake_job is not None:
            try:
                self.after_cancel(self._shake_job)
            finally:
                self._shake_job = None
        self._set_dialog_padx(self._base_dialog_padx)

    def _set_dialog_padx(self, value: int) -> None:
        self.dialog_frame.grid_configure(padx=value)

    def _apply_error_text_cue(self) -> None:
        if not self._current_text:
            display = self._prepare_text("😅")
        else:
            display = self._prepare_text(f"{self._current_text} 😅")
        self.bubble.configure(text=display)
        self._last_error_display = True

    def _reset_dialog_text(self) -> None:
        if not self._last_error_display:
            return
        self.bubble.configure(text=self._prepare_text(self._current_text))
        self._last_error_display = False
