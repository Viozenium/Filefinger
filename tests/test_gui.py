"""Test dell'interfaccia grafica.

I test vengono saltati automaticamente dove tkinter non può aprire una finestra
(per esempio su un server senza display).
"""

import hashlib
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from filefinger.config import Impostazioni, _leggi_env

CONTENUTO = b"Filefinger: contenuto di prova per i test\n"
SHA256 = hashlib.sha256(CONTENUTO).hexdigest()
TIMEOUT_CALCOLO = 30


def _grafica_disponibile() -> bool:
    try:
        import tkinter

        finestra = tkinter.Tk()
        finestra.destroy()
    except Exception:
        return False
    return True


# Una sola finestra per tutto il modulo, aprirne e chiuderne una per ogni test
# fa terminare Tcl con "async handler deleted by the wrong thread".
_app = None
_cartella_app = None


def setUpModule() -> None:
    global _app, _cartella_app
    if not _grafica_disponibile():
        return
    from filefinger.gui.app import FilefingerApp

    _cartella_app = tempfile.TemporaryDirectory()
    _app = FilefingerApp(
        impostazioni=Impostazioni(env_path=Path(_cartella_app.name) / ".env")
    )


def tearDownModule() -> None:
    global _app, _cartella_app
    if _app is not None:
        _app.destroy()
        _app = None
    if _cartella_app is not None:
        _cartella_app.cleanup()
        _cartella_app = None


@unittest.skipUnless(_grafica_disponibile(), "nessun display disponibile")
class BaseGui(unittest.TestCase):
    def setUp(self) -> None:
        temporanea = tempfile.TemporaryDirectory()
        self.addCleanup(temporanea.cleanup)
        self.cartella = Path(temporanea.name)
        self.env = self.cartella / ".env"
        self.file = self.cartella / "esempio.bin"
        self.file.write_bytes(CONTENUTO)

        self.app = _app
        self.attendi_fine_calcolo()

        # Stato di partenza uguale per ogni test, dato che la finestra è condivisa.
        self.app.impostazioni = Impostazioni(env_path=self.env)
        self.app.viste["impostazioni"]._salvate = False

        # Una finestra di dialogo vera bloccherebbe i test in attesa di un clic.
        self.dialoghi: list[tuple[str, str]] = []
        for nome in ("showerror", "showwarning", "showinfo"):
            finto = mock.patch(
                f"tkinter.messagebox.{nome}",
                lambda _titolo, testo, tipo=nome: self.dialoghi.append((tipo, testo)),
            )
            finto.start()
            self.addCleanup(finto.stop)

        self.app.cambia_lingua("it", persisti=False)
        self.app.cambia_tema("chiaro", persisti=False)
        self.app.mostra_vista("hash")

        vista = self.app.viste["hash"]
        vista.filepath_var.set("")
        vista.atteso_var.set("")
        vista.algoritmo_var.set("sha256")
        vista._azzera_risultato()
        self.app.update()

    def attendi_fine_calcolo(self) -> None:
        """Evita che un calcolo ancora in corso si trascini nel test successivo."""
        vista = self.app.viste["hash"]
        scadenza = time.monotonic() + TIMEOUT_CALCOLO
        while vista._coda is not None and time.monotonic() < scadenza:
            self.app.update()
            time.sleep(0.01)

    def attendi_risultato(self, vista) -> str:
        """Fa girare il main loop finché il thread di calcolo non consegna l'hash."""
        scadenza = time.monotonic() + TIMEOUT_CALCOLO
        while not vista.risultato_var.get() and time.monotonic() < scadenza:
            self.app.update()
            time.sleep(0.01)
        return vista.risultato_var.get()


