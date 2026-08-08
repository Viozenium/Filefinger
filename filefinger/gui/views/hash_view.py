"""Vista di calcolo dell'hash."""

import queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from filefinger.core import (
    ALGORITMI_SUPPORTATI,
    calcola_hash,
    salva_hash,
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
        ttk.Entry(frame_file, textvariable=self.filepath_var).grid(
            row=0, column=0, sticky="ew"
        )
        self._reg(
            ttk.Button(frame_file, command=self._scegli_file), "hash.sfoglia"
        ).grid(row=0, column=1, padx=(8, 0))

        frame_algo = ttk.Frame(self)
        frame_algo.grid(row=3, column=0, sticky="w", pady=(0, 12))
        self._reg(ttk.Label(frame_algo), "hash.algoritmo").pack(side="left")
        ttk.Combobox(
            frame_algo,
            textvariable=self.algoritmo_var,
            values=list(ALGORITMI_SUPPORTATI.keys()),
            state="readonly",
            width=12,
        ).pack(side="left", padx=(8, 0))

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

    # ---------------------------------------------------
    # selezione file

    def _scegli_file(self) -> None:
        percorso = filedialog.askopenfilename(title=self.app.t("hash.dialogo_file"))
        if percorso:
            self.filepath_var.set(percorso)
            self._azzera_risultato()

    def _azzera_risultato(self) -> None:
        self.risultato_var.set("")
        self._esito = None
        self._mostra_esito()

    # ---------------------------------------------------
    # calcolo in background

    def _calcola(self) -> None:
        if self._coda is not None:  # calcolo già in corso
            return

        filepath = self.filepath_var.get()
        if not filepath:
            messagebox.showwarning(
                self.app.t("dialogo.attenzione"), self.app.t("hash.nessun_file")
            )
            return

        self._azzera_risultato()
        self._coda = queue.Queue()
        self.progresso_var.set(0)
        self.barra.grid()
        self.bottone_calcola.configure(
            state="disabled", text=self.app.t("hash.calcolo")
        )

        threading.Thread(
            target=self._lavora,
            args=(filepath, self.algoritmo_var.get(), self._coda),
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
        except (FileNotFoundError, OSError, ValueError) as e:
            coda.put(("errore", str(e)))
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
                    messagebox.showerror(self.app.t("dialogo.errore"), messaggio[1])
                    return

                elif messaggio[0] == "fine":
                    self._termina_calcolo()
                    self.risultato_var.set(messaggio[1])
                    self._confronta()
                    return
        except queue.Empty:
            pass

        self.after(INTERVALLO_POLL_MS, self._controlla_coda)

    def _termina_calcolo(self) -> None:
        self._coda = None
        self.barra.grid_remove()
        self.bottone_calcola.configure(state="normal", text=self.app.t("hash.calcola"))

    # ---------------------------------------------------
    # verifica

    def _confronta(self) -> None:
        atteso = self.atteso_var.get().strip()
        if not atteso:
            self._esito = None
        else:
            self._esito = verifica_hash(self.risultato_var.get(), atteso)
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

    # ---------------------------------------------------
    # traduzione

    def aggiorna_testi(self) -> None:
        super().aggiorna_testi()
        self._mostra_esito()
