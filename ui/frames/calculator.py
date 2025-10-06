import tkinter as tk
from typing import Dict, Optional

from core.math_eval import format_number, safe_eval_expr
from core.palette import (
    HIGH_CONTRAST_THEME,
    NORMAL_CONTRAST_THEME,
    PADDING_MD,
    PADDING_SM,
    TYPOGRAPHY_SCALE,
)
from core.strings import CALCULATOR_COPY
from ui.widgets import BorrePanel

DISPLAY_MAP: Dict[str, str] = {
    "/": "÷",
    "*": "×",
    "-": "−",
}

INPUT_MAP: Dict[str, str] = {
    "÷": "/",
    "×": "*",
    "−": "-",
}

OPERATORS = "+-*/"


class CalculatorFrame(tk.Frame):
    """Accessible calculator UI backed by the safe expression evaluator."""

    THEMES = {
        "normal": {
            "background": NORMAL_CONTRAST_THEME["background"],
            "surface": NORMAL_CONTRAST_THEME["surface"],
            "text": NORMAL_CONTRAST_THEME["text_primary"],
            "text_secondary": NORMAL_CONTRAST_THEME["text_secondary"],
            "border": NORMAL_CONTRAST_THEME["border"],
            "accent": NORMAL_CONTRAST_THEME["accent"],
            "accent_on": NORMAL_CONTRAST_THEME["accent_on"],
        },
        "high": {
            "background": HIGH_CONTRAST_THEME["background"],
            "surface": HIGH_CONTRAST_THEME["surface"],
            "text": HIGH_CONTRAST_THEME["text_primary"],
            "text_secondary": HIGH_CONTRAST_THEME["text_secondary"],
            "border": HIGH_CONTRAST_THEME["border"],
            "accent": HIGH_CONTRAST_THEME["accent"],
            "accent_on": HIGH_CONTRAST_THEME["accent_on"],
        },
    }

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        self.contrast_mode = "normal"
        self.font_variant = "m"
        self.theme = self.THEMES[self.contrast_mode]

        self.expression: str = ""
        self.just_evaluated = False
        self.error_active = False

        self.display_var = tk.StringVar(value="0")
        self.message_var = tk.StringVar(value="")

        self._button_refs: list[tk.Button] = []
        self._binding_ids: list[tuple[str, str]] = []
        self._binding_root: Optional[tk.Misc] = None
        self._shortcuts_registered = False

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.borre_panel = BorrePanel(self)
        self.borre_panel.grid(row=0, column=0, sticky="nsw")

        self.content = tk.Frame(self)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_rowconfigure(1, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.header = tk.Frame(self.content)
        self.header.grid(row=0, column=0, sticky="ew", padx=PADDING_MD, pady=(PADDING_MD, PADDING_SM))
        self.header.grid_columnconfigure(1, weight=1)

        self.nav_button = tk.Button(
            self.header,
            text="← Menú principal",
            command=self._go_to_menu,
            takefocus=True,
        )
        self.nav_button.grid(row=0, column=0, sticky="w", padx=(0, PADDING_SM))

        self.title_label = tk.Label(self.header, text="Calculadora")
        self.title_label.grid(row=0, column=1, sticky="w")

        self.display_frame = tk.Frame(self.content, padx=PADDING_MD, pady=PADDING_SM)
        self.display_frame.grid(row=1, column=0, sticky="ew")
        self.display_frame.grid_columnconfigure(0, weight=1)

        self.display_label = tk.Label(
            self.display_frame,
            textvariable=self.display_var,
            anchor="e",
            relief="flat",
            padx=PADDING_MD,
            pady=PADDING_MD,
        )
        self.display_label.grid(row=0, column=0, sticky="ew")

        self.message_label = tk.Label(
            self.display_frame,
            textvariable=self.message_var,
            anchor="w",
        )
        self.message_label.grid(row=1, column=0, sticky="ew", pady=(PADDING_SM // 2, 0))

        self.keypad = tk.Frame(self.content)
        self.keypad.grid(row=2, column=0, sticky="nsew", padx=PADDING_MD, pady=(0, PADDING_MD))
        for idx in range(4):
            self.keypad.grid_columnconfigure(idx, weight=1)
        for idx in range(5):
            self.keypad.grid_rowconfigure(idx, weight=1)

        layout = [
            ["C", "(", ")", "←"],
            ["7", "8", "9", "÷"],
            ["4", "5", "6", "×"],
            ["1", "2", "3", "−"],
            ["0", ".", "=", "+"],
        ]

        for r, row in enumerate(layout):
            for c, symbol in enumerate(row):
                btn = tk.Button(
                    self.keypad,
                    text=symbol,
                    takefocus=True,
                    highlightthickness=2,
                )
                btn.configure(command=lambda s=symbol, button=btn: self._on_button_press(s, button))
                btn.grid(
                    row=r,
                    column=c,
                    sticky="nsew",
                    padx=PADDING_SM,
                    pady=PADDING_SM,
                    ipadx=8,
                    ipady=12,
                )
                self._button_refs.append(btn)

        self.apply_accessibility(self.contrast_mode, self.font_variant)
        self.after(0, self._register_shortcuts)
        self._show_intro()

    def apply_accessibility(self, contrast: str, size: str) -> None:
        mode = contrast if contrast in self.THEMES else "normal"
        self.contrast_mode = mode
        self.theme = self.THEMES[self.contrast_mode]

        size_key = (size or "m").lower()
        if size_key not in ("s", "m", "l"):
            size_key = "m"
        self.font_variant = size_key

        self._apply_theme()
        self._apply_fonts()
        self._update_display()
        self._update_error_state()
        self.borre_panel.apply_preferences(
            high_contrast=self.contrast_mode == "high",
            font_variant=self.font_variant,
        )

    def _apply_theme(self) -> None:
        palette = self.theme

        self.configure(bg=palette["background"])
        self.content.configure(bg=palette["background"])
        self.header.configure(bg=palette["background"])
        self.display_frame.configure(bg=palette["background"])
        self.keypad.configure(bg=palette["background"])

        self.title_label.configure(bg=palette["background"], fg=palette["text"])

        border_color = palette["border"]
        focus_color = palette["accent"]

        self.display_label.configure(
            bg=palette["surface"],
            fg=palette["text"],
            borderwidth=1,
            relief="solid",
            highlightthickness=0,
        )
        self.message_label.configure(bg=palette["background"], fg=palette["text_secondary"])

        self.nav_button.configure(
            bg=palette["surface"],
            fg=palette["text"],
            activebackground=palette["surface"],
            activeforeground=palette["text"],
            highlightthickness=2,
            highlightbackground=border_color,
            highlightcolor=focus_color,
            borderwidth=0,
            relief="flat",
            cursor="hand2",
            padx=PADDING_SM,
            pady=PADDING_SM // 2,
        )

        for btn in self._button_refs:
            btn.configure(
                bg=palette["surface"],
                fg=palette["text"],
                activebackground=palette["surface"],
                activeforeground=palette["text"],
                highlightbackground=border_color,
                highlightcolor=focus_color,
            )

    def _apply_fonts(self) -> None:
        size_map = {
            "s": TYPOGRAPHY_SCALE["S"]["font_size"],
            "m": TYPOGRAPHY_SCALE["M"]["font_size"],
            "l": TYPOGRAPHY_SCALE["L"]["font_size"],
        }
        base = size_map[self.font_variant]

        display_font = ("Arial", base + 12, "bold")
        button_font = ("Arial", base, "bold")
        message_font = ("Arial", max(base - 2, 10))
        title_font = ("Arial", base + 4, "bold")

        self.display_label.configure(font=display_font)
        self.message_label.configure(font=message_font)
        self.title_label.configure(font=title_font)
        self.nav_button.configure(font=button_font)
        for btn in self._button_refs:
            btn.configure(font=button_font)

    def _register_shortcuts(self) -> None:
        if self._shortcuts_registered:
            return
        root = self.winfo_toplevel()
        self._binding_root = root
        bindings = [
            ("<Key>", self._on_text_key),
            ("<Return>", self._on_enter_key),
            ("<KP_Enter>", self._on_enter_key),
            ("<BackSpace>", self._on_backspace_key),
            ("<Escape>", self._on_escape_key),
        ]
        for sequence, handler in bindings:
            funcid = root.bind(sequence, handler, add="+")
            if funcid:
                self._binding_ids.append((sequence, funcid))
        self._shortcuts_registered = True

    def _unregister_shortcuts(self) -> None:
        if not self._shortcuts_registered or not self._binding_root:
            return
        for sequence, funcid in self._binding_ids:
            self._binding_root.unbind(sequence, funcid)
        self._binding_ids.clear()
        self._binding_root = None
        self._shortcuts_registered = False

    def destroy(self) -> None:
        self._unregister_shortcuts()
        super().destroy()

    def _on_text_key(self, event: tk.Event) -> Optional[str]:
        if getattr(self.controller, "active_frame_name", None) != "CalculatorFrame":
            return None
        char = event.char
        if not char or not char.isprintable():
            return None
        if char.isdigit() or char in OPERATORS or char in {"(", ")", "."}:
            if self._handle_token(char):
                return "break"
        self._flash_widget()
        return "break"

    def _on_enter_key(self, event: tk.Event) -> str:
        if getattr(self.controller, "active_frame_name", None) == "CalculatorFrame":
            self._evaluate()
        return "break"

    def _on_backspace_key(self, event: tk.Event) -> str:
        if getattr(self.controller, "active_frame_name", None) == "CalculatorFrame":
            self._backspace()
        return "break"

    def _on_escape_key(self, event: tk.Event) -> str:
        if getattr(self.controller, "active_frame_name", None) == "CalculatorFrame":
            self._go_to_menu()
        return "break"

    def _on_button_press(self, symbol: str, widget: Optional[tk.Widget] = None) -> None:
        if symbol == "C":
            self._clear()
            return
        if symbol == "←":
            self._backspace()
            return
        if symbol == "=":
            self._evaluate()
            return

        token = INPUT_MAP.get(symbol, symbol)
        if not self._handle_token(token):
            self._flash_widget(widget)

    def _handle_token(self, token: str) -> bool:
        if self.error_active:
            self._clear_expression_only()
            self._show_intro()

        expr = self.expression
        start_new_number = self.just_evaluated and token not in OPERATORS and token != ")"
        working_expr = "" if start_new_number else expr
        if start_new_number:
            self._show_intro()

        if token.isdigit():
            self.expression = working_expr + token
            self.just_evaluated = False
            self.message_var.set("")
            self.error_active = False
            self._update_display()
            self._update_error_state()
            return True

        if token == ".":
            if working_expr and working_expr[-1] == ")":
                return False
            segment = self._current_number_segment(working_expr)
            if "." in segment:
                return False
            if not segment:
                working_expr += "0"
            self.expression = working_expr + "."
            self.just_evaluated = False
            self.message_var.set("")
            self.error_active = False
            self._update_display()
            self._update_error_state()
            return True

        if token == "(":
            prev = working_expr[-1] if working_expr else ""
            if not working_expr or prev in OPERATORS or prev == "(":
                self.expression = working_expr + "("
                self.just_evaluated = False
                self.message_var.set("")
                self.error_active = False
                self._update_display()
                self._update_error_state()
                return True
            return False

        if token == ")":
            if self._paren_balance() <= 0 or not expr:
                return False
            prev = expr[-1]
            if prev in OPERATORS or prev in {"(", "."}:
                return False
            self.expression = expr + ")"
            self.just_evaluated = False
            self.message_var.set("")
            self.error_active = False
            self._update_display()
            self._update_error_state()
            return True

        if token in OPERATORS:
            prev = working_expr[-1] if working_expr else ""
            if not working_expr:
                if token == "-":
                    self.expression = "-"
                    self.just_evaluated = False
                    self.message_var.set("")
                    self.error_active = False
                    self._update_display()
                    self._update_error_state()
                    return True
                return False
            if prev == "(":
                if token == "-":
                    self.expression = working_expr + "-"
                    self.just_evaluated = False
                    self.message_var.set("")
                    self.error_active = False
                    self._update_display()
                    self._update_error_state()
                    return True
                return False
            if prev == ".":
                return False
            if prev in OPERATORS:
                self.expression = working_expr[:-1] + token
            else:
                self.expression = working_expr + token
            self.just_evaluated = False
            self.message_var.set("")
            self.error_active = False
            self._update_display()
            self._update_error_state()
            return True

        return False

    def _clear(self) -> None:
        self.expression = ""
        self.just_evaluated = False
        self.message_var.set("")
        self.error_active = False
        self._update_display()
        self._update_error_state()
        self._show_intro()

    def _clear_expression_only(self) -> None:
        self.expression = ""
        self.just_evaluated = False
        self.message_var.set("")
        self.error_active = False
        self._update_display()
        self._update_error_state()
        self._show_intro()

    def _backspace(self) -> None:
        if self.error_active:
            self._clear_expression_only()
            self._show_intro()
            return
        if not self.expression:
            self._flash_widget()
            return
        self.expression = self.expression[:-1]
        self.just_evaluated = False
        if not self.expression:
            self._show_intro()
        self._update_display()
        self._update_error_state()

    def _evaluate(self) -> None:
        if self.error_active:
            self._clear_expression_only()
            self._show_intro()
        if not self.expression:
            return
        try:
            result = safe_eval_expr(self.expression)
        except ZeroDivisionError:
            self._set_error("División por cero")
            return
        except ValueError as exc:
            self._set_error(str(exc))
            return
        except Exception:
            self._set_error("Expresión inválida")
            return

        result_text = format_number(result)
        self.just_evaluated = True
        self.error_active = False
        self.message_var.set("")
        self._update_error_state()

        self.expression = str(result)
        self.display_var.set(result_text)
        success_copy = f"{CALCULATOR_COPY['eval'].format(res=result_text)}\n{CALCULATOR_COPY['ready']}"
        self.borre_panel.set_dialog(success_copy, mood="good")

    def _set_error(self, message: str) -> None:
        self.error_active = True
        self.message_var.set(message)
        self._update_error_state()
        self.borre_panel.set_dialog(CALCULATOR_COPY["error"], mood="warn")

    def _update_display(self) -> None:
        if not self.expression:
            self.display_var.set("0")
            return
        display = self.expression
        for raw, pretty in DISPLAY_MAP.items():
            display = display.replace(raw, pretty)
        self.display_var.set(display)

    def _update_error_state(self) -> None:
        if self.error_active:
            self.display_label.configure(
                bg=self.theme["accent"],
                fg=self.theme["accent_on"],
            )
        else:
            self.display_label.configure(
                bg=self.theme["surface"],
                fg=self.theme["text"],
            )

    def _current_number_segment(self, expr: Optional[str] = None) -> str:
        expr = expr if expr is not None else self.expression
        if not expr:
            return ""
        idx = len(expr) - 1
        while idx >= 0 and expr[idx] not in OPERATORS + "()":
            idx -= 1
        return expr[idx + 1 :]

    def _paren_balance(self) -> int:
        return self.expression.count("(") - self.expression.count(")")

    def _flash_widget(self, widget: Optional[tk.Widget] = None) -> None:
        target = widget or self.display_label
        if target is self.display_label and self.error_active:
            return
        original_bg = target.cget("bg")
        original_fg = target.cget("fg")
        target.configure(bg=self.theme["accent"], fg=self.theme["accent_on"])
        target.after(120, lambda: target.configure(bg=original_bg, fg=original_fg))

    def _go_to_menu(self) -> None:
        self.controller.show_frame("MenuFrame")
        self._show_intro()

    def _show_intro(self) -> None:
        self.borre_panel.set_dialog(CALCULATOR_COPY["intro"], mood="neutral")


__all__ = ["CalculatorFrame"]

