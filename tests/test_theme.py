"""Test delle palette dei temi (filefinger/theme.py)."""

import dataclasses
import re
import unittest

from filefinger.config import TEMA_DEFAULT, TEMI_SUPPORTATI
from filefinger.theme import PALETTE, Palette

COLORE_ESADECIMALE = re.compile(r"#[0-9a-fA-F]{6}")


class TestPalette(unittest.TestCase):
    def test_ogni_tema_dichiarato_ha_una_palette(self) -> None:
        self.assertEqual(set(TEMI_SUPPORTATI), set(PALETTE))

    def test_il_tema_predefinito_esiste(self) -> None:
        self.assertIn(TEMA_DEFAULT, PALETTE)

    def test_tutti_i_colori_sono_esadecimali_validi(self) -> None:
        for nome, palette in PALETTE.items():
            for campo in dataclasses.fields(Palette):
                with self.subTest(tema=nome, colore=campo.name):
                    valore = getattr(palette, campo.name)
                    self.assertRegex(valore, COLORE_ESADECIMALE)

    def test_testo_e_sfondo_non_coincidono(self) -> None:
        """Un testo dello stesso colore dello sfondo sarebbe invisibile."""
        for nome, palette in PALETTE.items():
            with self.subTest(tema=nome):
                self.assertNotEqual(palette.testo, palette.sfondo)
                self.assertNotEqual(palette.testo_tenue, palette.sfondo)
                self.assertNotEqual(palette.campo_testo, palette.campo_sfondo)
                self.assertNotEqual(palette.testo_accento, palette.accento)

    def test_esito_positivo_e_negativo_si_distinguono(self) -> None:
        for nome, palette in PALETTE.items():
            with self.subTest(tema=nome):
                self.assertNotEqual(palette.successo, palette.errore)


    def test_il_testo_tenue_si_legge_sullo_sfondo_della_sidebar(self) -> None:
        """È la combinazione usata dai pulsanti disabilitati."""
        for nome, palette in PALETTE.items():
            with self.subTest(tema=nome):
                self.assertNotEqual(palette.testo_tenue, palette.sfondo_sidebar)
                self.assertNotEqual(palette.testo_tenue, palette.testo)


if __name__ == "__main__":
    unittest.main()
