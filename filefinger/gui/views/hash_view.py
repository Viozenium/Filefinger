"""Vista di calcolo dell'hash."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from filefinger.core import ALGORITMI_SUPPORTATI, calcola_hash, salva_hash
from filefinger.gui.views.base import VistaBase


class VistaHash(VistaBase):
    def _costruisci(self) -> None:
        self.filepath_var = tk.StringVar()
        self.algoritmo_var = tk.StringVar(value="sha256")
        self.risultato_var = tk.StringVar()

        self.columnconfigure(0, weight=1)

        self._reg(ttk.Label(self, style="Titolo.TLabel"), "hash.titolo").grid(
            row=0, column=0, sticky="w", pady=(0, 15)
        )

        self._reg(ttk.Label(self), "hash.file").grid(row=1, column=0, sticky="w")

        frame_file = ttk.Frame(self)
        frame_file.grid(row=2, column=0, sticky="ew", pady=(2, 12))
        frame_file.columnconfigure(0, weight=1)
        ttk.Entry(frame_file, textvariable=self.filepath_var).grid(
            row=0, column=0, sticky="ew"
        )
        self._reg(
            ttk.Button(frame_file, command=self._scegli_file), "hash.sfoglia"
        ).grid(row=0, column=1, padx=(8, 0))

        frame_algo = ttk.Frame(self)
        frame_algo.grid(row=3, column=0, sticky="w", pady=(0, 15))
        self._reg(ttk.Label(frame_algo), "hash.algoritmo").pack(side="left")
        ttk.Combobox(
            frame_algo,
            textvariable=self.algoritmo_var,
            values=list(ALGORITMI_SUPPORTATI.keys()),
            state="readonly",
            width=12,
        ).pack(side="left", padx=(8, 0))

        self._reg(ttk.Button(self, command=self._calcola), "hash.calcola").grid(
            row=4, column=0, sticky="w", pady=(0, 15)
        )

        self._reg(ttk.Label(self), "hash.risultato").grid(row=5, column=0, sticky="w")
        ttk.Entry(self, textvariable=self.risultato_var, state="readonly").grid(
            row=6, column=0, sticky="ew", pady=(2, 12)
        )

        self._reg(ttk.Button(self, command=self._salva), "hash.salva").grid(
            row=7, column=0, sticky="w"
        )

    def _scegli_file(self) -> None:
        percorso = filedialog.askopenfilename(title=self.app.t("hash.dialogo_file"))
        if percorso:
            self.filepath_var.set(percorso)
            self.risultato_var.set("")

    def _calcola(self) -> None:
        filepath = self.filepath_var.get()
        if not filepath:
            messagebox.showwarning(
                self.app.t("dialogo.attenzione"), self.app.t("hash.nessun_file")
            )
            return

        try:
            risultato = calcola_hash(filepath, self.algoritmo_var.get())
        except (FileNotFoundError, OSError, ValueError) as e:
            messagebox.showerror(self.app.t("dialogo.errore"), str(e))
            return

        self.risultato_var.set(risultato)

    def _salva(self) -> None:
        risultato = self.risultato_var.get()
        if not risultato:
            messagebox.showwarning(
                self.app.t("dialogo.attenzione"), self.app.t("hash.nessun_hash")
            )
            return

        output_path = filedialog.asksaveasfilename(
            title=self.app.t("hash.dialogo_salva"),
            defaultextension=".txt",
            filetypes=[
                (self.app.t("dialogo.file_testo"), "*.txt"),
                (self.app.t("dialogo.tutti_file"), "*.*"),
            ],
        )
        if not output_path:
            return

        try:
            salva_hash(risultato, output_path)
        except OSError as e:
            messagebox.showerror(self.app.t("dialogo.errore"), str(e))
            return

        messagebox.showinfo(
            self.app.t("dialogo.salvato"),
            self.app.t("hash.salvato", percorso=output_path),
        )
