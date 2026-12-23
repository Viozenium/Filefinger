"""Test delle traduzioni (filefinger/i18n.py)."""

import ast
import re
import unittest
from pathlib import Path

import filefinger
from filefinger.config import LINGUA_DEFAULT, LINGUE_SUPPORTATE
from filefinger.i18n import TRADUZIONI, Traduttore

PACCHETTO = Path(filefinger.__file__).resolve().parent
FORMA_CHIAVE = re.compile(r"[a-z][a-z0-9]*\.[a-z0-9_]+")


def _moduli() -> list[tuple[Path, ast.Module]]:
    """Codice del pacchetto, escluso il dizionario delle traduzioni.

    Senza escludere i18n.py ogni chiave risulterebbe "usata" solo perché
    compare nel dizionario stesso, e i controlli qui sotto sarebbero inutili.
    """
    return [
        (percorso, ast.parse(percorso.read_text(encoding="utf-8")))
        for percorso in sorted(PACCHETTO.rglob("*.py"))
        if percorso.name != "i18n.py"
    ]


def _stringhe_letterali() -> list[tuple[Path, str]]:
    return [
        (percorso, nodo.value)
        for percorso, albero in _moduli()
        for nodo in ast.walk(albero)
        if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str)
    ]


def _prefissi_dinamici() -> set[str]:
    """Prefissi delle chiavi composte a runtime, come f"lingua.{codice}"."""
    prefissi = set()
    for _, albero in _moduli():
        for nodo in ast.walk(albero):
            if not isinstance(nodo, ast.JoinedStr) or not nodo.values:
                continue
            primo = nodo.values[0]
            if isinstance(primo, ast.Constant) and str(primo.value).endswith("."):
                prefissi.add(str(primo.value))
    return prefissi


class TestCoerenzaTraduzioni(unittest.TestCase):
    def test_le_lingue_dichiarate_hanno_un_dizionario(self) -> None:
        self.assertEqual(set(LINGUE_SUPPORTATE), set(TRADUZIONI))

    def test_le_lingue_hanno_le_stesse_chiavi(self) -> None:
        """Una chiave presente in una sola lingua produce testo non tradotto."""
        italiano = set(TRADUZIONI["it"])
        for lingua, dizionario in TRADUZIONI.items():
            with self.subTest(lingua=lingua):
                self.assertEqual(
                    set(dizionario),
                    italiano,
                    f"chiavi disallineate fra 'it' e '{lingua}'",
                )

    def test_nessuna_traduzione_vuota(self) -> None:
        for lingua, dizionario in TRADUZIONI.items():
            for chiave, testo in dizionario.items():
                with self.subTest(lingua=lingua, chiave=chiave):
                    self.assertTrue(testo.strip())

    def test_ogni_chiave_usata_nel_codice_esiste(self) -> None:
        """Intercetta i refusi nelle chiavi, che altrimenti si vedono solo a schermo."""
        conosciute = set(TRADUZIONI[LINGUA_DEFAULT])
        mancanti = {
            (percorso.name, valore)
            for percorso, valore in _stringhe_letterali()
            if FORMA_CHIAVE.fullmatch(valore)
            and not valore.endswith(".ico")  # nome di file, non chiave
            and valore not in conosciute
        }
        self.assertEqual(mancanti, set(), f"chiavi usate ma non tradotte: {mancanti}")

    def test_ogni_chiave_tradotta_viene_usata(self) -> None:
        """Segnala le traduzioni rimaste orfane dopo una modifica dell'interfaccia."""
        usate = {valore for _, valore in _stringhe_letterali()}
        prefissi = tuple(_prefissi_dinamici())
        orfane = {
            chiave
            for chiave in TRADUZIONI[LINGUA_DEFAULT]
            if chiave not in usate and not chiave.startswith(prefissi)
        }
        self.assertEqual(orfane, set(), f"traduzioni non più usate: {orfane}")


class TestTraduttore(unittest.TestCase):
    def test_traduce_nella_lingua_richiesta(self) -> None:
        self.assertEqual(Traduttore("it")("nav.impostazioni"), "Impostazioni")
        self.assertEqual(Traduttore("en")("nav.impostazioni"), "Settings")

    def test_lingua_sconosciuta_ricade_sul_default(self) -> None:
        traduttore = Traduttore("klingon")
        self.assertEqual(traduttore.lingua, LINGUA_DEFAULT)

    def test_chiave_sconosciuta_restituisce_la_chiave(self) -> None:
        self.assertEqual(Traduttore("it")("non.esiste"), "non.esiste")

    def test_interpolazione_dei_parametri(self) -> None:
        testo = Traduttore("it")("hash.salvato", percorso="C:/out.txt")
        self.assertIn("C:/out.txt", testo)
        self.assertNotIn("{percorso}", testo)

    def test_le_chiavi_con_parametri_li_dichiarano_in_ogni_lingua(self) -> None:
        """Un segnaposto dimenticato in una lingua farebbe fallire il format()."""
        segnaposti = re.compile(r"\{(\w+)\}")
        for chiave in TRADUZIONI[LINGUA_DEFAULT]:
            attesi = set(segnaposti.findall(TRADUZIONI[LINGUA_DEFAULT][chiave]))
            for lingua, dizionario in TRADUZIONI.items():
                with self.subTest(chiave=chiave, lingua=lingua):
                    self.assertEqual(
                        set(segnaposti.findall(dizionario[chiave])), attesi
                    )


if __name__ == "__main__":
    unittest.main()
