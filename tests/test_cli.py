"""Test dell'interfaccia a riga di comando (filefinger/cli.py)."""

import hashlib
import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from filefinger.cli import main

CONTENUTO = b"Filefinger: contenuto di prova per i test\n"
SHA256 = hashlib.sha256(CONTENUTO).hexdigest()


class BaseCli(unittest.TestCase):
    def setUp(self) -> None:
        temporanea = tempfile.TemporaryDirectory()
        self.addCleanup(temporanea.cleanup)
        self.cartella = Path(temporanea.name)
        self.file = self.cartella / "esempio.bin"
        self.file.write_bytes(CONTENUTO)

    def esegui(self, *argomenti: str) -> tuple[int, str, str]:
        """Lancia la CLI catturandone codice di uscita, stdout e stderr."""
        uscita, errori = io.StringIO(), io.StringIO()
        with redirect_stdout(uscita), redirect_stderr(errori):
            codice = main([str(self.file), *argomenti])
        return codice, uscita.getvalue(), errori.getvalue()


class TestCalcolo(BaseCli):
    def test_stampa_l_hash_ed_esce_con_zero(self) -> None:
        codice, uscita, _ = self.esegui()
        self.assertEqual(codice, 0)
        self.assertIn(SHA256, uscita)
        self.assertIn("SHA256:", uscita)

    def test_algoritmo_selezionabile(self) -> None:
        codice, uscita, _ = self.esegui("-c", "md5")
        self.assertEqual(codice, 0)
        self.assertIn(hashlib.md5(CONTENUTO).hexdigest(), uscita)
        self.assertIn("MD5:", uscita)

    def test_algoritmo_sconosciuto_rifiutato_da_argparse(self) -> None:
        with self.assertRaises(SystemExit) as contesto, redirect_stderr(io.StringIO()):
            main([str(self.file), "-c", "sha3"])
        self.assertEqual(contesto.exception.code, 2)

    def test_file_inesistente(self) -> None:
        uscita, errori = io.StringIO(), io.StringIO()
        with redirect_stdout(uscita), redirect_stderr(errori):
            codice = main([str(self.cartella / "manca.bin")])
        self.assertEqual(codice, 1)
        self.assertIn("Errore:", errori.getvalue())
        self.assertEqual(uscita.getvalue(), "")


class TestSalvataggio(BaseCli):
    def test_scrive_il_file_di_output(self) -> None:
        destinazione = self.cartella / "hash.txt"
        codice, uscita, _ = self.esegui("-o", str(destinazione))
        self.assertEqual(codice, 0)
        self.assertEqual(destinazione.read_text(), f"{SHA256}\n")
        self.assertIn("Hash salvato in:", uscita)

    def test_percorso_di_output_non_valido(self) -> None:
        codice, _, errori = self.esegui("-o", str(self.cartella / "manca" / "h.txt"))
        self.assertEqual(codice, 1)
        self.assertIn("Errore:", errori)


class TestVerifica(BaseCli):
    def test_hash_corrispondente_esce_con_zero(self) -> None:
        codice, uscita, _ = self.esegui("-v", SHA256)
        self.assertEqual(codice, 0)
        self.assertIn("corrisponde", uscita)

    def test_confronto_insensibile_alle_maiuscole(self) -> None:
        codice, _, _ = self.esegui("-v", SHA256.upper())
        self.assertEqual(codice, 0)

    def test_hash_diverso_esce_con_uno(self) -> None:
        codice, uscita, _ = self.esegui("-v", "0" * 64)
        self.assertEqual(codice, 1)
        self.assertIn("NON corrisponde", uscita)

    def test_l_hash_viene_stampato_anche_quando_non_corrisponde(self) -> None:
        _, uscita, _ = self.esegui("-v", "0" * 64)
        self.assertIn(SHA256, uscita)

    def test_il_salvataggio_avviene_anche_se_la_verifica_fallisce(self) -> None:
        destinazione = self.cartella / "hash.txt"
        codice, _, _ = self.esegui("-o", str(destinazione), "-v", "0" * 64)
        self.assertEqual(codice, 1)
        self.assertEqual(destinazione.read_text(), f"{SHA256}\n")


if __name__ == "__main__":
    unittest.main()
