import tkinter as tk

class MenuFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        tk.Label(self, text="Menú principal", font=("Arial", 20, "bold")).pack(pady=20)

        tk.Button(self, text="Calculadora",
                  command=lambda: controller.show_frame("CalculatorFrame")).pack(pady=8)
        tk.Button(self, text="Graficadora",
                  command=lambda: controller.show_frame("GrapherFrame")).pack(pady=8)
        tk.Button(self, text="Ayuda a ordenar a Borre",
                  command=lambda: controller.show_frame("OrderBorreFrame")).pack(pady=8)
