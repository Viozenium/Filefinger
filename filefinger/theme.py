"""Palette dei temi e loro applicazione ai widget ttk."""

import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk

from filefinger.config import TEMA_DEFAULT

MONOSPAZIATO = "Courier New"


@dataclass(frozen=True)
class Palette:
    sfondo: str
    sfondo_sidebar: str
    testo: str
    testo_tenue: str
    campo_sfondo: str
    campo_testo: str
    bordo: str
    accento: str
    testo_accento: str
    hover: str
    successo: str
    errore: str


PALETTE: dict[str, Palette] = {
    "chiaro": Palette(
        sfondo="#ffffff",
        sfondo_sidebar="#f2f2f2",
        testo="#1a1a1a",
        testo_tenue="#6b6b6b",
        campo_sfondo="#ffffff",
        campo_testo="#1a1a1a",
        bordo="#d0d0d0",
        accento="#0a66c2",
        testo_accento="#ffffff",
        hover="#e5e5e5",
        successo="#1a7f37",
        errore="#c0392b",
    ),
    "scuro": Palette(
        sfondo="#1e1e1e",
        sfondo_sidebar="#252526",
        testo="#e8e8e8",
        testo_tenue="#9a9a9a",
        campo_sfondo="#2d2d30",
        campo_testo="#e8e8e8",
        bordo="#3f3f46",
        accento="#3b82f6",
        testo_accento="#ffffff",
        hover="#333338",
        successo="#4ade80",
        errore="#f87171",
    ),
    "neutro": Palette(
        sfondo="#e9e6e1",
        sfondo_sidebar="#dcd8d1",
        testo="#2f2c28",
        testo_tenue="#6f6a63",
        campo_sfondo="#f5f3f0",
        campo_testo="#2f2c28",
        bordo="#c4bfb6",
        accento="#7d8471",
        testo_accento="#ffffff",
        hover="#d0ccc4",
        successo="#4c7a44",
        errore="#a8452f",
    ),
}


def _rimuovi_anello_focus(style: ttk.Style) -> None:
    """Toglie dal layout il rettangolo tratteggiato che 'clam' disegna sul widget con focus.

    Gli elementi `*.focus` non sono configurabili tramite colore in modo affidabile:
    l'unico modo pulito per eliminarli è ridefinire il layout senza di essi.
    """
    style.layout(
        "TRadiobutton",
        [
            (
                "Radiobutton.padding",
                {
                    "sticky": "nswe",
                    "children": [
                        ("Radiobutton.indicator", {"side": "left", "sticky": ""}),
                        ("Radiobutton.label", {"side": "left", "sticky": "nswe"}),
                    ],
                },
            )
        ],
    )
    style.layout(
        "TButton",
        [
            (
                "Button.border",
                {
                    "sticky": "nswe",
                    "border": "1",
                    "children": [
                        (
                            "Button.padding",
                            {
                                "sticky": "nswe",
                                "children": [("Button.label", {"sticky": "nswe"})],
                            },
                        )
                    ],
                },
            )
        ],
    )


def _aggiorna_tendine(widget: tk.Misc, palette: Palette) -> None:
    """Ricolora le tendine dei combobox già esistenti.

    La lista è un widget tk creato alla prima apertura: `option_add` vale solo per
    quelle ancora da creare, le altre conserverebbero i colori del tema precedente.
    """
    colori = {
        "-background": palette.campo_sfondo,
        "-foreground": palette.campo_testo,
        "-selectbackground": palette.accento,
        "-selectforeground": palette.testo_accento,
    }
    for figlio in widget.winfo_children():
        if figlio.winfo_class() != "TCombobox":
            _aggiorna_tendine(figlio, palette)
            continue
        lista = f"{figlio}.popdown.f.l"
        if int(figlio.tk.call("winfo", "exists", lista)):
            for opzione, colore in colori.items():
                figlio.tk.call(lista, "configure", opzione, colore)