class TestNavigazione(BaseGui):
    def test_le_tre_viste_esistono(self) -> None:
        self.assertEqual(set(self.app.viste), {"hash", "impostazioni", "info"})

    def test_all_avvio_e_selezionato_il_calcolo_hash(self) -> None:
        self.assertEqual(self.app.vista_var.get(), "hash")

    def test_cambio_vista(self) -> None:
        for nome in ("impostazioni", "info", "hash"):
            with self.subTest(vista=nome):
                self.app.mostra_vista(nome)
                self.app.update()
                self.assertEqual(self.app.vista_var.get(), nome)

    def test_solo_la_vista_attiva_e_raggiungibile(self) -> None:
        """Le viste nascoste non devono ricevere il focus con Tab."""
        for nome in ("impostazioni", "info", "hash"):
            with self.subTest(vista=nome):
                self.app.mostra_vista(nome)
                self.app.update()
                visibili = [
                    altra for altra, vista in self.app.viste.items() if vista.winfo_ismapped()
                ]
                self.assertEqual(visibili, [nome])


class TestIcona(BaseGui):
    def test_il_file_contiene_le_misure_usate_da_windows(self) -> None:
        from filefinger.gui.app import ICONA

        dati = ICONA.read_bytes()
        self.assertEqual(dati[:4], b"\x00\x00\x01\x00")  # firma del formato .ico
        larghezze = {dati[6 + 16 * i] or 256 for i in range(dati[4])}
        self.assertLessEqual({16, 24, 32, 48, 256}, larghezze)

    def test_senza_icona_la_finestra_funziona_comunque(self) -> None:
        with mock.patch("filefinger.gui.app.ICONA", self.cartella / "manca.ico"):
            self.app._imposta_icona()


class TestLingua(BaseGui):
    def _testi_sidebar(self) -> list[str]:
        return [str(voce.cget("text")) for voce, _ in self.app._voci_sidebar]

    def test_sidebar_in_italiano(self) -> None:
        self.assertEqual(
            self._testi_sidebar(), ["Calcolo hash", "Impostazioni", "Informazioni"]
        )

    def test_il_cambio_lingua_aggiorna_la_sidebar(self) -> None:
        self.app.cambia_lingua("en")
        self.app.update()
        self.assertEqual(
            self._testi_sidebar(), ["Hash calculation", "Settings", "About"]
        )

    def test_il_cambio_lingua_aggiorna_anche_le_viste(self) -> None:
        self.app.cambia_lingua("en")
        self.app.update()
        etichette = [
            str(widget.cget("text"))
            for widget, _ in self.app.viste["hash"]._traducibili
        ]
        self.assertIn("Compute hash", etichette)

    def test_la_lingua_viene_salvata(self) -> None:
        self.app.cambia_lingua("en")
        self.assertEqual(_leggi_env(self.env)["FILEFINGER_LINGUA"], "en")

    def test_durante_il_calcolo_il_pulsante_non_torna_a_calcola(self) -> None:
        vista = self.app.viste["hash"]
        vista.filepath_var.set(str(self.file))
        vista._calcola()
        self.app.cambia_lingua("en")
        self.assertEqual(str(vista.bottone_calcola.cget("text")), "Computing...")
        self.attendi_risultato(vista)
        self.assertEqual(str(vista.bottone_calcola.cget("text")), "Compute hash")


