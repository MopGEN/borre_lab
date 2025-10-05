import tkinter as tk

from ui.widgets import BorrePanel


class OrderBorreFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.borre_panel = BorrePanel(self)
        self.borre_panel.grid(row=0, column=0, sticky="nsw")
        self.borre_panel.set_dialog("Hola, soy Borre. Vamos a ordenar juntos.", mood="good")

        content = tk.Frame(self, padx=32, pady=32)
        content.grid(row=0, column=1, sticky="nsew")

        tk.Label(content, text="Ayuda a ordenar a Borre (en construccion)", font=("Arial", 16)).pack(pady=(0, 24))
        tk.Button(
            content,
            text="Volver al menu",
            command=lambda: self.controller.show_frame("MenuFrame"),
        ).pack()
