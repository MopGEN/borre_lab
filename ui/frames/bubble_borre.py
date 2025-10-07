import tkinter as tk
from typing import Dict, List, Optional, Set, Tuple

from core.palette import (
    HIGH_CONTRAST_THEME,
    NORMAL_CONTRAST_THEME,
    PADDING_LG,
    PADDING_MD,
    PADDING_SM,
    TYPOGRAPHY_SCALE,
)
from core.sorting import next_step_bubble
from core.state import BubbleState, reset_state_bubble
from core.strings import BUBBLE_SORT_COPY
from ui.widgets import BorrePanel


class BubbleBorreFrame(tk.Frame):
    """Visual bubble sort walkthrough with accessible controls."""

    CANVAS_WIDTH = 540
    CANVAS_HEIGHT = 320
    CANVAS_PADDING = 36
    BAR_GAP = 18
    SIDEBAR_W = 340
    SIDEBAR_IMAGE_MIN = 280

    THEMES: Dict[str, Dict[str, str]] = {
        "normal": {
            "background": NORMAL_CONTRAST_THEME["background"],
            "surface": NORMAL_CONTRAST_THEME["surface"],
            "text": NORMAL_CONTRAST_THEME["text_primary"],
            "text_muted": NORMAL_CONTRAST_THEME["text_secondary"],
            "border": NORMAL_CONTRAST_THEME["border"],
            "accent": NORMAL_CONTRAST_THEME["accent"],
            "accent_on": NORMAL_CONTRAST_THEME["accent_on"],
            "bar_fill": "#6CA0FF",
            "bar_compare": "#5ED3F3",
            "bar_swap": "#FF7A45",
            "bar_pass": "#E0E7FF",
            "bar_outline": "#23395B",
            "bar_pass_outline": "#94A3B8",
            "canvas_outline": "#D0D7E2",
            "select_bg": NORMAL_CONTRAST_THEME["select_bg"],
            "select_fg": NORMAL_CONTRAST_THEME["select_fg"],
            "select_border": NORMAL_CONTRAST_THEME["select_border"],
        },
        "high": {
            "background": HIGH_CONTRAST_THEME["background"],
            "surface": HIGH_CONTRAST_THEME["surface"],
            "text": HIGH_CONTRAST_THEME["text_primary"],
            "text_muted": HIGH_CONTRAST_THEME["text_secondary"],
            "border": HIGH_CONTRAST_THEME["border"],
            "accent": HIGH_CONTRAST_THEME["accent"],
            "accent_on": HIGH_CONTRAST_THEME["accent_on"],
            "bar_fill": "#0891B2",
            "bar_compare": "#FACC15",
            "bar_swap": "#F97316",
            "bar_pass": "#1E293B",
            "bar_outline": "#E2E8F0",
            "bar_pass_outline": "#FACC15",
            "canvas_outline": "#F2F4F8",
            "select_bg": HIGH_CONTRAST_THEME["select_bg"],
            "select_fg": HIGH_CONTRAST_THEME["select_fg"],
            "select_border": HIGH_CONTRAST_THEME["select_border"],
        },
    }

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        self.contrast_mode = "normal"
        self.font_variant = "m"
        self.theme = self.THEMES[self.contrast_mode]
        self.fonts: Dict[str, Tuple[str, int, str]] = {}

        self.num_items_var = tk.IntVar(value=6)
        self.state: BubbleState = reset_state_bubble(num_items=self.num_items_var.get())
        self._last_event: Optional[Dict[str, object]] = None

        self._shortcut_sequences = ("<Alt-m>", "<Alt-M>")
        self._shortcut_bindings: List[Tuple[str, str]] = []
        self._binding_root: Optional[tk.Misc] = None
        self._shortcuts_registered = False

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        self.sidebar = tk.Frame(self, width=self.SIDEBAR_W, padx=PADDING_LG, pady=PADDING_LG)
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

        self.main_area = tk.Frame(self, padx=PADDING_LG, pady=PADDING_LG)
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
            takefocus=True,
        )
        self.nav_button.grid(row=0, column=0, padx=(0, PADDING_SM))

        self.title_label = tk.Label(self.metrics_bar, text="Borre y la Burbuja")
        self.title_label.grid(row=0, column=1, sticky="w")

        self.counters_frame = tk.Frame(self.metrics_bar)
        self.counters_frame.grid(row=0, column=2, sticky="e")

        self.comparisons_var = tk.StringVar()
        self.swaps_var = tk.StringVar()
        self.pass_var = tk.StringVar()
        self.steps_var = tk.StringVar()

        self.counter_labels: List[tk.Label] = []
        for var in (self.comparisons_var, self.swaps_var, self.pass_var, self.steps_var):
            label = tk.Label(self.counters_frame, textvariable=var, anchor="e")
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
            highlightthickness=2,
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", lambda event: self._schedule_canvas_refresh())

        self.toolbar = tk.Frame(self.main_area)
        self.toolbar.grid(row=2, column=0, sticky="ew", pady=(PADDING_MD, 0))
        self.toolbar.grid_columnconfigure(0, weight=1)
        self.toolbar.grid_columnconfigure(1, weight=0)

        self.size_frame = tk.Frame(self.toolbar)
        self.size_frame.grid(row=0, column=0, sticky="w")

        self.size_label = tk.Label(self.size_frame, text="Fichas:")
        self.size_label.grid(row=0, column=0, sticky="w", padx=(0, PADDING_SM))

        self.size_buttons: List[tk.Radiobutton] = []
        for idx, count in enumerate((6, 8), start=1):
            btn = tk.Radiobutton(
                self.size_frame,
                text=str(count),
                value=count,
                variable=self.num_items_var,
                command=self._on_num_items_change,
                indicatoron=False,
                takefocus=True,
                highlightthickness=2,
            )
            btn.grid(row=0, column=idx, padx=(0, PADDING_SM), ipadx=12, ipady=6)
            self.size_buttons.append(btn)

        self.buttons_frame = tk.Frame(self.toolbar)
        self.buttons_frame.grid(row=0, column=1, sticky="e")

        self.step_button = tk.Button(
            self.buttons_frame,
            text="Siguiente paso",
            command=self._handle_step,
            takefocus=True,
            highlightthickness=2,
        )
        self.step_button.grid(row=0, column=0, padx=(0, PADDING_SM))

        self.reset_button = tk.Button(
            self.buttons_frame,
            text="Reiniciar",
            command=self._handle_reset,
            takefocus=True,
            highlightthickness=2,
        )
        self.reset_button.grid(row=0, column=1)

        self._canvas_resize_job: Optional[str] = None

        self._update_sidebar_layout()
        self.apply_accessibility(self.contrast_mode, self.font_variant)
        self._handle_reset()
        self.after(0, self._register_shortcuts)

    def apply_accessibility(self, contrast: str, size: str) -> None:
        mode = contrast if contrast in self.THEMES else "normal"
        size_key = (size or "m").lower()
        if size_key not in ("s", "m", "l"):
            size_key = "m"

        self.contrast_mode = mode
        self.font_variant = size_key
        self.theme = self.THEMES[self.contrast_mode]

        base_size = TYPOGRAPHY_SCALE[size_key.upper()]["font_size"]
        self.fonts = {
            "title": ("Arial", base_size + 6, "bold"),
            "counter": ("Arial", max(base_size - 4, 10)),
            "button": ("Arial", base_size + 1, "bold"),
            "token": ("Arial", base_size + 2, "bold"),
            "label": ("Arial", base_size, "normal"),
        }

        self.state.high_contrast = self.contrast_mode == "high"
        self.state.font_scale = self.font_variant == "l"

        self._apply_theme()
        self._apply_fonts()
        self._update_sidebar_layout()
        self._update_counters()
        self._refresh_canvas_layout()
        self.borre_panel.apply_preferences(
            high_contrast=self.contrast_mode == "high",
            font_variant=self.font_variant,
        )

    def _apply_theme(self) -> None:
        palette = self.theme

        self.configure(bg=palette["background"])
        self.sidebar.configure(bg=palette["background"])
        self.main_area.configure(bg=palette["background"])
        self.metrics_bar.configure(bg=palette["background"])
        self.counters_frame.configure(bg=palette["background"])
        self.canvas_frame.configure(bg=palette["background"])
        self.toolbar.configure(bg=palette["surface"])
        self.size_frame.configure(bg=palette["surface"])
        self.buttons_frame.configure(bg=palette["surface"])

        self.title_label.configure(bg=palette["background"], fg=palette["text"])
        self.size_label.configure(bg=palette["surface"], fg=palette["text"])
        for label in self.counter_labels:
            label.configure(bg=palette["background"], fg=palette["text_muted"])

        widgets = [self.nav_button, self.step_button, self.reset_button, *self.size_buttons]
        for btn in widgets:
            btn.configure(
                bg=palette["surface"],
                fg=palette["text"],
                activebackground=palette["surface"],
                activeforeground=palette["text"],
                highlightbackground=palette["border"],
                highlightcolor=palette["accent"],
                borderwidth=0,
                relief="flat",
                cursor="hand2",
            )

        self.canvas.configure(
            bg=palette["surface"],
            highlightbackground=palette["canvas_outline"],
            highlightcolor=palette["accent"],
        )

        self._update_size_buttons_style()
    def _apply_fonts(self) -> None:
        fonts = self.fonts

        self.title_label.configure(font=fonts["title"])
        self.nav_button.configure(font=fonts["button"])
        self.size_label.configure(font=fonts["label"])
        self.step_button.configure(font=fonts["button"])
        self.reset_button.configure(font=fonts["button"])
        for btn in self.size_buttons:
            btn.configure(font=fonts["button"])
        for label in self.counter_labels:
            label.configure(font=fonts["counter"])

    def _update_size_buttons_style(self) -> None:
        palette = self.theme
        selected = self.num_items_var.get()
        select_bg = palette.get("select_bg", palette["surface"])
        select_fg = palette.get("select_fg", palette["text"])
        select_border = palette.get("select_border", palette["accent"])
        default_bg = palette["surface"]
        default_fg = palette["text"]
        default_border = palette["border"]
        focus_border = palette["accent"]

        for btn in self.size_buttons:
            value_raw = btn.cget("value")
            try:
                value = int(value_raw)
            except (TypeError, ValueError):
                value = value_raw
            is_selected = value == selected
            label_text = f"• {value}" if is_selected else str(value)

            btn.configure(
                text=label_text,
                bg=select_bg if is_selected else default_bg,
                fg=select_fg if is_selected else default_fg,
                activebackground=select_bg if is_selected else default_bg,
                activeforeground=select_fg if is_selected else default_fg,
                selectcolor=select_bg if is_selected else default_bg,
                highlightthickness=2,
                highlightbackground=select_border if is_selected else default_border,
                highlightcolor=focus_border,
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

    def _layout_params(self, count: int) -> Tuple[int, int, int, int, int]:
        width = max(int(self.canvas.winfo_width()), self.CANVAS_WIDTH)
        height = max(int(self.canvas.winfo_height()), self.CANVAS_HEIGHT)
        margin = max(32, int(width * 0.05))
        gap = max(8, int(width * 0.02))
        usable = width - 2 * margin - (count - 1) * gap
        if usable <= 0:
            bar_width = 16
        else:
            bar_width = max(16, usable // max(count, 1))
        total_width = bar_width * count + gap * (count - 1)
        if total_width < width:
            margin = max(16, (width - total_width) // 2)
        top_margin = max(24, int(height * 0.12))
        baseline = height - max(32, int(height * 0.08))
        return margin, int(bar_width), int(gap), top_margin, baseline

    def _schedule_canvas_refresh(self) -> None:
        job = getattr(self, "_canvas_resize_job", None)
        if job is not None:
            try:
                self.after_cancel(job)
            except tk.TclError:
                pass
        self._canvas_resize_job = self.after(80, self._refresh_canvas_layout)

    def _refresh_canvas_layout(self) -> None:
        highlight = self._build_highlight(self._last_event)
        self._draw_items(highlight)
        self._canvas_resize_job = None
    def _handle_step(self) -> None:
        self.borre_panel.set_state("think")
        info = next_step_bubble(self.state)
        self._last_event = info
        self._update_counters()
        self._draw_items(self._build_highlight(info))
        self._update_dialog(info)
        self._update_buttons_state(info)

    def _show_intro(self, *, state: str = "speak") -> None:
        self.borre_panel.set_dialog(BUBBLE_SORT_COPY["bubble_intro"])
        if state:
            self.borre_panel.set_state(state)

    def _handle_reset(self) -> None:
        count = self.num_items_var.get()
        self.state = reset_state_bubble(
            num_items=count,
            font_scale=self.font_variant == "l",
            high_contrast=self.contrast_mode == "high",
        )
        self._last_event = None
        self.state.finished = False
        self.state.i = 0
        self.state.j = 0
        self._update_counters()
        self._refresh_canvas_layout()
        self._update_buttons_state()
        self._update_size_buttons_style()
        self.borre_panel.set_state("idle")
        self._show_intro(state="idle")

    def _on_num_items_change(self) -> None:
        self._handle_reset()

    def _update_counters(self) -> None:
        self.comparisons_var.set(f"Comparaciones: {self.state.comparisons}")
        self.swaps_var.set(f"Intercambios: {self.state.swaps}")
        self.pass_var.set(f"Pases: {self.state.pass_count}")
        self.steps_var.set(f"Pasos: {self.state.step_count}")

    def _build_highlight(self, info: Optional[Dict[str, object]] = None) -> Dict[str, Set[int]]:
        highlights: Dict[str, Set[int]] = {"compare": set(), "swap": set(), "pass": set()}
        total = len(self.state.items)
        if self.state.pass_count:
            highlights["pass"] = set(range(max(total - self.state.pass_count, 0), total))

        if not info:
            return highlights

        info_type = info.get("type")
        left = info.get("j")
        right = info.get("j_next")

        if info_type == "compare":
            if isinstance(left, int):
                highlights["compare"].add(left)
            if isinstance(right, int):
                highlights["compare"].add(right)
            if info.get("will_swap"):
                highlights["swap"].update(highlights["compare"])
        elif info_type == "swap":
            if isinstance(left, int):
                highlights["swap"].add(left)
            if isinstance(right, int):
                highlights["swap"].add(right)

        return highlights

    def _draw_items(self, highlight: Optional[Dict[str, Set[int]]] = None) -> None:
        highlight = highlight or {"compare": set(), "swap": set(), "pass": set()}
        compare_set = highlight.get("compare", set())
        swap_set = highlight.get("swap", set())
        pass_set = highlight.get("pass", set())

        items = self.state.items
        palette = self.theme

        self.canvas.delete("all")
        if not items:
            return

        total = len(items)
        max_value = max(items) or 1

        margin, bar_width, gap, top_margin, baseline = self._layout_params(total)
        usable_height = max(60, baseline - top_margin)

        x = float(margin)
        for idx, value in enumerate(items):
            height = max(24, (value / max_value) * usable_height)
            y0 = baseline - height
            y1 = baseline

            fill = palette["bar_fill"]
            outline = palette["bar_outline"]

            if idx in pass_set:
                fill = palette["bar_pass"]
                outline = palette["bar_pass_outline"]
            if idx in compare_set:
                fill = palette["bar_compare"]
                outline = palette["accent"]
            if idx in swap_set:
                fill = palette["bar_swap"]
                outline = palette["accent"]

            self.canvas.create_rectangle(
                x,
                y0,
                x + bar_width,
                y1,
                fill=fill,
                outline=outline,
                width=3 if idx in (compare_set | swap_set) else 2,
            )
            self.canvas.create_text(
                x + bar_width / 2,
                y0 - 12,
                text=str(value),
                font=self.fonts["token"],
                fill=palette["text"],
            )

            x += bar_width + gap
    def _update_dialog(self, info: Optional[Dict[str, object]] = None) -> None:
        if not info:
            self._show_intro()
            return

        info_type = info.get("type")
        if info_type == "finished" or info.get("finished"):
            message = BUBBLE_SORT_COPY["bubble_finish"]
            hint = BUBBLE_SORT_COPY.get("bubble_hint")
            if hint:
                message = f"{message}\n{hint}"
            self.borre_panel.set_dialog(message, mood="good")
            self.borre_panel.set_state("celebrate")
            return

        messages: List[str] = []
        mood: Optional[str] = None

        if info_type == "swap":
            messages.append(BUBBLE_SORT_COPY["bubble_swap"])
            mood = "good"
            self.borre_panel.set_state("happy")
        elif info_type == "compare":
            items = self.state.items
            left_index = info.get("j")
            right_index = info.get("j_next")
            self.borre_panel.set_state("think")

            def value_at(index: object) -> object:
                if isinstance(index, int) and 0 <= index < len(items):
                    return items[index]
                return "?"

            messages.append(
                BUBBLE_SORT_COPY["bubble_compare"].format(
                    a=value_at(left_index),
                    b=value_at(right_index),
                )
            )

        if info.get("pass_completed"):
            completed_pass = self.state.pass_count
            if not isinstance(completed_pass, int) or completed_pass <= 0:
                pass_index = info.get("i")
                completed_pass = pass_index + 1 if isinstance(pass_index, int) else 1
            messages.append(BUBBLE_SORT_COPY["bubble_pass"].format(pasada=completed_pass))
            mood = "good"
            self.borre_panel.set_state("happy")

        if not messages:
            self._show_intro()
            return

        message_text = "\n".join(messages[:2])
        if mood is None:
            self.borre_panel.set_dialog(message_text)
        else:
            self.borre_panel.set_dialog(message_text, mood=mood)
        if info_type not in ("compare", "swap") and not info.get("pass_completed"):
            self.borre_panel.set_state("speak")

    def _update_buttons_state(self, info: Optional[Dict[str, object]] = None) -> None:
        finished_flag = self.state.finished or (
            info and (info.get("type") == "finished" or info.get("finished"))
        )
        state_value = "disabled" if finished_flag else "normal"
        self.step_button.configure(state=state_value)

    def tkraise(self, aboveThis=None) -> None:
        super().tkraise(aboveThis)
        self._show_intro()

    def _go_to_menu(self) -> None:
        handler = getattr(self.controller, "show_frame", None)
        if callable(handler):
            handler("MenuFrame")

    def _register_shortcuts(self) -> None:
        if self._shortcuts_registered:
            return
        root = self.winfo_toplevel()
        self._binding_root = root
        for seq in self._shortcut_sequences:
            funcid = root.bind(seq, self._on_menu_shortcut, add="+")
            if funcid:
                self._shortcut_bindings.append((seq, funcid))
        self._shortcuts_registered = True

    def _unregister_shortcuts(self) -> None:
        if not self._shortcuts_registered or not self._binding_root:
            return
        for sequence, funcid in self._shortcut_bindings:
            self._binding_root.unbind(sequence, funcid)
        self._shortcut_bindings.clear()
        self._binding_root = None
        self._shortcuts_registered = False

    def _on_menu_shortcut(self, event: tk.Event) -> str:
        if getattr(self.controller, "active_frame_name", None) == "BubbleBorreFrame":
            self._go_to_menu()
        return "break"

    def destroy(self) -> None:
        self._unregister_shortcuts()
        super().destroy()


__all__ = ["BubbleBorreFrame"]