class TestTema(BaseGui):
    def test_il_tema_cambia_i_colori_applicati(self) -> None:
        self.app.cambia_tema("scuro")
        self.app.update()
        scuro = self.app.style.lookup("TFrame", "background")

        self.app.cambia_tema("chiaro")
        self.app.update()
        self.assertNotEqual(self.app.style.lookup("TFrame", "background"), scuro)

    def test_il_tema_viene_salvato(self) -> None:
        self.app.cambia_tema("neutro")
        self.assertEqual(_leggi_env(self.env)["FILEFINGER_TEMA"], "neutro")

    def test_tema_sconosciuto_non_fa_crollare_l_applicazione(self) -> None:
        self.app.cambia_tema("fucsia", persisti=False)
        self.app.update()
        self.assertTrue(self.app.style.lookup("TFrame", "background"))


    def test_la_tendina_gia_aperta_segue_il_tema(self) -> None:
        from filefinger.theme import PALETTE

        combobox = self.app.viste["hash"].scelta_algoritmo
        tendina = self.app.tk.call("ttk::combobox::PopdownWindow", combobox)
        for tema in ("scuro", "neutro", "chiaro"):
            with self.subTest(tema=tema):
                self.app.cambia_tema(tema, persisti=False)
                sfondo = self.app.tk.call(f"{tendina}.f.l", "cget", "-background")
                self.assertEqual(str(sfondo), PALETTE[tema].campo_sfondo)

    def test_il_rilievo_dei_bordi_segue_il_tema(self) -> None:
        """Con i colori predefiniti di 'clam' i bordi sarebbero bianchi sul tema scuro."""
        from filefinger.theme import PALETTE

        self.app.cambia_tema("scuro", persisti=False)
        sfondi = {
            "TButton": PALETTE["scuro"].sfondo_sidebar,
            "Sidebar.Toolbutton": PALETTE["scuro"].sfondo_sidebar,
            "TEntry": PALETTE["scuro"].campo_sfondo,
            "TCombobox": PALETTE["scuro"].campo_sfondo,
        }
        for stile, sfondo in sfondi.items():
            for opzione in ("lightcolor", "darkcolor"):
                with self.subTest(stile=stile, opzione=opzione):
                    self.assertEqual(self.app.style.lookup(stile, opzione), sfondo)

    def test_le_opzioni_dei_radiobutton_esistono_nel_tema(self) -> None:
        """Un'opzione col nome sbagliato viene ignorata da ttk senza errori."""
        from filefinger.theme import PALETTE

        elemento = self.app.style.element_options("Radiobutton.indicator")
        for opzione in ("indicatorbackground", "indicatorforeground"):
            self.assertIn(opzione, elemento)
        self.app.cambia_tema("scuro", persisti=False)
        self.assertEqual(
            self.app.style.lookup("TRadiobutton", "indicatorbackground"),
            PALETTE["scuro"].campo_sfondo,
        )


class TestImpostazioni(BaseGui):
    def setUp(self) -> None:
        super().setUp()
        self.vista = self.app.viste["impostazioni"]
        self.vista.tema_var.set("chiaro")
        self.vista.lingua_var.set("it")

    def _stato(self) -> str:
        return str(self.vista.stato_label.cget("text"))

    def test_lo_stato_compare_solo_dopo_un_salvataggio(self) -> None:
        self.assertEqual(self._stato(), "")
        self.vista.tema_var.set("scuro")
        self.vista._cambia_tema()
        self.assertIn(str(self.env), self._stato())

    def test_se_il_salvataggio_fallisce_tutto_resta_com_era(self) -> None:
        ostacolo = self.cartella / "ostacolo"
        ostacolo.write_text("sono un file, non una cartella")
        self.app.impostazioni.env_path = ostacolo / ".env"
        sfondo = self.app.style.lookup("TFrame", "background")

        self.vista.tema_var.set("scuro")
        self.vista._cambia_tema()
        self.vista.lingua_var.set("en")
        self.vista._cambia_lingua()

        self.assertEqual([tipo for tipo, _ in self.dialoghi], ["showerror"] * 2)
        self.assertEqual(self._stato(), "")
        self.assertEqual(self.vista.tema_var.get(), "chiaro")
        self.assertEqual(self.vista.lingua_var.get(), "it")
        self.assertEqual(self.app.impostazioni.tema, "chiaro")
        self.assertEqual(self.app.impostazioni.lingua, "it")
        self.assertEqual(self.app.style.lookup("TFrame", "background"), sfondo)
        self.assertEqual(self.app.t("nav.info"), "Informazioni")


