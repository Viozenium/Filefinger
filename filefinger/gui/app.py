"""Finestra principale: sidebar di navigazione e gestione di lingua e tema."""

import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from filefinger.config import Impostazioni
from filefinger.gui.views import VistaBase, VistaHash, VistaImpostazioni, VistaInfo
from filefinger.i18n import Traduttore
from filefinger.theme import applica_tema

ICONA = Path(__file__).resolve().parent.parent / "assets" / "filefinger.ico"
ID_APPLICAZIONE = "Viozenium.Filefinger"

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
        self._imposta_icona()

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

    def _imposta_icona(self) -> None:
        """Icona della finestra e dei suoi dialoghi (il formato .ico vale solo su Windows)."""
        if sys.platform != "win32":
            return
        try:
            self.iconbitmap(default=str(ICONA))  # vale anche per le finestre secondarie
            # Impostata anche qui, o nella barra del titolo Windows rimpicciolirebbe
            # l'icona grande invece di usare quella disegnata per 16 pixel.
            self.iconbitmap(str(ICONA))
        except tk.TclError:  # senza icona il programma deve funzionare comunque
            pass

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
        """Mostra una vista e nasconde le altre.

        Le viste non attive vanno tolte dalla griglia e non solo coperte: altrimenti
        resterebbero raggiungibili con Tab e modificabili senza vederle.
        """
        self.vista_var.set(nome)
        for altro, vista in self.viste.items():
            if altro == nome:
                vista.grid()
            else:
                vista.grid_remove()
        # Il focus non deve restare su un campo appena nascosto.
        for voce, _ in self._voci_sidebar:
            if str(voce.cget("value")) == nome:
                voce.focus_set()

    # ---------------------------------------------------
    # impostazioni

    def cambia_lingua(self, lingua: str, persisti: bool = True) -> None:
        """Salva la lingua su .env e la applica.

        Se il salvataggio fallisce solleva OSError e lascia la lingua precedente.
        """
        self._imposta("lingua", lingua, persisti)
        self.traduttore = Traduttore(lingua)
        self.title(self.t("app.titolo"))
        self._aggiorna_sidebar()
        for vista in self.viste.values():
            vista.aggiorna_testi()

    def cambia_tema(self, tema: str, persisti: bool = True) -> None:
        """Salva il tema su .env e lo applica.

        Se il salvataggio fallisce solleva OSError e lascia il tema precedente.
        """
        self._imposta("tema", tema, persisti)
        applica_tema(self, self.style, tema)

    def _imposta(self, nome: str, valore: str, persisti: bool) -> None:
        precedente = getattr(self.impostazioni, nome)
        setattr(self.impostazioni, nome, valore)
        if not persisti:
            return
        try:
            self.impostazioni.salva()
        except OSError:
            setattr(self.impostazioni, nome, precedente)
            raise

    def _aggiorna_sidebar(self) -> None:
        for voce, chiave in self._voci_sidebar:
            voce.configure(text=self.t(chiave))


def _separa_dalla_barra_di_python() -> None:
    """Fa comparire l'icona di Filefinger nella barra delle applicazioni.

    Dai sorgenti il processo è python.exe: senza un identificativo proprio Windows
    raggruppa la finestra sotto Python e ne mostra l'icona. L'eseguibile ha già il suo.
    """
    if sys.platform != "win32" or getattr(sys, "frozen", False):
        return
    import ctypes

    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(ID_APPLICAZIONE)


def main() -> int:
    _separa_dalla_barra_di_python()  # va chiamata prima di creare la finestra
    app = FilefingerApp()
    app.mainloop()
    return 0
