import tkinter as tk
from typing import Any, Dict, Optional

from core.sorting import next_step
from core.state import GameState, reset_state
from ui.widgets import BorrePanel


class OrderBorreFrame(tk.Frame):
    SLOT_COUNT = 6
    CANVAS_WIDTH = 520
    CANVAS_HEIGHT = 360
    SLOT_PADDING = 24
    SLOT_GAP = 12
    BAR_FILL = "#7aa5ff"
    BAR_MIN_FILL = "#ffce6b"
    BAR_COMPARE_FILL = "#5ed3f3"
    BAR_OUTLINE = "#1f3763"
    BAR_SELECTED_OUTLINE = "#ff7a45"
    SLOT_OUTLINE = "#b6bbc7"
    SLOT_ACTIVE_OUTLINE = "#4359d8"

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        self.state: GameState = reset_state(num_items=self.SLOT_COUNT)
        self.selected_token: Optional[int] = None
        self.current_compare: Optional[int] = None

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.borre_panel = BorrePanel(self)
        self.borre_panel.grid(row=0, column=0, sticky="nsw")
        self.borre_panel.set_dialog("Pulsa Siguiente paso para comenzar.", mood="neutral")

        content = tk.Frame(self, padx=28, pady=28)
        content.grid(row=0, column=1, sticky="nsew")
        content.grid_rowconfigure(1, weight=1)
        content.grid_columnconfigure(0, weight=1)

        header = tk.Frame(content)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 16))

        title = tk.Label(header, text="Ayuda a ordenar a Borre", font=("Arial", 18, "bold"))
        title.pack(side="left")

        counters = tk.Frame(header)
        counters.pack(side="right")

        self.comparisons_var = tk.StringVar()
        self.swaps_var = tk.StringVar()
        self.steps_var = tk.StringVar()

        tk.Label(counters, textvariable=self.comparisons_var, font=("Arial", 10)).pack(side="left", padx=8)
        tk.Label(counters, textvariable=self.swaps_var, font=("Arial", 10)).pack(side="left", padx=8)
        tk.Label(counters, textvariable=self.steps_var, font=("Arial", 10)).pack(side="left", padx=8)

        self.canvas = tk.Canvas(
            content,
            width=self.CANVAS_WIDTH,
            height=self.CANVAS_HEIGHT,
            bg="#f1f3f9",
            highlightthickness=0,
        )
        self.canvas.grid(row=1, column=0, sticky="nsew")

        controls = tk.Frame(content)
        controls.grid(row=2, column=0, sticky="ew", pady=(16, 0))
        controls.columnconfigure((0, 1, 2), weight=1)

        tk.Button(controls, text="Siguiente paso", command=self._on_next_step).grid(row=0, column=0, padx=4)
        tk.Button(controls, text="Reiniciar", command=self._on_reset).grid(row=0, column=1, padx=4)
        tk.Button(controls, text="Pista", command=self._on_hint).grid(row=0, column=2, padx=4)

        self.slot_rects = []
        self.slot_positions = []
        self.base_line = self.CANVAS_HEIGHT - 40
        self.max_bar_height = self.CANVAS_HEIGHT - 120

        self._draw_slots()
        self._redraw_tokens()
        self._update_counters()
        self._update_canvas_markers()

    def _on_next_step(self) -> None:
        result = next_step(self.state)
        self._handle_step_result(result)

    def _on_reset(self) -> None:
        self.state = reset_state(num_items=self.SLOT_COUNT)
        self.selected_token = None
        self.current_compare = None
        self._redraw_tokens()
        self._update_counters()
        self._update_canvas_markers()
        self.borre_panel.set_dialog("Arreglo mezclado. Pulsa Siguiente paso para iniciar.", mood="neutral")

    def _on_hint(self) -> None:
        if self.state.mode == "finished":
            self.borre_panel.set_dialog("Todo listo, el arreglo ya esta ordenado.", mood="good")
            return
        if 0 <= self.state.min_index < len(self.state.items):
            value = self.state.items[self.state.min_index]
            self.borre_panel.set_dialog(
                f"Busca la ficha con valor {value} para la posicion {self.state.i}.",
                mood="warn",
            )
        else:
            self.borre_panel.set_dialog("Completa el primer paso para buscar el minimo.", mood="neutral")

    def _handle_step_result(self, result: Dict[str, Any]) -> None:
        step_type = result.get("type")

        if step_type == "setup":
            self.current_compare = result.get("j")
            self.borre_panel.set_dialog("Analiza las fichas y busca la minima.", mood="neutral")
        elif step_type == "compare":
            self.current_compare = result.get("j")
            self.borre_panel.set_dialog(
                f"Comparando indice {result.get('j')} con el minimo actual.",
                mood="neutral",
            )
        elif step_type == "swap":
            self.current_compare = None
            self.selected_token = None
            self.borre_panel.set_dialog("Intercambio completado. Pasemos al siguiente indice.", mood="good")
        elif step_type == "advance":
            self.current_compare = None
            self.selected_token = None
            self.borre_panel.set_dialog("La ficha ya estaba correcta. Avanzando.", mood="neutral")
        elif step_type == "finished":
            self.current_compare = None
            self.selected_token = None
            self.borre_panel.set_dialog("Orden logrado. Buen trabajo.", mood="good")
        else:
            self.current_compare = None

        if step_type in ("swap", "advance") and not result.get("finished"):
            self.current_compare = None

        self._redraw_tokens()
        self._update_counters()
        self._update_canvas_markers()

    def _draw_slots(self) -> None:
        self.slot_rects.clear()
        self.slot_positions.clear()
        slot_width = (self.CANVAS_WIDTH - 2 * self.SLOT_PADDING - (self.SLOT_COUNT - 1) * self.SLOT_GAP) / self.SLOT_COUNT
        slot_width = max(slot_width, 30)
        top_y = self.base_line - self.max_bar_height - 10

        for idx in range(self.SLOT_COUNT):
            x0 = self.SLOT_PADDING + idx * (slot_width + self.SLOT_GAP)
            x1 = x0 + slot_width
            rect_id = self.canvas.create_rectangle(
                x0,
                top_y,
                x1,
                self.base_line,
                outline=self.SLOT_OUTLINE,
                width=2,
                dash=(3, 4),
                tags=("slot", f"slot-{idx}"),
            )
            self.slot_rects.append(rect_id)
            self.slot_positions.append((x0, x1))

        self.canvas.tag_bind("slot", "<Button-1>", self._on_slot_click)

    def _redraw_tokens(self) -> None:
        self.canvas.delete("token")
        items = self.state.items
        if not items:
            return
        max_value = max(items)
        if max_value == 0:
            max_value = 1

        for idx, value in enumerate(items):
            x0, x1 = self.slot_positions[idx]
            width = x1 - x0
            height = (value / max_value) * self.max_bar_height
            height = max(height, 24)
            y1 = self.base_line
            y0 = y1 - height

            rect = self.canvas.create_rectangle(
                x0 + 6,
                y0,
                x1 - 6,
                y1,
                fill=self.BAR_FILL,
                outline=self.BAR_OUTLINE,
                width=2,
                tags=("token", f"token-{idx}", f"rect-{idx}"),
            )
            text = self.canvas.create_text(
                (x0 + x1) / 2,
                y0 + height / 2,
                text=str(value),
                font=("Arial", 12, "bold"),
                fill="#0f1d33",
                tags=("token", f"token-{idx}", f"label-{idx}"),
            )

        self.canvas.tag_bind("token", "<Button-1>", self._on_token_click)

    def _update_counters(self) -> None:
        self.comparisons_var.set(f"Comparaciones: {self.state.comparisons}")
        self.swaps_var.set(f"Intercambios: {self.state.swaps}")
        self.steps_var.set(f"Paso: {self.state.step_count}")

    def _update_canvas_markers(self) -> None:
        items = self.state.items
        for idx in range(len(items)):
            fill = self.BAR_FILL
            if idx == self.state.min_index and self.state.mode != "finished":
                fill = self.BAR_MIN_FILL
            if idx == self.current_compare:
                fill = self.BAR_COMPARE_FILL
            self.canvas.itemconfigure(f"rect-{idx}", fill=fill, outline=self.BAR_OUTLINE, width=2)

        if self.selected_token is not None and self.selected_token < len(items):
            self.canvas.itemconfigure(f"rect-{self.selected_token}", outline=self.BAR_SELECTED_OUTLINE, width=3)

        for idx, rect_id in enumerate(self.slot_rects):
            outline = self.SLOT_OUTLINE
            width = 2
            if self.state.mode != "finished" and idx == self.state.i:
                outline = self.SLOT_ACTIVE_OUTLINE
                width = 3
            elif idx < self.state.i:
                outline = "#9ca3b5"
            self.canvas.itemconfigure(rect_id, outline=outline, width=width)

    def _on_token_click(self, event: tk.Event) -> None:
        idx = self._extract_index_from_event(event, prefix="token-")
        if idx is None:
            return
        if idx >= len(self.state.items):
            return
        self.selected_token = idx
        value = self.state.items[idx]
        self.borre_panel.set_dialog(f"Ficha {value} seleccionada.", mood="neutral")
        self._update_canvas_markers()

    def _on_slot_click(self, event: tk.Event) -> None:
        idx = self._extract_index_from_event(event, prefix="slot-")
        if idx is None:
            return
        self._handle_slot_tap(idx)

    def _handle_slot_tap(self, slot_index: int) -> None:
        if self.state.mode == "finished":
            self.borre_panel.set_dialog("El minijuego ya termino.", mood="good")
            return
        if self.selected_token is None:
            self.borre_panel.set_dialog("Selecciona primero una ficha.", mood="warn")
            return
        if slot_index != self.state.i:
            self.borre_panel.set_dialog("Ese slot no esta activo todavia.", mood="warn")
            return
        if self.state.j < len(self.state.items):
            self.borre_panel.set_dialog("Aun faltan comparaciones antes del intercambio.", mood="warn")
            return
        if self.selected_token != self.state.min_index:
            self.borre_panel.set_dialog("Busca la ficha minima antes de colocarla.", mood="warn")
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