class TestCalcoloHash(BaseGui):
    def setUp(self) -> None:
        super().setUp()
        self.vista = self.app.viste["hash"]
        self.vista.filepath_var.set(str(self.file))

    def test_il_calcolo_mostra_l_hash_corretto(self) -> None:
        self.vista._calcola()
        self.assertEqual(self.attendi_risultato(self.vista), SHA256)

    def test_il_calcolo_non_blocca_il_chiamante(self) -> None:
        inizio = time.perf_counter()
        self.vista._calcola()
        self.assertLess(time.perf_counter() - inizio, 0.5)
        self.attendi_risultato(self.vista)

    def test_durante_il_calcolo_il_pulsante_e_disabilitato(self) -> None:
        self.vista._calcola()
        self.assertTrue(self.vista.bottone_calcola.instate(["disabled"]))
        self.attendi_risultato(self.vista)

    def test_a_fine_calcolo_lo_stato_viene_ripristinato(self) -> None:
        self.vista._calcola()
        self.attendi_risultato(self.vista)
        self.app.update()
        self.assertFalse(self.vista.bottone_calcola.instate(["disabled"]))
        self.assertFalse(self.vista.barra.winfo_ismapped())

    def test_durante_il_calcolo_file_e_algoritmo_sono_bloccati(self) -> None:
        """Altrimenti l'hash di un file comparirebbe accanto al nome di un altro."""
        self.vista._calcola()
        with mock.patch("tkinter.filedialog.askopenfilename") as dialogo:
            self.vista.bottone_sfoglia.invoke()
        dialogo.assert_not_called()
        self.assertTrue(self.vista.campo_file.instate(["readonly"]))
        self.assertTrue(self.vista.scelta_algoritmo.instate(["disabled"]))

        self.attendi_risultato(self.vista)
        self.assertFalse(self.vista.campo_file.instate(["readonly"]))
        self.assertFalse(self.vista.bottone_sfoglia.instate(["disabled"]))
        self.assertFalse(self.vista.scelta_algoritmo.instate(["disabled"]))
        self.assertTrue(self.vista.scelta_algoritmo.instate(["readonly"]))

    def test_cambiare_file_o_algoritmo_azzera_il_risultato(self) -> None:
        for variabile, valore in (
            (self.vista.filepath_var, "altro.bin"),
            (self.vista.algoritmo_var, "md5"),
        ):
            with self.subTest(valore=valore):
                self.vista.filepath_var.set(str(self.file))
                self.vista.algoritmo_var.set("sha256")
                self.vista.atteso_var.set(SHA256)
                self.vista._calcola()
                self.attendi_risultato(self.vista)
                self.assertIs(self.vista._esito, True)

                variabile.set(valore)
                self.assertEqual(self.vista.risultato_var.get(), "")
                self.assertIsNone(self.vista._esito)

    def test_ogni_eccezione_del_thread_sblocca_la_vista(self) -> None:
        for errore in (OSError("rotto"), MemoryError(), RuntimeError("strano")):
            with self.subTest(errore=errore):
                self.dialoghi.clear()
                with mock.patch(
                    "filefinger.gui.views.hash_view.calcola_hash", side_effect=errore
                ):
                    self.vista._calcola()
                    self.attendi_fine_calcolo()
                self.assertIsNone(self.vista._coda)
                self.assertFalse(self.vista.bottone_calcola.instate(["disabled"]))
                self.assertEqual([tipo for tipo, _ in self.dialoghi], ["showerror"])

    def test_gli_errori_seguono_la_lingua(self) -> None:
        self.vista.filepath_var.set("manca.bin")
        self.app.cambia_lingua("en")
        self.vista._calcola()
        self.attendi_fine_calcolo()
        self.assertEqual(self.dialoghi, [("showerror", "File not found: manca.bin")])

    def test_percorso_tra_virgolette(self) -> None:
        """È quello che incolla "Copia come percorso" di Windows."""
        self.vista.filepath_var.set(f'"{self.file}"')
        self.vista._calcola()
        self.assertEqual(self.attendi_risultato(self.vista), SHA256)

        with mock.patch(
            "tkinter.filedialog.asksaveasfilename", return_value=str(self.file)
        ):
            self.vista._salva()
        self.assertEqual(self.file.read_bytes(), CONTENUTO)

    def test_ogni_algoritmo_selezionabile(self) -> None:
        for nome in ("md5", "sha512", "blake2b"):
            with self.subTest(algoritmo=nome):
                self.vista._azzera_risultato()
                self.vista.algoritmo_var.set(nome)
                self.vista._calcola()
                atteso = hashlib.new(nome, CONTENUTO).hexdigest()
                self.assertEqual(self.attendi_risultato(self.vista), atteso)


