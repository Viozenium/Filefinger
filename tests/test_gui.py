"""Test dell'interfaccia grafica.

I test vengono saltati automaticamente dove tkinter non può aprire una finestra
(per esempio su un server senza display).
"""

import hashlib
import tempfile
import time
import unittest
from pathlib import Path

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


# Una sola finestra per tutto il modulo, aprirne e chiuderne una per ogni test fa terminare Tcl con "async handler deleted by the wrong thread".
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

    def test_copia_negli_appunti(self) -> None:
        self.vista._calcola()
        self.attendi_risultato(self.vista)
        self.vista._copia()
        self.app.update()
        self.assertEqual(self.app.clipboard_get(), SHA256)

    def test_la_copia_conferma_e_poi_ripristina_il_testo(self) -> None:
        self.vista._calcola()
        self.attendi_risultato(self.vista)

        self.vista._copia()
        self.assertEqual(str(self.vista.bottone_copia.cget("text")), "Copiato!")

        self.vista._ripristina_copia()
        self.assertEqual(str(self.vista.bottone_copia.cget("text")), "Copia")


if __name__ == "__main__":
    unittest.main()
