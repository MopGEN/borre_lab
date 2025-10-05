import tkinter as tk

class CalculatorFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        tk.Label(self, text="Calculadora (próximamente)", font=("Arial", 16)).pack(pady=24)
        tk.Button(self, text="Volver al menú",
                  command=lambda: controller.show_frame("MenuFrame")).pack()
