"""Vista di calcolo dell'hash."""

import queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from filefinger.core import (
    ALGORITMI_SUPPORTATI,
    calcola_hash,
    pulisci_percorso,
    salva_hash,
    stesso_file,
    verifica_hash,
)
from filefinger.gui.views.base import VistaBase

INTERVALLO_POLL_MS = 100
DURATA_CONFERMA_MS = 1500


class VistaHash(VistaBase):
    def _costruisci(self) -> None:
        self.filepath_var = tk.StringVar()
        self.algoritmo_var = tk.StringVar(value="sha256")
        self.atteso_var = tk.StringVar()
        self.risultato_var = tk.StringVar()
        self.progresso_var = tk.DoubleVar()

        self._coda: queue.Queue | None = None
        self._calcolato: tuple[str, str] | None = None  # (file, algoritmo) del risultato
        self._esito: bool | None = None
        self._conferma_copia: str | None = None

        self.columnconfigure(0, weight=1)

        self._reg(ttk.Label(self, style="Titolo.TLabel"), "hash.titolo").grid(
            row=0, column=0, sticky="w", pady=(0, 15)
        )

        self._reg(ttk.Label(self), "hash.file").grid(row=1, column=0, sticky="w")

        frame_file = ttk.Frame(self)
        frame_file.grid(row=2, column=0, sticky="ew", pady=(2, 12))
        frame_file.columnconfigure(0, weight=1)
        self.campo_file = ttk.Entry(frame_file, textvariable=self.filepath_var)
        self.campo_file.grid(row=0, column=0, sticky="ew")
        self.bottone_sfoglia = self._reg(
            ttk.Button(frame_file, command=self._scegli_file), "hash.sfoglia"
        )
        self.bottone_sfoglia.grid(row=0, column=1, padx=(8, 0))

        frame_algo = ttk.Frame(self)
        frame_algo.grid(row=3, column=0, sticky="w", pady=(0, 12))
        self._reg(ttk.Label(frame_algo), "hash.algoritmo").pack(side="left")
        self.scelta_algoritmo = ttk.Combobox(
            frame_algo,
            textvariable=self.algoritmo_var,
            values=list(ALGORITMI_SUPPORTATI.keys()),
            state="readonly",
            width=12,
        )
        self.scelta_algoritmo.pack(side="left", padx=(8, 0))

        self._reg(ttk.Label(self), "hash.atteso").grid(row=4, column=0, sticky="w")
        ttk.Entry(self, textvariable=self.atteso_var).grid(
            row=5, column=0, sticky="ew", pady=(2, 12)
        )

        self.bottone_calcola = self._reg(
            ttk.Button(self, command=self._calcola), "hash.calcola"
        )
        self.bottone_calcola.grid(row=6, column=0, sticky="w")

        self.barra = ttk.Progressbar(
            self, variable=self.progresso_var, maximum=100, mode="determinate"
        )
        self.barra.grid(row=7, column=0, sticky="ew", pady=(12, 0))
        self.barra.grid_remove()

        self._reg(ttk.Label(self), "hash.risultato").grid(
            row=8, column=0, sticky="w", pady=(15, 0)
        )

        frame_risultato = ttk.Frame(self)
        frame_risultato.grid(row=9, column=0, sticky="ew", pady=(2, 4))
        frame_risultato.columnconfigure(0, weight=1)
        ttk.Entry(
            frame_risultato, textvariable=self.risultato_var, state="readonly"
        ).grid(row=0, column=0, sticky="ew")
        self.bottone_copia = self._reg(
            ttk.Button(frame_risultato, command=self._copia), "hash.copia"
        )
        self.bottone_copia.grid(row=0, column=1, padx=(8, 0))

        self.esito_label = ttk.Label(self)
        self.esito_label.grid(row=10, column=0, sticky="w", pady=(0, 12))

        self._reg(ttk.Button(self, command=self._salva), "hash.salva").grid(
            row=11, column=0, sticky="w"
        )

        # Il risultato mostrato deve sempre riferirsi a ciò che si legge nei campi.
        self.filepath_var.trace_add("write", self._dati_cambiati)
        self.algoritmo_var.trace_add("write", self._dati_cambiati)
        self.atteso_var.trace_add("write", self._confronta)

    # ---------------------------------------------------
    # selezione file

    def _scegli_file(self) -> None:
        percorso = filedialog.askopenfilename(title=self.app.t("hash.dialogo_file"))
        if percorso:
            self.filepath_var.set(percorso)
            self._azzera_risultato()

    def _dati(self) -> tuple[str, str]:
        """File e algoritmo indicati nei campi."""
        return pulisci_percorso(self.filepath_var.get()), self.algoritmo_var.get()

    def _dati_cambiati(self, *_: str) -> None:
        if self._calcolato is not None and self._calcolato != self._dati():
            self._azzera_risultato()

    def _azzera_risultato(self) -> None:
        self._calcolato = None
        self.risultato_var.set("")
        self._confronta()

    # ---------------------------------------------------
    # calcolo in background

    def _calcola(self) -> None:
        if self._coda is not None:  # calcolo già in corso
            return

        filepath, algoritmo = self._dati()
        if not filepath:
            messagebox.showwarning(
                self.app.t("dialogo.attenzione"), self.app.t("hash.nessun_file")
            )
            return

        self._azzera_risultato()
        self._coda = queue.Queue()
        self.progresso_var.set(0)
        self.barra.grid()
        self._aggiorna_controlli()

        threading.Thread(
            target=self._lavora,
            args=(filepath, algoritmo, self._coda),
            daemon=True,
        ).start()
        self.after(INTERVALLO_POLL_MS, self._controlla_coda)

    @staticmethod
    def _lavora(filepath: str, algoritmo: str, coda: queue.Queue) -> None:
        """Eseguita nel thread secondario: non tocca alcun widget, comunica solo via coda."""
        try:
            risultato = calcola_hash(
                filepath,
                algoritmo,
                progresso=lambda fatti, totale: coda.put(("progresso", fatti, totale)),
            )
        except Exception as e:  # qualunque errore va consegnato, o la vista resta in attesa
            coda.put(("errore", e))
            return
        coda.put(("fine", risultato))

    def _controlla_coda(self) -> None:
        if self._coda is None:
            return

        try:
            while True:
                messaggio = self._coda.get_nowait()

                if messaggio[0] == "progresso":
                    _, fatti, totale = messaggio
                    self.progresso_var.set(100 * fatti / totale if totale else 100)

                elif messaggio[0] == "errore":
                    self._termina_calcolo()
                    self._segnala_errore(messaggio[1])
                    return

                elif messaggio[0] == "fine":
                    self._termina_calcolo()
                    self._calcolato = self._dati()
                    self.risultato_var.set(messaggio[1])
                    self._confronta()
                    return
        except queue.Empty:
            pass

        self.after(INTERVALLO_POLL_MS, self._controlla_coda)

    def _termina_calcolo(self) -> None:
        self._coda = None
        self.barra.grid_remove()
        self._aggiorna_controlli()

    def _aggiorna_controlli(self) -> None:
        """Durante il calcolo blocca file e algoritmo, a cui si riferirà il risultato."""
        in_corso = self._coda is not None
        self.campo_file.configure(state="readonly" if in_corso else "normal")
        self.bottone_sfoglia.configure(state="disabled" if in_corso else "normal")
        self.scelta_algoritmo.configure(state="disabled" if in_corso else "readonly")
        self.bottone_calcola.configure(
            state="disabled" if in_corso else "normal",
            text=self.app.t("hash.calcolo" if in_corso else "hash.calcola"),
        )

    def _segnala_errore(self, errore: Exception) -> None:
        percorso, _ = self._dati()
        if isinstance(errore, FileNotFoundError):
            self._mostra_errore("errore.file_non_trovato", percorso=percorso)
        elif isinstance(errore, OSError):
            self._mostra_errore(
                "errore.lettura", percorso=percorso, dettaglio=self._dettaglio(errore)
            )
        else:
            self._mostra_errore("errore.imprevisto", dettaglio=self._dettaglio(errore))

    # ---------------------------------------------------
    # verifica

    def _confronta(self, *_: str) -> None:
        risultato = self.risultato_var.get()
        atteso = self.atteso_var.get().strip()
        if risultato and atteso:
            self._esito = verifica_hash(risultato, atteso)
        else:
            self._esito = None
        self._mostra_esito()

    def _mostra_esito(self) -> None:
        if self._esito is None:
            self.esito_label.configure(text="", style="TLabel")
            return
        chiave = "hash.esito_ok" if self._esito else "hash.esito_ko"
        stile = "EsitoOk.TLabel" if self._esito else "EsitoKo.TLabel"
        self.esito_label.configure(text=self.app.t(chiave), style=stile)

    # ---------------------------------------------------
    # appunti

    def _copia(self) -> None:
        risultato = self.risultato_var.get()
        if not risultato:
            messagebox.showwarning(
                self.app.t("dialogo.attenzione"), self.app.t("hash.nessun_hash")
            )
            return

        self.clipboard_clear()
        self.clipboard_append(risultato)

        if self._conferma_copia is not None:
            self.after_cancel(self._conferma_copia)
        self.bottone_copia.configure(text=self.app.t("hash.copiato"))
        self._conferma_copia = self.after(DURATA_CONFERMA_MS, self._ripristina_copia)

    def _ripristina_copia(self) -> None:
        self._conferma_copia = None
        self.bottone_copia.configure(text=self.app.t("hash.copia"))

    # ---------------------------------------------------
    # salvataggio

    def _salva(self) -> None:
        risultato = self.risultato_var.get()
        if self._calcolato is None or not risultato:
            messagebox.showwarning(
                self.app.t("dialogo.attenzione"), self.app.t("hash.nessun_hash")
            )
            return
        sorgente = self._calcolato[0]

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

        if stesso_file(sorgente, output_path):
            self._mostra_errore("errore.stesso_file", percorso=output_path)
            return

        try:
            salva_hash(risultato, output_path)
        except OSError as e:
            self._mostra_errore(
                "errore.scrittura", percorso=output_path, dettaglio=self._dettaglio(e)
            )
            return

        messagebox.showinfo(
            self.app.t("dialogo.salvato"),
            self.app.t("hash.salvato", percorso=output_path),
        )

    # ---------------------------------------------------
    # traduzione

    def aggiorna_testi(self) -> None:
        super().aggiorna_testi()
        self._aggiorna_controlli()
        self._mostra_esito()
