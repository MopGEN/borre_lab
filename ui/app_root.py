import tkinter as tk
from ui.frames.menu import MenuFrame
from ui.frames.calculator import CalculatorFrame
from ui.frames.grapher import GrapherFrame
from ui.frames.order_borre import OrderBorreFrame
from ui.widgets import Toolbar


class AppRoot(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Borre Lab")
        self.geometry("960x640")

        self.toolbar = Toolbar(self)
        self.toolbar.pack(side="top", fill="x")

        container = tk.Frame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (MenuFrame, CalculatorFrame, GrapherFrame, OrderBorreFrame):
            frame = F(container, self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("MenuFrame")
        self.bind("<Escape>", lambda e: self.destroy())

    def show_frame(self, frame_name: str):
        frame = self.frames.get(frame_name)
        if frame:
            frame.tkraise()
        else:
            print(f"[warn] frame '{frame_name}' no encontrado")


__all__ = ["AppRoot"]
