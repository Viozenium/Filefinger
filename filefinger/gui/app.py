"""Finestra principale: sidebar di navigazione e gestione di lingua e tema."""

import tkinter as tk
from tkinter import ttk

from filefinger.config import Impostazioni
from filefinger.gui.views import VistaBase, VistaHash, VistaImpostazioni, VistaInfo
from filefinger.i18n import Traduttore
from filefinger.theme import applica_tema

VOCI_MENU = (
    ("hash", "nav.hash"),
    ("impostazioni", "nav.impostazioni"),
    ("info", "nav.info"),
)


class FilefingerApp(tk.Tk):
    def __init__(self, impostazioni: Impostazioni | None = None) -> None:
        super().__init__()

        self.impostazioni = (
            impostazioni if impostazioni is not None else Impostazioni.carica()
        )
        self.traduttore = Traduttore(self.impostazioni.lingua)
        self.style = ttk.Style(self)

        self.title(self.t("app.titolo"))
        self.geometry("780x570")
        self.minsize(700, 540)

        self.vista_var = tk.StringVar(value=VOCI_MENU[0][0])
        self._voci_sidebar: list[tuple[ttk.Radiobutton, str]] = []
        self.viste: dict[str, VistaBase] = {}

        self._costruisci()
        self.cambia_tema(self.impostazioni.tema, persisti=False)
        self.mostra_vista(VOCI_MENU[0][0])

    # ---------------------------------------------------
    # traduzione

    def t(self, chiave: str, **formato: object) -> str:
        return self.traduttore(chiave, **formato)

    # ---------------------------------------------------
    # costruzione

    def _costruisci(self) -> None:
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=180)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)
        sidebar.columnconfigure(0, weight=1)

        ttk.Label(
            sidebar,
            text="Filefinger",
            style="Sidebar.TLabel",
            font=("Segoe UI", 13, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=15, pady=(20, 15))

        for indice, (nome, chiave) in enumerate(VOCI_MENU, start=1):
            voce = ttk.Radiobutton(
                sidebar,
                value=nome,
                variable=self.vista_var,
                style="Sidebar.Toolbutton",
                command=lambda n=nome: self.mostra_vista(n),
            )
            voce.grid(row=indice, column=0, sticky="ew", padx=8, pady=2)
            self._voci_sidebar.append((voce, chiave))

        contenuto = ttk.Frame(self, padding=25)
        contenuto.grid(row=0, column=1, sticky="nsew")
        contenuto.columnconfigure(0, weight=1)
        contenuto.rowconfigure(0, weight=1)

        for nome, classe in (
            ("hash", VistaHash),
            ("impostazioni", VistaImpostazioni),
            ("info", VistaInfo),
        ):
            vista = classe(contenuto, self)
            vista.grid(row=0, column=0, sticky="nsew")
            self.viste[nome] = vista

        self._aggiorna_sidebar()

    # ---------------------------------------------------
    # navigazione

    def mostra_vista(self, nome: str) -> None:
        self.vista_var.set(nome)
        self.viste[nome].tkraise()

    # ---------------------------------------------------
    # impostazioni

    def cambia_lingua(self, lingua: str, persisti: bool = True) -> None:
        """Applica la lingua e la salva su .env (solleva OSError se il salvataggio fallisce)."""
        self.impostazioni.lingua = lingua
        self.traduttore = Traduttore(lingua)
        self.title(self.t("app.titolo"))
        self._aggiorna_sidebar()
        for vista in self.viste.values():
            vista.aggiorna_testi()
        if persisti:
            self.impostazioni.salva()

    def cambia_tema(self, tema: str, persisti: bool = True) -> None:
        """Applica il tema e lo salva su .env (solleva OSError se il salvataggio fallisce)."""
        self.impostazioni.tema = tema
        applica_tema(self, self.style, tema)
        if persisti:
            self.impostazioni.salva()

    def _aggiorna_sidebar(self) -> None:
        for voce, chiave in self._voci_sidebar:
            voce.configure(text=self.t(chiave))


def main() -> int:
    app = FilefingerApp()
    app.mainloop()
    return 0
