import tkinter as tk


class Toolbar(tk.Frame):
    """Top-level toolbar with local toggles for accessibility options."""

    def __init__(self, parent, *, on_contrast_change=None, on_size_change=None, on_pattern_toggle=None):
        super().__init__(parent, bg="#eef1f5", highlightthickness=1, highlightbackground="#d0d3da")
        self.on_contrast_change = on_contrast_change
        self.on_size_change = on_size_change
        self.on_pattern_toggle = on_pattern_toggle

        self.configure(padx=16, pady=8)

        self.contrast_var = tk.StringVar(value="normal")
        self.size_var = tk.StringVar(value="m")
        self.pattern_var = tk.BooleanVar(value=False)

        self._build_contrast_group()
        self._build_size_group()
        self._build_pattern_toggle()

        tk.Frame(self, height=1, bg="#eef1f5").pack(side="left", expand=True, fill="both")

    def _build_contrast_group(self) -> None:
        group = tk.Frame(self, bg="#eef1f5")
        group.pack(side="left", padx=(0, 24))

        tk.Label(group, text="Contraste", font=("Arial", 10, "bold"), bg="#eef1f5").pack(side="left", padx=(0, 8))
        for label, value in (("Normal", "normal"), ("Alto", "high")):
            tk.Radiobutton(
                group,
                text=label,
                variable=self.contrast_var,
                value=value,
                command=self._handle_contrast,
                indicatoron=False,
                width=8,
                bg="#ffffff",
                selectcolor="#dce4ff",
            ).pack(side="left", padx=2)

    def _build_size_group(self) -> None:
        group = tk.Frame(self, bg="#eef1f5")
        group.pack(side="left", padx=(0, 24))

        tk.Label(group, text="Tamaño", font=("Arial", 10, "bold"), bg="#eef1f5").pack(side="left", padx=(0, 8))
        for label, value in (("S", "s"), ("M", "m"), ("L", "l")):
            tk.Radiobutton(
                group,
                text=label,
                variable=self.size_var,
                value=value,
                command=self._handle_size,
                indicatoron=False,
                width=4,
                bg="#ffffff",
                selectcolor="#dce4ff",
            ).pack(side="left", padx=2)

    def _build_pattern_toggle(self) -> None:
        group = tk.Frame(self, bg="#eef1f5")
        group.pack(side="left")

        tk.Label(group, text="Patrones", font=("Arial", 10, "bold"), bg="#eef1f5").pack(side="left", padx=(0, 8))
        tk.Checkbutton(
            group,
            text="Activar",
            variable=self.pattern_var,
            command=self._handle_pattern,
            indicatoron=False,
            width=10,
            bg="#ffffff",
            selectcolor="#dce4ff",
        ).pack(side="left", padx=2)

    def _handle_contrast(self) -> None:
        if callable(self.on_contrast_change):
            self.on_contrast_change(self.contrast_var.get())

    def _handle_size(self) -> None:
        if callable(self.on_size_change):
            self.on_size_change(self.size_var.get())

    def _handle_pattern(self) -> None:
        if callable(self.on_pattern_toggle):
            self.on_pattern_toggle(self.pattern_var.get())
