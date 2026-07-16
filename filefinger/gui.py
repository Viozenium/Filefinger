"""Interfaccia grafica di Filefinger (tkinter, libreria standard)."""
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from filefinger.core import ALGORITMI_SUPPORTATI, calcola_hash, salva_hash


class FilefingerGUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Filefinger")
        self.resizable(False, False)

        self.filepath_var = tk.StringVar()
        self.algoritmo_var = tk.StringVar(value="sha256")
        self.risultato_var = tk.StringVar()

        self._build_widgets()

    def _build_widgets(self) -> None:
        padding = {"padx": 10, "pady": 5}

        frame_file = ttk.Frame(self)
        frame_file.grid(row=0, column=0, sticky="ew", **padding)
        ttk.Entry(frame_file, textvariable=self.filepath_var, width=50).pack(
            side="left", fill="x", expand=True
        )
        ttk.Button(frame_file, text="Sfoglia...", command=self._scegli_file).pack(
            side="left", padx=(5, 0)
        )

        frame_algo = ttk.Frame(self)
        frame_algo.grid(row=1, column=0, sticky="w", **padding)
        ttk.Label(frame_algo, text="Algoritmo:").pack(side="left")
        ttk.Combobox(
            frame_algo,
            textvariable=self.algoritmo_var,
            values=list(ALGORITMI_SUPPORTATI.keys()),
            state="readonly",
            width=10,
        ).pack(side="left", padx=(5, 0))

        ttk.Button(self, text="Calcola hash", command=self._calcola).grid(
            row=2, column=0, **padding
        )

        ttk.Entry(self, textvariable=self.risultato_var, state="readonly", width=60).grid(
            row=3, column=0, sticky="ew", **padding
        )

        ttk.Button(self, text="Salva su file...", command=self._salva).grid(
            row=4, column=0, **padding
        )

    def _scegli_file(self) -> None:
        percorso = filedialog.askopenfilename(title="Seleziona un file")
        if percorso:
            self.filepath_var.set(percorso)
            self.risultato_var.set("")

    def _calcola(self) -> None:
        filepath = self.filepath_var.get()
        if not filepath:
            messagebox.showwarning("Attenzione", "Seleziona un file prima di continuare.")
            return

        try:
            risultato = calcola_hash(filepath, self.algoritmo_var.get())
        except (FileNotFoundError, OSError, ValueError) as e:
            messagebox.showerror("Errore", str(e))
            return

        self.risultato_var.set(risultato)

    def _salva(self) -> None:
        risultato = self.risultato_var.get()
        if not risultato:
            messagebox.showwarning("Attenzione", "Calcola prima un hash da salvare.")
            return

        output_path = filedialog.asksaveasfilename(
            title="Salva hash come...",
            defaultextension=".txt",
            filetypes=[("File di testo", "*.txt"), ("Tutti i file", "*.*")],
        )
        if not output_path:
            return

        try:
            salva_hash(risultato, output_path)
        except OSError as e:
            messagebox.showerror("Errore", str(e))
            return

        messagebox.showinfo("Salvato", f"Hash salvato in: {output_path}")


def main() -> int:
    app = FilefingerGUI()
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
