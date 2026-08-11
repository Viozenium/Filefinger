"""Test della logica di hashing (filefinger/core.py)."""

import hashlib
import tempfile
import unittest
from pathlib import Path

from filefinger.core import (
    ALGORITMI_SUPPORTATI,
    CHUNK_SIZE,
    calcola_hash,
    salva_hash,
    verifica_hash,
)

CONTENUTO = b"Filefinger: contenuto di prova per i test\n"


class BaseConFileTemporaneo(unittest.TestCase):
    def setUp(self) -> None:
        temporanea = tempfile.TemporaryDirectory()
        self.addCleanup(temporanea.cleanup)
        self.cartella = Path(temporanea.name)
        self.file = self.cartella / "esempio.bin"
        self.file.write_bytes(CONTENUTO)


class TestCalcolaHash(BaseConFileTemporaneo):
    def test_ogni_algoritmo_coincide_con_hashlib(self) -> None:
        for nome, costruttore in ALGORITMI_SUPPORTATI.items():
            with self.subTest(algoritmo=nome):
                self.assertEqual(
                    calcola_hash(str(self.file), nome),
                    costruttore(CONTENUTO).hexdigest(),
                )

    def test_algoritmo_predefinito_e_sha256(self) -> None:
        self.assertEqual(
            calcola_hash(str(self.file)),
            hashlib.sha256(CONTENUTO).hexdigest(),
        )

    def test_risultato_indipendente_dalla_dimensione_dei_blocchi(self) -> None:
        """La lettura a chunk non deve influenzare l'hash prodotto."""
        atteso = hashlib.sha256(CONTENUTO).hexdigest()
        for dimensione in (1, 7, 4096, CHUNK_SIZE, CHUNK_SIZE * 4):
            with self.subTest(chunk_size=dimensione):
                self.assertEqual(
                    calcola_hash(str(self.file), chunk_size=dimensione), atteso
                )

    def test_file_vuoto(self) -> None:
        vuoto = self.cartella / "vuoto.bin"
        vuoto.touch()
        self.assertEqual(calcola_hash(str(vuoto)), hashlib.sha256(b"").hexdigest())

    def test_file_inesistente(self) -> None:
        with self.assertRaises(FileNotFoundError) as contesto:
            calcola_hash(str(self.cartella / "manca.bin"))
        self.assertIn("manca.bin", str(contesto.exception))

    def test_una_cartella_non_e_un_file(self) -> None:
        with self.assertRaises(FileNotFoundError):
            calcola_hash(str(self.cartella))

    def test_algoritmo_non_supportato(self) -> None:
        with self.assertRaises(ValueError) as contesto:
            calcola_hash(str(self.file), "sha3")
        self.assertIn("sha3", str(contesto.exception))


class TestAvanzamento(BaseConFileTemporaneo):
    def setUp(self) -> None:
        super().setUp()
        self.dimensione = 10 * 1024
        self.blocco = 1024
        self.file.write_bytes(b"x" * self.dimensione)
        self.chiamate: list[tuple[int, int]] = []

    def _calcola(self) -> str:
        return calcola_hash(
            str(self.file),
            chunk_size=self.blocco,
            progresso=lambda fatti, totale: self.chiamate.append((fatti, totale)),
        )

    def test_una_chiamata_per_blocco_letto(self) -> None:
        self._calcola()
        self.assertEqual(len(self.chiamate), self.dimensione // self.blocco)

    def test_avanzamento_monotono_fino_al_totale(self) -> None:
        self._calcola()
        elaborati = [fatti for fatti, _ in self.chiamate]
        self.assertEqual(elaborati, sorted(elaborati))
        self.assertEqual(self.chiamate[-1], (self.dimensione, self.dimensione))

    def test_totale_sempre_uguale_alla_dimensione_del_file(self) -> None:
        self._calcola()
        self.assertTrue(all(totale == self.dimensione for _, totale in self.chiamate))

    def test_file_vuoto_non_produce_avanzamento(self) -> None:
        """Senza blocchi da leggere il callback non viene mai invocato."""
        self.file.write_bytes(b"")
        self._calcola()
        self.assertEqual(self.chiamate, [])

    def test_il_callback_e_facoltativo(self) -> None:
        self.assertTrue(calcola_hash(str(self.file)))


class TestVerificaHash(unittest.TestCase):
    HASH = "047367ad8b25631769ee51344fff242ff7071e8d230c652bddf7ed4b6456da9f"

    def test_identici(self) -> None:
        self.assertTrue(verifica_hash(self.HASH, self.HASH))

    def test_ignora_maiuscole(self) -> None:
        self.assertTrue(verifica_hash(self.HASH, self.HASH.upper()))

    def test_ignora_spazi_ai_bordi(self) -> None:
        self.assertTrue(verifica_hash(self.HASH, f"  {self.HASH}\n"))

    def test_diversi(self) -> None:
        self.assertFalse(verifica_hash(self.HASH, "0" * 64))

    def test_stringa_vuota(self) -> None:
        self.assertFalse(verifica_hash(self.HASH, ""))


class TestSalvaHash(BaseConFileTemporaneo):
    def test_scrive_l_hash_seguito_da_a_capo(self) -> None:
        destinazione = self.cartella / "hash.txt"
        salva_hash("abc123", str(destinazione))
        self.assertEqual(destinazione.read_text(), "abc123\n")

    def test_sovrascrive_un_file_esistente(self) -> None:
        destinazione = self.cartella / "hash.txt"
        destinazione.write_text("vecchio contenuto\n")
        salva_hash("nuovo", str(destinazione))
        self.assertEqual(destinazione.read_text(), "nuovo\n")

    def test_cartella_inesistente(self) -> None:
        destinazione = self.cartella / "manca" / "hash.txt"
        with self.assertRaises(OSError) as contesto:
            salva_hash("abc123", str(destinazione))
        self.assertIn("hash.txt", str(contesto.exception))


if __name__ == "__main__":
    unittest.main()
