import tkinter as tk
from typing import Any, Dict, Optional, Tuple

from core.sorting import next_step
from core.state import GameState, reset_state
from core.strings import SELECTION_SORT_COPY, BORRE_STATE_HINT, DIALOGS
from core.palette import HIGH_CONTRAST_THEME, NORMAL_CONTRAST_THEME, PADDING_MD, PADDING_SM
from ui.widgets import BorrePanel


class OrderBorreFrame(tk.Frame):
    CANVAS_WIDTH = 520
    CANVAS_HEIGHT = 360
    SLOT_PADDING = 24
    SLOT_GAP = 12
    SIDEBAR_W = 340
    SIDEBAR_IMAGE_MIN = 280

    THEMES = {
        "normal": {
            "panel_bg": "#ffffff",
            "content_bg": "#ffffff",
            "canvas_bg": "#f1f3f9",
            "text": "#101828",
            "bar_fill": "#7aa5ff",
            "bar_outline": "#1f3763",
            "bar_compare_fill": "#5ed3f3",
            "bar_min_fill": "#ffce6b",
            "bar_text": "#0f1d33",
            "selected_outline": "#ff7a45",
            "slot_outline": "#b6bbc7",
            "slot_active_outline": "#4359d8",
        "slot_completed_outline": "#9ca3b5",
        "button_bg": "#ffffff",
        "button_fg": "#101828",
        "button_accent": "#dce4ff",
        "select_bg": NORMAL_CONTRAST_THEME["select_bg"],
        "select_fg": NORMAL_CONTRAST_THEME["select_fg"],
        "select_border": NORMAL_CONTRAST_THEME["select_border"],
    },
    "high": {
        "panel_bg": "#0f172a",
        "content_bg": "#0f172a",
        "canvas_bg": "#111827",
            "text": "#f8fafc",
            "bar_fill": "#38bdf8",
            "bar_outline": "#e2e8f0",
            "bar_compare_fill": "#22d3ee",
            "bar_min_fill": "#facc15",
            "bar_text": "#0f172a",
            "selected_outline": "#fb7185",
            "slot_outline": "#475569",
            "slot_active_outline": "#facc15",
        "slot_completed_outline": "#1e293b",
        "button_bg": "#1f2937",
        "button_fg": "#f8fafc",
        "button_accent": "#334155",
        "select_bg": HIGH_CONTRAST_THEME["select_bg"],
        "select_fg": HIGH_CONTRAST_THEME["select_fg"],
        "select_border": HIGH_CONTRAST_THEME["select_border"],
    },
}

    FONT_VARIANTS = {
        "s": {
            "title": ("Arial", 16, "bold"),
            "counter": ("Arial", 9),
            "button": ("Arial", 10),
            "token": ("Arial", 11, "bold"),
        },
        "m": {
            "title": ("Arial", 18, "bold"),
            "counter": ("Arial", 10),
            "button": ("Arial", 11),
            "token": ("Arial", 12, "bold"),
        },
        "l": {
            "title": ("Arial", 20, "bold"),
            "counter": ("Arial", 12),
            "button": ("Arial", 13),
            "token": ("Arial", 14, "bold"),
        },
    }

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        self.slot_count = 6
        self.contrast_mode = "normal"
        self.font_variant = "m"
        self.theme = self.THEMES[self.contrast_mode]
        self.current_fonts = self.FONT_VARIANTS[self.font_variant]

        self.state: GameState = reset_state(num_items=self.slot_count)
        self.state.font_scale = False
        self.state.high_contrast = False
        self.selected_token: Optional[int] = None
        self.current_compare: Optional[int] = None
        self._ending_stage = 0
        self._shortcuts_registered = False
        self._shortcut_sequences = ("<Alt-m>", "<Alt-M>")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        self.sidebar = tk.Frame(self, width=self.SIDEBAR_W, padx=PADDING_MD, pady=PADDING_MD)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_columnconfigure(0, weight=1)
        self.sidebar.grid_rowconfigure(0, weight=0)
        self.sidebar.grid_rowconfigure(1, weight=1)
        self.sidebar.grid_propagate(False)

        self.borre_panel = BorrePanel(self.sidebar, width=self.SIDEBAR_W)
        self.borre_panel.grid(row=0, column=0, sticky="nsew", rowspan=2)
        if hasattr(self.borre_panel, "canvas"):
            self.borre_panel.canvas.configure(height=self.SIDEBAR_IMAGE_MIN)
        if hasattr(self.borre_panel, "bubble"):
            self.borre_panel.bubble.configure(
                wraplength=self.SIDEBAR_W - 24,
                justify="left",
                anchor="nw",
                padx=12,
                pady=8,
            )
        if hasattr(self.borre_panel, "dialog_frame"):
            self.borre_panel.dialog_frame.grid_columnconfigure(0, weight=1)
            self.borre_panel.dialog_frame.grid_rowconfigure(1, weight=1)

        self.main_area = tk.Frame(self, padx=28, pady=28)
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(0, weight=0)
        self.main_area.grid_rowconfigure(1, weight=1)
        self.main_area.grid_rowconfigure(2, weight=0)

        self.metrics_bar = tk.Frame(self.main_area)
        self.metrics_bar.grid(row=0, column=0, sticky="ew", pady=(0, PADDING_MD))
        self.metrics_bar.grid_columnconfigure(0, weight=0)
        self.metrics_bar.grid_columnconfigure(1, weight=1)
        self.metrics_bar.grid_columnconfigure(2, weight=0)

        self.nav_button = tk.Button(
            self.metrics_bar,
            text="← Menú principal",
            command=self._go_to_menu,
        )
        self.nav_button.grid(row=0, column=0, padx=(0, PADDING_MD))

        self.title_label = tk.Label(self.metrics_bar, text="Ayuda a ordenar a Borre", font=("Arial", 18, "bold"))
        self.title_label.grid(row=0, column=1, sticky="w")

        self.counters_frame = tk.Frame(self.metrics_bar)
        self.counters_frame.grid(row=0, column=2, sticky="e")

        self.comparisons_var = tk.StringVar()
        self.swaps_var = tk.StringVar()
        self.steps_var = tk.StringVar()

        self.counter_labels = []
        for var in (self.comparisons_var, self.swaps_var, self.steps_var):
            label = tk.Label(self.counters_frame, textvariable=var, font=("Arial", 10))
            label.pack(side="left", padx=(0, PADDING_SM))
            self.counter_labels.append(label)

        self.canvas_frame = tk.Frame(self.main_area)
        self.canvas_frame.grid(row=1, column=0, sticky="nsew")
        self.canvas_frame.grid_rowconfigure(0, weight=1)
        self.canvas_frame.grid_columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            self.canvas_frame,
            width=self.CANVAS_WIDTH,
            height=self.CANVAS_HEIGHT,
            bg=self.theme["canvas_bg"],
            highlightthickness=0,
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", lambda event: self._schedule_canvas_refresh())

        self.toolbar = tk.Frame(self.main_area)
        self.toolbar.grid(row=2, column=0, sticky="ew", pady=(PADDING_MD, 0))
        self.toolbar.grid_columnconfigure(0, weight=1)
        self.toolbar.grid_columnconfigure(1, weight=0)

        self.control_buttons = []
        self.item_count_var = tk.IntVar(value=self.slot_count)
        self.item_buttons = []
        self.item_switch = tk.Frame(self.toolbar)
        self.item_switch.grid(row=0, column=0, sticky="w")
        self.item_label = tk.Label(self.item_switch, text="Fichas para el reinicio:")
        self.item_label.pack(side="left", padx=(0, 8))
        for label, value in (("6 fichas", 6), ("8 fichas", 8)):
            btn = tk.Radiobutton(
                self.item_switch,
                text=label,
                variable=self.item_count_var,
                value=value,
                command=self._on_item_count_change,
                indicatoron=False,
                width=10,
                highlightthickness=2,
                takefocus=True,
            )
            btn.pack(side="left", padx=PADDING_SM)
            btn._base_text = label  # type: ignore[attr-defined]
            self.item_buttons.append(btn)

        self.buttons_frame = tk.Frame(self.toolbar)
        self.buttons_frame.grid(row=0, column=1, sticky="e")

        self.next_button = tk.Button(self.buttons_frame, text="Siguiente paso", command=self._on_next_step)
        self.next_button.grid(row=0, column=0, padx=(0, PADDING_SM))
        self.control_buttons.append(self.next_button)
        self.reset_button = tk.Button(self.buttons_frame, text="Reiniciar", command=self._on_reset)
        self.reset_button.grid(row=0, column=1, padx=PADDING_SM)
        self.control_buttons.append(self.reset_button)
        self.hint_button = tk.Button(self.buttons_frame, text="Pista", command=self._on_hint)
        self.hint_button.grid(row=0, column=2, padx=(PADDING_SM, 0))
        self.control_buttons.append(self.hint_button)

        self._canvas_resize_job: Optional[str] = None
        self.slot_rects = []
        self.slot_positions = []
        self.base_line = 0.0
        self.max_bar_height = 0.0

        self._update_sidebar_layout()
        self._refresh_canvas_layout()
        self.apply_accessibility(self.contrast_mode, self.font_variant)
        self.borre_panel.set_dialog(DIALOGS["select"]["intro"])
        self.borre_panel.set_state("idle")
        self._update_counters()
        self._update_canvas_markers()
        self._register_shortcuts()

    def apply_accessibility(self, contrast: str, size: str) -> None:
        """Receive accessibility preferences from the app root."""
        self.contrast_mode = contrast if contrast in self.THEMES else "normal"
        self.font_variant = size if size in self.FONT_VARIANTS else "m"
        self.theme = self.THEMES[self.contrast_mode]
        self.current_fonts = self.FONT_VARIANTS[self.font_variant]

        self.state.high_contrast = self.contrast_mode == "high"
        self.state.font_scale = self.font_variant == "l"

        self._apply_theme()
        self._apply_fonts()
        self._update_item_button_styles()
        self._update_sidebar_layout()
        self._refresh_canvas_layout()

    def _apply_theme(self) -> None:
        palette = self.theme

        self.configure(bg=palette["panel_bg"])
        self.sidebar.configure(bg=palette["panel_bg"])
        self.main_area.configure(bg=palette["content_bg"])
        self.metrics_bar.configure(bg=palette["content_bg"])
        self.counters_frame.configure(bg=palette["content_bg"])
        self.canvas_frame.configure(bg=palette["content_bg"])
        self.toolbar.configure(bg=palette["content_bg"])
        self.buttons_frame.configure(bg=palette["content_bg"])
        self.item_switch.configure(bg=palette["content_bg"])

        self.title_label.configure(bg=palette["content_bg"], fg=palette["text"])
        self.item_label.configure(bg=palette["content_bg"], fg=palette["text"])
        for label in self.counter_labels:
            label.configure(bg=palette["content_bg"], fg=palette["text"])

        self.canvas.configure(bg=palette["canvas_bg"])

        for btn in self.control_buttons:
            btn.configure(
                bg=palette["button_bg"],
                fg=palette["button_fg"],
                activebackground=palette["button_bg"],
                activeforeground=palette["button_fg"],
            )

        border_token = NORMAL_CONTRAST_THEME["border"] if self.contrast_mode == "normal" else HIGH_CONTRAST_THEME["border"]
        focus_token = NORMAL_CONTRAST_THEME["accent"] if self.contrast_mode == "normal" else HIGH_CONTRAST_THEME["accent"]

        self.nav_button.configure(
            bg=palette["button_bg"],
            fg=palette["button_fg"],
            activebackground=palette["button_bg"],
            activeforeground=palette["button_fg"],
            highlightthickness=2,
            highlightbackground=border_token,
            highlightcolor=focus_token,
            borderwidth=0,
            relief="flat",
            cursor="hand2",
            takefocus=True,
            padx=PADDING_SM,
            pady=PADDING_SM // 2,
        )

        for btn in self.item_buttons:
            btn.configure(
                bg=palette["button_bg"],
                fg=palette["button_fg"],
                activebackground=palette["button_bg"],
                activeforeground=palette["button_fg"],
                selectcolor=palette["button_accent"],
            )

        self._update_item_button_styles()

        self.borre_panel.apply_preferences(
            high_contrast=self.contrast_mode == "high",
            font_variant=self.font_variant,
        )
    def _apply_fonts(self) -> None:
        fonts = self.current_fonts
        self.title_label.configure(font=fonts["title"])
        self.item_label.configure(font=fonts["counter"])
        for label in self.counter_labels:
            label.configure(font=fonts["counter"])
        for btn in self.control_buttons:
            btn.configure(font=fonts["button"])
        self.nav_button.configure(font=fonts["button"])
        for btn in self.item_buttons:
            btn.configure(font=fonts["button"])

    def _update_item_button_styles(self) -> None:
        palette = self.theme
        selected = self.item_count_var.get()
        select_bg = palette.get("select_bg", palette["button_bg"])
        select_fg = palette.get("select_fg", palette["button_fg"])
        select_border = palette.get("select_border", palette["slot_active_outline"])
        default_bg = palette["button_bg"]
        default_fg = palette["button_fg"]
        default_border = palette.get("slot_outline", palette["border"] if "border" in palette else select_border)
        focus_border = palette.get("slot_active_outline", select_border)

        for btn in self.item_buttons:
            value_raw = btn.cget("value")
            try:
                value = int(value_raw)
            except (TypeError, ValueError):
                value = value_raw
            base_text = getattr(btn, "_base_text", str(value))
            is_selected = value == selected
            text = f"• {base_text}" if is_selected else base_text

            btn.configure(
                text=text,
                bg=select_bg if is_selected else default_bg,
                fg=select_fg if is_selected else default_fg,
                activebackground=select_bg if is_selected else default_bg,
                activeforeground=select_fg if is_selected else default_fg,
                selectcolor=select_bg if is_selected else default_bg,
                highlightbackground=select_border if is_selected else default_border,
                highlightcolor=focus_border,
                highlightthickness=2,
                borderwidth=0,
                relief="flat",
                underline=0 if is_selected else -1,
            )

    def _update_sidebar_layout(self) -> None:
        self.sidebar.configure(width=self.SIDEBAR_W)
        self.sidebar.grid_propagate(False)
        if hasattr(self.borre_panel, "canvas"):
            self.borre_panel.canvas.configure(height=self.SIDEBAR_IMAGE_MIN)
        if hasattr(self.borre_panel, "bubble"):
            self.borre_panel.bubble.configure(
                wraplength=self.SIDEBAR_W - 24,
                justify="left",
                anchor="nw",
                padx=12,
                pady=8,
            )
        if hasattr(self.borre_panel, "dialog_frame"):
            self.borre_panel.dialog_frame.grid_columnconfigure(0, weight=1)
            self.borre_panel.dialog_frame.grid_rowconfigure(1, weight=1)

    def _layout_params(self, count: int) -> Tuple[int, int, int, int]:
        width = max(int(self.canvas.winfo_width()), self.CANVAS_WIDTH)
        height = max(int(self.canvas.winfo_height()), self.CANVAS_HEIGHT)
        margin = max(32, int(width * 0.05))
        gap = max(8, int(width * 0.02))
        usable = width - 2 * margin - (count - 1) * gap
        if usable <= 0:
            bar_width = 16
        else:
            bar_width = max(16, usable // count)
        total_width = bar_width * count + gap * (count - 1)
        if total_width < width:
            margin = max(16, (width - total_width) // 2)
        top_margin = max(24, int(height * 0.12))
        return margin, int(bar_width), int(gap), top_margin

    def _schedule_canvas_refresh(self) -> None:
        if self._canvas_resize_job is not None:
            try:
                self.after_cancel(self._canvas_resize_job)
            except tk.TclError:
                pass
        self._canvas_resize_job = self.after(80, self._refresh_canvas_layout)

    def _refresh_canvas_layout(self) -> None:
        self._draw_slots()
        self._redraw_tokens()
        self._update_canvas_markers()
        self._canvas_resize_job = None
    def _register_shortcuts(self) -> None:
        if self._shortcuts_registered:
            return
        for seq in self._shortcut_sequences:
            self.bind_all(seq, self._on_alt_menu, add="+")
        self._shortcuts_registered = True

    def _unregister_shortcuts(self) -> None:
        if not self._shortcuts_registered:
            return
        for seq in self._shortcut_sequences:
            self.unbind_all(seq)
        self._shortcuts_registered = False

    def _on_alt_menu(self, event: tk.Event) -> str:
        self._go_to_menu(event)
        return "break"

    def _go_to_menu(self, event: Optional[tk.Event] = None) -> Optional[str]:
        self.controller.show_frame("MenuFrame")
        if event is not None:
            return "break"
        return None

    def destroy(self) -> None:
        self._unregister_shortcuts()
        super().destroy()

    def _on_next_step(self) -> None:
        if self.state.mode == "finished":
            if self._ending_stage == 1:
                self.borre_panel.set_dialog(DIALOGS["select"]["finished_m2"])
                self.borre_panel.set_state("celebrate")
                self._ending_stage = 2
                return
            if self._ending_stage >= 2:
                return

        self.borre_panel.set_state("think")
        result = next_step(self.state)
        self._handle_step_result(result)

    def _on_reset(self) -> None:
        self.slot_count = self.item_count_var.get()
        self.state = reset_state(
            num_items=self.slot_count,
            font_scale=self.font_variant == "l",
            high_contrast=self.contrast_mode == "high",
        )
        self.selected_token = None
        self.current_compare = None
        self._ending_stage = 0
        self._update_sidebar_layout()
        self._refresh_canvas_layout()
        self._update_counters()
        self.borre_panel.set_dialog(DIALOGS["select"]["intro"])
        self.borre_panel.set_state("idle")

    def _on_hint(self) -> None:
        if self.state.mode == "finished":
            self.borre_panel.set_dialog(SELECTION_SORT_COPY["closing"], mood="good")
            self.borre_panel.set_state("celebrate")
            return
        if 0 <= self.state.min_index < len(self.state.items):
            value = self.state.items[self.state.min_index]
            hint = f"{SELECTION_SORT_COPY['hint']} Valor {value} para i={self.state.i}."
            message = f"{BORRE_STATE_HINT}\n{hint}"
            self.borre_panel.set_dialog(message, mood="warn")
            self.borre_panel.set_state("speak")
        else:
            self.borre_panel.set_dialog(SELECTION_SORT_COPY["instruction"], mood="neutral")
            self.borre_panel.set_state("speak")

    def _on_item_count_change(self) -> None:
        count = self.item_count_var.get()
        self._update_item_button_styles()
        self.borre_panel.set_dialog(f"Usaremos {count} fichas al reiniciar.", mood="neutral")
        self.borre_panel.set_state("speak")

    def _handle_step_result(self, result: Dict[str, Any]) -> None:
        step_type = result.get("type")
        dialogs = DIALOGS["select"]
        message: Optional[str] = None
        state_name: Optional[str] = None

        if step_type == "setup":
            self.current_compare = result.get("j")
            message = dialogs["intro"]
            state_name = "speak"
        elif step_type == "compare":
            self.current_compare = result.get("j")
            compare_index = result.get("j")
            min_index = result.get("min_index")
            if (
                isinstance(compare_index, int)
                and isinstance(min_index, int)
                and compare_index == min_index
            ):
                message = dialogs["compare_take"]
            else:
                message = dialogs["compare_keep"]
            state_name = "think"
        elif step_type == "swap":
            self.current_compare = None
            self.selected_token = None
            message = dialogs["place_min"]
            state_name = "happy"
        elif step_type == "advance":
            self.current_compare = None
            self.selected_token = None
            message = dialogs["place_min"]
            state_name = "happy"
        elif step_type == "finished":
            self.current_compare = None
            self.selected_token = None
        else:
            self.current_compare = None

        if result.get("finished") and self._ending_stage == 0:
            message = dialogs["finished_m1"]
            state_name = "happy"
            self._ending_stage = 1

        if message is not None:
            self.borre_panel.set_dialog(message)
        if state_name:
            self.borre_panel.set_state(state_name)
        elif message is None and step_type not in ("compare", "swap", "advance", "setup", "finished"):
            self.borre_panel.set_state("speak")

        if step_type in ("swap", "advance") and not result.get("finished"):
            self.current_compare = None

        self._redraw_tokens()
        self._update_counters()
        self._update_canvas_markers()

    def _draw_slots(self) -> None:
        count = max(1, self.slot_count)
        margin, bar_width, gap, top_margin = self._layout_params(count)
        width = max(int(self.canvas.winfo_width()), self.CANVAS_WIDTH)
        height = max(int(self.canvas.winfo_height()), self.CANVAS_HEIGHT)

        baseline = height - max(32, int(height * 0.08))
        max_bar_height = max(60, baseline - top_margin)

        self.base_line = float(baseline)
        self.max_bar_height = float(max_bar_height)
        self.slot_rects.clear()
        self.slot_positions.clear()
        self.canvas.delete("slot")

        x = float(margin)
        for idx in range(count):
            x1 = x + bar_width
            rect_id = self.canvas.create_rectangle(
                x,
                baseline - max_bar_height,
                x1,
                baseline,
                outline=self.theme["slot_outline"],
                width=2,
                dash=(3, 4),
                tags=("slot", f"slot-{idx}"),
            )
            self.slot_rects.append(rect_id)
            self.slot_positions.append((x, x1))
            x += bar_width + gap

        self.canvas.tag_bind("slot", "<Button-1>", self._on_slot_click)

    def _redraw_tokens(self) -> None:
        self.canvas.delete("token")
        items = self.state.items
        if not items or not self.slot_positions:
            return

        max_value = max(items) or 1
        fonts = self.current_fonts

        for idx, value in enumerate(items):
            if idx >= len(self.slot_positions):
                break
            x0, x1 = self.slot_positions[idx]
            bar_width = x1 - x0
            height = (value / max_value) * self.max_bar_height if self.max_bar_height else 0
            height = max(24, height)
            y1 = self.base_line
            y0 = y1 - height

            self.canvas.create_rectangle(
                x0 + 6,
                y0,
                x1 - 6,
                y1,
                fill=self.theme["bar_fill"],
                outline=self.theme["bar_outline"],
                width=2,
                tags=("token", f"token-{idx}", f"rect-{idx}"),
            )
            self.canvas.create_text(
                x0 + bar_width / 2,
                y0 + height / 2,
                text=str(value),
                font=fonts["token"],
                fill=self.theme["bar_text"],
                tags=("token", f"token-{idx}", f"label-{idx}"),
            )

        self.canvas.tag_bind("token", "<Button-1>", self._on_token_click)
    def _update_counters(self) -> None:
        self.comparisons_var.set(f"Comparaciones: {self.state.comparisons}")
        self.swaps_var.set(f"Intercambios: {self.state.swaps}")
        self.steps_var.set(f"Paso: {self.state.step_count}")

    def _update_canvas_markers(self) -> None:
        items = self.state.items
        palette = self.theme

        for idx in range(len(items)):
            fill = palette["bar_fill"]
            outline = palette["bar_outline"]
            if idx == self.state.min_index and self.state.mode != "finished":
                fill = palette["bar_min_fill"]
            if idx == self.current_compare:
                fill = palette["bar_compare_fill"]
            self.canvas.itemconfigure(f"rect-{idx}", fill=fill, outline=outline, width=2)
            self.canvas.itemconfigure(f"label-{idx}", fill=palette["bar_text"])

        if self.selected_token is not None and self.selected_token < len(items):
            self.canvas.itemconfigure(
                f"rect-{self.selected_token}",
                outline=palette["selected_outline"],
                width=3,
            )

        for idx, rect_id in enumerate(self.slot_rects):
            outline = palette["slot_outline"]
            width = 2
            if self.state.mode != "finished" and idx == self.state.i:
                outline = palette["slot_active_outline"]
                width = 3
            elif idx < self.state.i:
                outline = palette["slot_completed_outline"]
            self.canvas.itemconfigure(rect_id, outline=outline, width=width)

    def _on_token_click(self, event: tk.Event) -> None:
        idx = self._extract_index_from_event(event, prefix="token-")
        if idx is None or idx >= len(self.state.items):
            return
        self.selected_token = idx
        value = self.state.items[idx]
        self.borre_panel.set_dialog(f"Ficha {value} seleccionada.", mood="neutral")
        self.borre_panel.set_state("speak")
        self._update_canvas_markers()

    def _on_slot_click(self, event: tk.Event) -> None:
        idx = self._extract_index_from_event(event, prefix="slot-")
        if idx is None:
            return
        self._handle_slot_tap(idx)

    def _handle_slot_tap(self, slot_index: int) -> None:
        if self.state.mode == "finished":
            self.borre_panel.set_dialog(SELECTION_SORT_COPY["closing"], mood="good")
            self.borre_panel.set_state("celebrate")
            return
        if self.selected_token is None:
            self.borre_panel.set_dialog(SELECTION_SORT_COPY["instruction"], mood="warn")
            self.borre_panel.set_state("oops")
            return
        if slot_index != self.state.i:
            self.borre_panel.set_dialog(SELECTION_SORT_COPY["instruction"], mood="warn")
            self.borre_panel.set_state("oops")
            return
        if self.state.j < len(self.state.items):
            self.borre_panel.set_dialog(SELECTION_SORT_COPY["instruction"], mood="warn")
            self.borre_panel.set_state("oops")
            return
        if self.selected_token != self.state.min_index:
            value = self.state.items[self.state.min_index]
            self.borre_panel.set_dialog(
                f"{SELECTION_SORT_COPY['hint']} Valor {value} para i={self.state.i}.",
                mood="warn",
            )
            self.borre_panel.set_state("speak")
            return

        result = next_step(self.state)
        self._handle_step_result(result)

    @staticmethod
    def _extract_index_from_event(event: tk.Event, prefix: str) -> Optional[int]:
        current = event.widget.find_withtag("current")
        if not current:
            return None
        tags = event.widget.gettags(current[0])
        for tag in tags:
            if tag.startswith(prefix):
                try:
                    return int(tag[len(prefix):])
                except ValueError:
                    return None
        return None


__all__ = ["OrderBorreFrame"]
