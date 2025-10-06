import tkinter as tk
from ui.frames.calculator import CalculatorFrame
from ui.frames.menu import MenuFrame
from ui.frames.grapher import GrapherFrame
from ui.frames.order_borre import OrderBorreFrame
from ui.frames.bubble_borre import BubbleBorreFrame
from ui.widgets import Toolbar


class AppRoot(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Borre Lab")
        self.geometry("960x640")

        self.contrast_mode = "normal"
        self.size_mode = "m"
        self.active_frame_name = None
        self.active_route = None

        self.toolbar = Toolbar(
            self,
            on_contrast_change=self._on_contrast_change,
            on_size_change=self._on_size_change,
        )
        self.toolbar.pack(side="top", fill="x")

        container = tk.Frame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (MenuFrame, CalculatorFrame, GrapherFrame, OrderBorreFrame, BubbleBorreFrame):
            frame = F(container, self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")
            self._apply_accessibility_to_frame(frame)

        if "BubbleBorreFrame" in self.frames:
            self.frames["bubble"] = self.frames["BubbleBorreFrame"]

        self.show_frame("MenuFrame")
        self.bind("<Escape>", lambda e: self.app_quit())

    def show_frame(self, frame_name: str):
        frame = self.frames.get(frame_name)
        if frame:
            self.active_route = frame_name
            self.active_frame_name = frame.__class__.__name__
            frame.tkraise()
            self._apply_accessibility_to_frame(frame)
        else:
            print(f"[warn] frame '{frame_name}' no encontrado")

    def app_quit(self):
        self.destroy()

    def _apply_accessibility_to_frame(self, frame):
        handler = getattr(frame, "apply_accessibility", None)
        if callable(handler):
            handler(self.contrast_mode, self.size_mode)

    def _apply_accessibility_to_all(self):
        for frame in self.frames.values():
            self._apply_accessibility_to_frame(frame)

    def _on_contrast_change(self, mode: str):
        self.contrast_mode = mode
        self._apply_accessibility_to_all()

    def _on_size_change(self, size: str):
        self.size_mode = size
        self._apply_accessibility_to_all()


__all__ = ["AppRoot"]
