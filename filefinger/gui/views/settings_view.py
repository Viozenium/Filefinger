"""Vista delle impostazioni: lingua e tema, persistiti su .env."""

import tkinter as tk
from tkinter import ttk

from filefinger.config import LINGUE_SUPPORTATE, TEMI_SUPPORTATI
from filefinger.gui.views.base import VistaBase


class VistaImpostazioni(VistaBase):
    def _costruisci(self) -> None:
        self.lingua_var = tk.StringVar(value=self.app.impostazioni.lingua)
        self.tema_var = tk.StringVar(value=self.app.impostazioni.tema)

        self.columnconfigure(0, weight=1)

        self._reg(ttk.Label(self, style="Titolo.TLabel"), "impostazioni.titolo").grid(
            row=0, column=0, sticky="w", pady=(0, 15)
        )

        self._reg(ttk.Label(self), "impostazioni.lingua").grid(
            row=1, column=0, sticky="w"
        )
        frame_lingua = ttk.Frame(self)
        frame_lingua.grid(row=2, column=0, sticky="w", pady=(2, 15))
        for lingua in LINGUE_SUPPORTATE:
            self._reg(
                ttk.Radiobutton(
                    frame_lingua,
                    value=lingua,
                    variable=self.lingua_var,
                    command=self._cambia_lingua,
                ),
                f"lingua.{lingua}",
            ).pack(side="left", padx=(0, 15))

        self._reg(ttk.Label(self), "impostazioni.tema").grid(
            row=3, column=0, sticky="w"
        )
        frame_tema = ttk.Frame(self)
        frame_tema.grid(row=4, column=0, sticky="w", pady=(2, 15))
        for tema in TEMI_SUPPORTATI:
            self._reg(
                ttk.Radiobutton(
                    frame_tema,
                    value=tema,
                    variable=self.tema_var,
                    command=self._cambia_tema,
                ),
                f"tema.{tema}",
            ).pack(side="left", padx=(0, 15))

        self.nota_label = self._reg(ttk.Label(self), "impostazioni.nota")
        self.nota_label.grid(row=5, column=0, sticky="w", pady=(10, 2))

        self._salvate = False
        self.stato_label = ttk.Label(self)
        self.stato_label.grid(row=6, column=0, sticky="w")

    def _cambia_lingua(self) -> None:
        self._applica(lambda: self.app.cambia_lingua(self.lingua_var.get()))

    def _cambia_tema(self) -> None:
        self._applica(lambda: self.app.cambia_tema(self.tema_var.get()))

    def _applica(self, azione) -> None:
        """Esegue la modifica, riallineando i controlli se il salvataggio fallisce."""
        try:
            azione()
        except OSError as e:
            self._salvate = False
            self._mostra_errore(
                "errore.impostazioni",
                percorso=self.app.impostazioni.env_path,
                dettaglio=self._dettaglio(e),
            )
        else:
            self._salvate = True
        self.lingua_var.set(self.app.impostazioni.lingua)
        self.tema_var.set(self.app.impostazioni.tema)
        self.aggiorna_testi()

    def aggiorna_testi(self) -> None:
        super().aggiorna_testi()
        testo = ""
        if self._salvate:
            testo = self.app.t(
                "impostazioni.salvate", percorso=self.app.impostazioni.env_path
            )
        self.stato_label.configure(text=testo)