def applica_tema(root: tk.Misc, style: ttk.Style, tema: str) -> None:
    """Applica la palette del tema indicato a tutti i widget ttk della finestra."""
    palette = PALETTE.get(tema, PALETTE[TEMA_DEFAULT])

    style.theme_use("clam")
    _rimuovi_anello_focus(style)

    root.configure(background=palette.sfondo)

    style.configure("TFrame", background=palette.sfondo)
    style.configure("Sidebar.TFrame", background=palette.sfondo_sidebar)

    style.configure("TLabel", background=palette.sfondo, foreground=palette.testo)
    style.configure(
        "Sidebar.TLabel", background=palette.sfondo_sidebar, foreground=palette.testo
    )
    style.configure(
        "Titolo.TLabel",
        background=palette.sfondo,
        foreground=palette.testo,
        font=("Segoe UI", 14, "bold"),
    )

    # In 'clam' lightcolor e darkcolor disegnano il rilievo interno al bordo: vanno
    # allineati allo sfondo del widget, altrimenti restano chiari in ogni tema.
    style.configure(
        "TButton",
        background=palette.sfondo_sidebar,
        foreground=palette.testo,
        bordercolor=palette.bordo,
        lightcolor=palette.sfondo_sidebar,
        darkcolor=palette.sfondo_sidebar,
        padding=6,
    )
    sfondo_pulsante = [("pressed", palette.accento), ("active", palette.hover)]
    style.map(
        "TButton",
        background=sfondo_pulsante,
        lightcolor=sfondo_pulsante,
        darkcolor=sfondo_pulsante,
        foreground=[
            ("disabled", palette.testo_tenue),
            ("pressed", palette.testo_accento),
        ],
    )

    style.configure(
        "Sidebar.Toolbutton",
        background=palette.sfondo_sidebar,
        foreground=palette.testo,
        bordercolor=palette.sfondo_sidebar,
        lightcolor=palette.sfondo_sidebar,
        darkcolor=palette.sfondo_sidebar,
        anchor="w",
        padding=(12, 10),
    )
    sfondo_voce = [("selected", palette.accento), ("active", palette.hover)]
    style.map(
        "Sidebar.Toolbutton",
        background=sfondo_voce,
        lightcolor=sfondo_voce,
        darkcolor=sfondo_voce,
        foreground=[("selected", palette.testo_accento)],
    )

    style.configure(
        "TEntry",
        background=palette.sfondo,  # colore degli angoli del bordo
        fieldbackground=palette.campo_sfondo,
        foreground=palette.campo_testo,
        bordercolor=palette.bordo,
        lightcolor=palette.campo_sfondo,
        darkcolor=palette.campo_sfondo,
        insertcolor=palette.campo_testo,
    )
    style.map(
        "TEntry",
        fieldbackground=[("readonly", palette.campo_sfondo)],
        bordercolor=[("focus", palette.accento)],
        lightcolor=[("focus", palette.accento)],
        darkcolor=[("focus", palette.accento)],
    )

    style.configure(
        "TCombobox",
        fieldbackground=palette.campo_sfondo,
        background=palette.sfondo_sidebar,
        foreground=palette.campo_testo,
        bordercolor=palette.bordo,
        lightcolor=palette.campo_sfondo,
        darkcolor=palette.campo_sfondo,
        arrowcolor=palette.testo,
    )
    style.map(
        "TCombobox",
        arrowcolor=[("disabled", palette.testo_tenue)],
        fieldbackground=[
            ("disabled", palette.sfondo_sidebar),
            ("readonly", palette.campo_sfondo),
        ],
        foreground=[
            ("disabled", palette.testo_tenue),
            ("readonly", palette.campo_testo),
        ],
    )

    style.configure(
        "TRadiobutton",
        background=palette.sfondo,
        foreground=palette.testo,
        indicatorbackground=palette.campo_sfondo,
        indicatorforeground=palette.accento,
        upperbordercolor=palette.bordo,
        lowerbordercolor=palette.bordo,
    )
    style.map(
        "TRadiobutton",
        background=[("active", palette.sfondo)],
        indicatorbackground=[("pressed", palette.hover)],
    )

    style.configure(
        "Horizontal.TProgressbar",
        background=palette.accento,
        troughcolor=palette.campo_sfondo,
        bordercolor=palette.bordo,
        lightcolor=palette.accento,
        darkcolor=palette.accento,
    )
    style.configure(
        "EsitoOk.TLabel", background=palette.sfondo, foreground=palette.successo
    )
    style.configure(
        "EsitoKo.TLabel", background=palette.sfondo, foreground=palette.errore
    )

    style.configure("BarraAccento.TFrame", background=palette.accento)
    style.configure("Divisore.TFrame", background=palette.bordo)
    style.configure(
        "Intestazione.TLabel",
        background=palette.sfondo,
        foreground=palette.accento,
        font=(MONOSPAZIATO, 16, "bold"),
    )
    style.configure(
        "Etichetta.TLabel",
        background=palette.sfondo,
        foreground=palette.testo_tenue,
        font=(MONOSPAZIATO, 10),
    )
    style.configure(
        "Valore.TLabel",
        background=palette.sfondo,
        foreground=palette.testo,
        font=(MONOSPAZIATO, 10, "bold"),
    )
    style.configure(
        "Link.TLabel",
        background=palette.sfondo,
        foreground=palette.accento,
        font=(MONOSPAZIATO, 10, "bold"),
    )
    style.configure(
        "LinkHover.TLabel",
        background=palette.sfondo,
        foreground=palette.testo,
        font=(MONOSPAZIATO, 10, "bold"),
    )

    root.option_add("*TCombobox*Listbox.background", palette.campo_sfondo)
    root.option_add("*TCombobox*Listbox.foreground", palette.campo_testo)
    root.option_add("*TCombobox*Listbox.selectBackground", palette.accento)
    root.option_add("*TCombobox*Listbox.selectForeground", palette.testo_accento)
    _aggiorna_tendine(root, palette)
