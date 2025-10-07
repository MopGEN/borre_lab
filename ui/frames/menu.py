import tkinter as tk
from tkinter import ttk
from typing import Callable, Dict, List, Tuple

from core.palette import HIGH_CONTRAST_THEME, NORMAL_CONTRAST_THEME, PADDING_LG, TYPOGRAPHY_SCALE


class MenuFrame(tk.Frame):
    """Main menu that routes to the available mini-apps and allows exiting."""

    THEMES = {
        "normal": NORMAL_CONTRAST_THEME,
        "high": HIGH_CONTRAST_THEME,
    }

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        self._style = ttk.Style(self)

        self.contrast_mode = self._normalize_contrast(getattr(controller, "contrast_mode", "normal"))
        self.size_mode = self._normalize_size(getattr(controller, "size_mode", "m"))
        self.theme = self.THEMES[self.contrast_mode]

        self.configure(padx=PADDING_LG, pady=PADDING_LG)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.title_label = tk.Label(self, text="Calculadora by Borre", anchor="center")
        self.title_label.grid(row=0, column=0, sticky="n", padx=24, pady=(16, 12))

        self.buttons_frame = tk.Frame(self)
        self.buttons_frame.grid(row=1, column=0, sticky="n", pady=(0, PADDING_LG))
        self.buttons_frame.grid_columnconfigure(0, weight=1)

        buttons: List[Tuple[str, Callable[[], None]]] = [
            ("Calculadora", lambda: controller.show_frame("CalculatorFrame")),
            ("Borre y la Burbuja", self._go_bubble),
            ("Ayuda a ordenar a Borre", lambda: controller.show_frame("OrderBorreFrame")),
            ("Salir", self._exit_app),
        ]

        self._buttons: List[ttk.Button] = []
        self._button_styles: Dict[ttk.Button, str] = {}
        for index, (text, command) in enumerate(buttons):
            style_name = "MenuPrimary.TButton" if text == "Salir" else "Menu.TButton"
            btn = ttk.Button(
                self.buttons_frame,
                text=text,
                command=command,
                takefocus=True,
                style=style_name,
            )
            pady = (0, 12) if index < len(buttons) - 1 else (0, 0)
            btn.grid(row=index, column=0, sticky="ew", padx=32, pady=pady, ipadx=8)
            btn.configure(cursor="hand2")
            self._buttons.append(btn)
            self._button_styles[btn] = style_name

        self.refresh_styles()
        self.bind("<Visibility>", lambda e: self.refresh_styles())
        self.after(0, self._focus_first_button)

    def apply_accessibility(self, contrast: str, size: str) -> None:
        self.contrast_mode = self._normalize_contrast(contrast)
        self.theme = self.THEMES[self.contrast_mode]
        self.size_mode = self._normalize_size(size)
        self.refresh_styles()

    def refresh_styles(self) -> None:
        palette, fonts = self._build_styles()

        self.configure(bg=palette["background"])
        self.title_label.configure(
            bg=palette["background"],
            fg=palette["text_primary"],
            font=fonts["title"],
        )
        self.buttons_frame.configure(bg=palette["background"])
        for button in self._buttons:
            style_name = self._button_styles.get(button, "Menu.TButton")
            button.configure(style=style_name)

    def _build_styles(self) -> Tuple[dict, dict]:
        palette = self._resolve_palette()
        fonts = self._resolve_fonts()

        bg = palette["background"]
        surface = palette.get("surface", bg)
        surface_hover = palette.get("select_bg", palette.get("accent", surface))
        text_primary = palette.get("text_primary", "#000000")
        text_secondary = palette.get("text_secondary", text_primary)
        accent = palette.get("accent", text_primary)
        accent_on = palette.get("accent_on", text_primary)
        border = palette.get("border", accent)

        # Ensure theme supports background colors
        if self._style.theme_use() != "clam":
            try:
                self._style.theme_use("clam")
            except tk.TclError:
                pass

        common_options = {
            "padding": (18, 12),
            "relief": "flat",
            "borderwidth": 1,
            "font": fonts["button"],
            "foreground": text_primary,
            "background": surface,
            "bordercolor": border,
            "focuscolor": accent,
            "focusthickness": 2,
        }
        self._style.configure("Menu.TButton", **common_options)
        self._style.map(
            "Menu.TButton",
            foreground=[
                ("disabled", text_secondary),
                ("pressed", text_primary),
                ("active", text_primary),
            ],
            background=[
                ("disabled", surface),
                ("pressed", surface_hover),
                ("active", surface_hover),
            ],
            bordercolor=[
                ("focus", accent),
                ("active", accent),
            ],
        )

        primary_options = dict(common_options)
        primary_options.update(
            {
                "background": accent,
                "foreground": accent_on,
                "bordercolor": accent,
            }
        )
        self._style.configure("MenuPrimary.TButton", **primary_options)
        self._style.map(
            "MenuPrimary.TButton",
            foreground=[
                ("disabled", text_secondary),
                ("pressed", accent_on),
                ("active", accent_on),
            ],
            background=[
                ("disabled", accent),
                ("pressed", palette.get("select_border", accent)),
                ("active", palette.get("select_border", accent)),
            ],
            bordercolor=[
                ("focus", palette.get("select_border", accent)),
                ("active", palette.get("select_border", accent)),
            ],
        )

        return palette, fonts

    def _resolve_palette(self) -> dict:
        state = getattr(self.controller, "state", None)
        if state is not None:
            high_contrast_state = getattr(state, "high_contrast", None)
            if isinstance(high_contrast_state, bool):
                self.contrast_mode = "high" if high_contrast_state else "normal"
                self.theme = self.THEMES[self.contrast_mode]

        palette_obj = getattr(self.controller, "palette", None)
        if palette_obj:
            attrs = ("bg", "surface", "fg", "fg_muted", "accent", "accent_on", "border")
            palette_data = {}
            for attr in attrs:
                value = getattr(palette_obj, attr, None)
                if value is not None:
                    palette_data[attr] = value

            if self.contrast_mode == "high":
                high_suffix = "_hc"
                for attr in attrs:
                    hc_value = getattr(palette_obj, f"{attr}{high_suffix}", None)
                    if hc_value is not None:
                        palette_data[attr] = hc_value

            mapped = {
                "background": palette_data.get("bg", self.theme["background"]),
                "surface": palette_data.get("surface", self.theme["surface"]),
                "text_primary": palette_data.get("fg", self.theme["text_primary"]),
                "text_secondary": palette_data.get("fg_muted", self.theme["text_secondary"]),
                "accent": palette_data.get("accent", self.theme["accent"]),
                "accent_on": palette_data.get("accent_on", self.theme.get("accent_on", self.theme["text_primary"])),
                "border": palette_data.get("border", self.theme["border"]),
                "select_bg": self.theme.get("select_bg", self.theme["surface"]),
                "select_border": self.theme.get("select_border", self.theme["accent"]),
            }
            return mapped

        theme_key = "high" if self.contrast_mode == "high" else "normal"
        theme = self.THEMES[theme_key]
        self.theme = theme
        return theme

    def _resolve_fonts(self) -> dict:
        size_key = self._detect_size_mode()
        base_scale = TYPOGRAPHY_SCALE[size_key.upper()]["font_size"]

        typography = getattr(self.controller, "typography", None)
        family = "Arial"
        body_size = base_scale
        if typography:
            body = getattr(typography, "body", None)
            if body is not None:
                family = getattr(body, "family", family)
                body_size = getattr(body, "size", body_size)

        button_size = body_size + 2
        title_size = max(body_size + 6, button_size + 2)

        fonts = {
            "button": (family, button_size, "bold"),
            "title": (family, title_size, "bold"),
        }
        return fonts

    def _detect_size_mode(self) -> str:
        state = getattr(self.controller, "state", None)
        if state is not None:
            font_scale = getattr(state, "font_scale", None)
            if isinstance(font_scale, str):
                normalized = self._normalize_size(font_scale)
                if normalized:
                    self.size_mode = normalized
            elif isinstance(font_scale, bool):
                self.size_mode = "l" if font_scale else self.size_mode

        controller_size = getattr(self.controller, "size_mode", None)
        normalized = self._normalize_size(controller_size)
        if normalized:
            self.size_mode = normalized
        return self.size_mode.upper()

    @staticmethod
    def _normalize_contrast(value: str) -> str:
        if isinstance(value, str) and value.lower().startswith("h"):
            return "high"
        return "normal"

    @staticmethod
    def _normalize_size(value) -> str:
        if isinstance(value, str):
            lowered = value.lower()
            if lowered in ("s", "m", "l"):
                return lowered
        return "m"

    def _focus_first_button(self) -> None:
        if self._buttons:
            self._buttons[0].focus_set()

    def _go_bubble(self) -> None:
        handler = getattr(self.controller, "show_frame", None)
        if callable(handler):
            handler("bubble")

    def _exit_app(self) -> None:
        closer = getattr(self.controller, "app_quit", None)
        if callable(closer):
            closer()
            return

        destroy = getattr(self.controller, "destroy", None)
        if callable(destroy):
            destroy()
            return

        quit_method = getattr(self.controller, "quit", None)
        if callable(quit_method):
            quit_method()


# MenuFrame: título centrado y botones accesibles (HC + S/M/L)
