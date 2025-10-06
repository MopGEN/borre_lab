import tkinter as tk
from typing import Callable, List, Tuple

from core.palette import (
    HIGH_CONTRAST_THEME,
    NORMAL_CONTRAST_THEME,
    PADDING_LG,
    PADDING_MD,
    PADDING_SM,
    TYPOGRAPHY_SCALE,
)


class MenuFrame(tk.Frame):
    """Main menu that routes to the available mini-apps and allows exiting."""

    THEMES = {
        "normal": NORMAL_CONTRAST_THEME,
        "high": HIGH_CONTRAST_THEME,
    }

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        self.contrast_mode = "normal"
        self.size_mode = "m"
        self.theme = self.THEMES[self.contrast_mode]

        self.configure(padx=PADDING_LG, pady=PADDING_LG)

        self.title_label = tk.Label(self, text="Menu principal")
        self.title_label.pack(anchor="w", pady=(0, PADDING_LG))

        buttons: List[Tuple[str, Callable[[], None]]] = [
            ("Calculadora", lambda: controller.show_frame("CalculatorFrame")),
            ("Borre y la Burbuja", self._go_bubble),
            ("Ayuda a ordenar a Borre", lambda: controller.show_frame("OrderBorreFrame")),
            ("Salir", self._exit_app),
        ]

        self._buttons: List[tk.Button] = []
        for text, command in buttons:
            btn = tk.Button(self, text=text, command=command, takefocus=True, highlightthickness=2)
            btn.pack(fill="x", pady=(0, PADDING_SM), ipadx=PADDING_MD, ipady=PADDING_MD)
            self._buttons.append(btn)

        self.apply_accessibility(self.contrast_mode, self.size_mode)
        self.after(0, self._focus_first_button)

    def apply_accessibility(self, contrast: str, size: str) -> None:
        mode = contrast if contrast in self.THEMES else "normal"
        self.contrast_mode = mode
        self.theme = self.THEMES[self.contrast_mode]

        size_key = (size or "m").lower()
        if size_key not in ("s", "m", "l"):
            size_key = "m"
        self.size_mode = size_key

        palette = self.theme
        base_size = TYPOGRAPHY_SCALE[self.size_mode.upper()]["font_size"]

        title_font = ("Arial", base_size + 6, "bold")
        button_font = ("Arial", base_size + 2, "bold")

        self.configure(bg=palette["background"])
        self.title_label.configure(bg=palette["background"], fg=palette["text_primary"], font=title_font)

        for btn in self._buttons:
            btn.configure(
                bg=palette["surface"],
                fg=palette["text_primary"],
                activebackground=palette["surface"],
                activeforeground=palette["text_primary"],
                highlightbackground=palette["border"],
                highlightcolor=palette["accent"],
                font=button_font,
                borderwidth=0,
                relief="flat",
                cursor="hand2",
            )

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