class TestVerificaEAppunti(BaseGui):
    def setUp(self) -> None:
        super().setUp()
        self.vista = self.app.viste["hash"]
        self.vista.filepath_var.set(str(self.file))

        # Appunti finti: quelli veri contengono dati di chi lancia i test.
        self.appunti = ""

        def aggiungi(testo: str) -> None:
            self.appunti += testo

        def svuota() -> None:
            self.appunti = ""

        for nome, finto in (("clipboard_clear", svuota), ("clipboard_append", aggiungi)):
            sostituzione = mock.patch.object(self.vista, nome, finto)
            sostituzione.start()
            self.addCleanup(sostituzione.stop)

    def test_senza_hash_atteso_non_viene_mostrato_alcun_esito(self) -> None:
        self.vista._calcola()
        self.attendi_risultato(self.vista)
        self.assertIsNone(self.vista._esito)
        self.assertEqual(str(self.vista.esito_label.cget("text")), "")

    def test_esito_positivo(self) -> None:
        self.vista.atteso_var.set(SHA256.upper())
        self.vista._calcola()
        self.attendi_risultato(self.vista)
        self.assertIs(self.vista._esito, True)
        self.assertEqual(str(self.vista.esito_label.cget("style")), "EsitoOk.TLabel")

    def test_esito_negativo(self) -> None:
        self.vista.atteso_var.set("0" * 64)
        self.vista._calcola()
        self.attendi_risultato(self.vista)
        self.assertIs(self.vista._esito, False)
        self.assertEqual(str(self.vista.esito_label.cget("style")), "EsitoKo.TLabel")

    def test_l_esito_segue_l_hash_atteso(self) -> None:
        self.vista._calcola()
        self.attendi_risultato(self.vista)
        for atteso, esito in (
            (SHA256, True),
            ("0" * 64, False),
            (f"{SHA256} *esempio.bin", True),
            ("", None),
        ):
            with self.subTest(atteso=atteso):
                self.vista.atteso_var.set(atteso)
                self.assertIs(self.vista._esito, esito)

    def test_copia_negli_appunti(self) -> None:
        self.vista._calcola()
        self.attendi_risultato(self.vista)
        self.vista._copia()
        self.assertEqual(self.appunti, SHA256)

    def test_la_copia_conferma_e_poi_ripristina_il_testo(self) -> None:
        self.vista._calcola()
        self.attendi_risultato(self.vista)

        self.vista._copia()
        self.assertEqual(str(self.vista.bottone_copia.cget("text")), "Copiato!")

        self.vista._ripristina_copia()
        self.assertEqual(str(self.vista.bottone_copia.cget("text")), "Copia")


class TestSalvataggio(BaseGui):
    def setUp(self) -> None:
        super().setUp()
        self.vista = self.app.viste["hash"]
        self.vista.filepath_var.set(str(self.file))
        self.vista._calcola()
        self.attendi_risultato(self.vista)

    def _salva_in(self, percorso: Path) -> None:
        with mock.patch(
            "tkinter.filedialog.asksaveasfilename", return_value=str(percorso)
        ):
            self.vista._salva()

    def test_scrive_l_hash(self) -> None:
        destinazione = self.cartella / "hash.txt"
        self._salva_in(destinazione)
        self.assertEqual(destinazione.read_text(), f"{SHA256}\n")
        self.assertEqual([tipo for tipo, _ in self.dialoghi], ["showinfo"])

    def test_non_sovrascrive_il_file_elaborato(self) -> None:
        self._salva_in(self.file)
        self.assertEqual(self.file.read_bytes(), CONTENUTO)
        self.assertEqual([tipo for tipo, _ in self.dialoghi], ["showerror"])

    def test_percorso_non_scrivibile(self) -> None:
        self._salva_in(self.cartella / "manca" / "hash.txt")
        self.assertEqual([tipo for tipo, _ in self.dialoghi], ["showerror"])


if __name__ == "__main__":
    unittest.main()
