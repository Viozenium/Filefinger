"""Classe base delle viste: gestisce la traduzione dei testi dei widget."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from filefinger.gui.app import FilefingerApp


class VistaBase(ttk.Frame):
    """Vista agganciata alla sidebar.

    Le sottoclassi implementano `_costruisci()` e registrano con `_reg()` i widget
    il cui testo va ritradotto quando cambia la lingua.
    """

    def __init__(self, master: tk.Misc, app: "FilefingerApp") -> None:
        super().__init__(master)
        self.app = app
        self._traducibili: list[tuple[tk.Misc, str]] = []
        self._costruisci()
        self.aggiorna_testi()

    def _costruisci(self) -> None:
        raise NotImplementedError

    def _reg(self, widget: tk.Misc, chiave: str) -> tk.Misc:
        """Registra un widget affinché il suo testo segua la lingua corrente."""
        self._traducibili.append((widget, chiave))
        return widget

    def aggiorna_testi(self) -> None:
        """Riapplica le traduzioni ai widget registrati."""
        for widget, chiave in self._traducibili:
            widget.configure(text=self.app.t(chiave))

    def _mostra_errore(self, chiave: str, **formato: object) -> None:
        """Mostra un messaggio di errore nella lingua corrente."""
        messagebox.showerror(self.app.t("dialogo.errore"), self.app.t(chiave, **formato))

    @staticmethod
    def _dettaglio(errore: Exception) -> str:
        """Motivo fornito dal sistema operativo, senza il testo (in italiano) della CLI."""
        causa = errore.__cause__ or errore
        return getattr(causa, "strerror", None) or str(causa) or type(causa).__name__
