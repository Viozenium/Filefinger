"""Vista informazioni: metadati dell'applicazione e link al profilo GitHub."""

import webbrowser
from tkinter import ttk

from filefinger import GITHUB_LABEL, GITHUB_URL, __author__, __license__, __version__
from filefinger.gui.views.base import VistaBase

LARGHEZZA_ETICHETTA = 10


class VistaInfo(VistaBase):
    def _costruisci(self) -> None:
        self.columnconfigure(0, weight=1)

        ttk.Frame(self, style="BarraAccento.TFrame", height=3).grid(
            row=0, column=0, sticky="ew"
        )
        self._reg(
            ttk.Label(self, style="Intestazione.TLabel"), "info.intestazione"
        ).grid(row=1, column=0, sticky="w", pady=(16, 12))
        ttk.Frame(self, style="Divisore.TFrame", height=1).grid(
            row=2, column=0, sticky="ew"
        )
        self._reg(ttk.Label(self, style="Etichetta.TLabel"), "info.descrizione").grid(
            row=3, column=0, sticky="w", pady=(16, 16)
        )

        dati = ttk.Frame(self)
        dati.grid(row=4, column=0, sticky="ew")

        self._riga(dati, 0, "info.autore", __author__)
        self._riga(dati, 1, "info.versione", __version__)
        self._riga(dati, 2, "info.licenza", __license__)
        self._riga_link(dati, 3)

    def _riga(
        self, contenitore: ttk.Frame, riga: int, chiave: str, valore: str
    ) -> None:
        self._reg(
            ttk.Label(contenitore, style="Etichetta.TLabel", width=LARGHEZZA_ETICHETTA),
            chiave,
        ).grid(row=riga, column=0, sticky="w", pady=4)
        ttk.Label(contenitore, text=valore, style="Valore.TLabel").grid(
            row=riga, column=1, sticky="w", pady=4
        )

    def _riga_link(self, contenitore: ttk.Frame, riga: int) -> None:
        self._reg(
            ttk.Label(contenitore, style="Etichetta.TLabel", width=LARGHEZZA_ETICHETTA),
            "info.github",
        ).grid(row=riga, column=0, sticky="w", pady=4)

        self.link = ttk.Label(
            contenitore, text=GITHUB_LABEL, style="Link.TLabel", cursor="hand2"
        )
        self.link.grid(row=riga, column=1, sticky="w", pady=4)
        self.link.bind("<Button-1>", lambda _: webbrowser.open(GITHUB_URL))
        self.link.bind(
            "<Enter>", lambda _: self.link.configure(style="LinkHover.TLabel")
        )
        self.link.bind("<Leave>", lambda _: self.link.configure(style="Link.TLabel"))
