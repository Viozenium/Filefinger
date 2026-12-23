"""Test della logica di hashing (filefinger/core.py)."""

import hashlib
import tempfile
import unittest
from pathlib import Path

import filefinger
from filefinger.core import (
    ALGORITMI_SUPPORTATI,
    CHUNK_SIZE,
    calcola_hash,
    estrai_hash,
    pulisci_percorso,
    salva_hash,
    stesso_file,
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

    def test_dimensione_dei_blocchi_non_valida(self) -> None:
        """Con 0 non si leggerebbe nulla e l'hash sarebbe quello del file vuoto."""
        for dimensione in (0, -1):
            with self.subTest(chunk_size=dimensione), self.assertRaises(ValueError):
                calcola_hash(str(self.file), chunk_size=dimensione)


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

    def test_formati_degli_strumenti_comuni(self) -> None:
        for testo in (
            f"{self.HASH}  file.bin",  # sha256sum
            f"{self.HASH} *un file.bin",  # sha256sum, modalità binaria
            f"\\{self.HASH} *C:\\\\cartella\\\\file.bin",  # sha256sum, percorso con \\
            f"SHA256 (un file (1).bin) = {self.HASH}",  # sha256sum --tag
            f"SHA2-256(file.bin)= {self.HASH}",  # openssl
            f"SHA256: {self.HASH}",  # Filefinger
            f"sha256:{self.HASH}",  # GitHub, Docker
            f"Hash      : {self.HASH.upper()}",  # Get-FileHash | Format-List
            f"SHA256          {self.HASH.upper()}       C:\\file.bin",  # Get-FileHash
        ):
            with self.subTest(testo=testo):
                self.assertTrue(verifica_hash(self.HASH, f" {testo}\n"))
                self.assertFalse(verifica_hash("0" * 64, testo))

    def test_un_hash_nel_nome_del_file_non_vale_come_atteso(self) -> None:
        """Il file corretto ha un altro hash: qui la corrispondenza sarebbe falsa."""
        altro = "0" * 64
        for testo in (
            f"{altro}  {self.HASH}",
            f"{altro} *{self.HASH}.bin",
            f"SHA256 ({self.HASH}) = {altro}",
            f"SHA256 (x) = {self.HASH}) = {altro}",
            f"SHA256: {altro} {self.HASH}",
        ):
            with self.subTest(testo=testo):
                self.assertFalse(verifica_hash(self.HASH, testo))
                self.assertTrue(verifica_hash(altro, testo))

    def test_testi_ambigui_non_corrispondono(self) -> None:
        altro = "0" * 64
        for testo in (
            f"{self.HASH}\n{altro}",
            f"{self.HASH}  a.bin\n{altro}  b.bin",
            f"file.bin {self.HASH}",
            f"{self.HASH}0",
            self.HASH[:-1],
        ):
            with self.subTest(testo=testo):
                self.assertFalse(verifica_hash(self.HASH, testo))

    def test_un_formato_sconosciuto_resta_com_e(self) -> None:
        self.assertEqual(estrai_hash("  Non un hash "), "non un hash")


class TestVersione(unittest.TestCase):
    def test_pyproject_e_pacchetto_coincidono(self) -> None:
        pyproject = Path(filefinger.__file__).resolve().parent.parent / "pyproject.toml"
        self.assertIn(
            f'version = "{filefinger.__version__}"\n', pyproject.read_text(encoding="utf-8")
        )


class TestPulisciPercorso(unittest.TestCase):
    def test_toglie_le_virgolette_di_copia_come_percorso(self) -> None:
        for testo in ('"C:\\un file.bin"', ' "C:\\un file.bin"\n'):
            with self.subTest(testo=testo):
                self.assertEqual(pulisci_percorso(testo), "C:\\un file.bin")
        self.assertEqual(pulisci_percorso('""'), "")

    def test_lascia_invariati_gli_altri_percorsi(self) -> None:
        for testo in ("", '"', "C:\\un file.bin", '"solo inizio', " spazi ", "'apici'"):
            with self.subTest(testo=testo):
                self.assertEqual(pulisci_percorso(testo), testo)


class TestStessoFile(BaseConFileTemporaneo):
    def test_percorsi_diversi_per_lo_stesso_file(self) -> None:
        contorto = self.cartella / "." / ".." / self.cartella.name / self.file.name
        self.assertTrue(stesso_file(str(self.file), str(contorto)))

    def test_file_diversi_con_lo_stesso_contenuto(self) -> None:
        copia = self.cartella / "copia.bin"
        copia.write_bytes(CONTENUTO)
        self.assertFalse(stesso_file(str(self.file), str(copia)))

    def test_percorso_inesistente_o_vuoto(self) -> None:
        for altro in (str(self.cartella / "manca.bin"), ""):
            with self.subTest(percorso=altro):
                self.assertFalse(stesso_file(str(self.file), altro))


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
