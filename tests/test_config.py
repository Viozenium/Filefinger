"""Test della persistenza delle impostazioni (filefinger/config.py)."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from filefinger import config
from filefinger.config import (
    LINGUA_DEFAULT,
    TEMA_DEFAULT,
    Impostazioni,
    _cartella_impostazioni,
    _leggi_env,
)


class BaseConEnvTemporaneo(unittest.TestCase):
    def setUp(self) -> None:
        temporanea = tempfile.TemporaryDirectory()
        self.addCleanup(temporanea.cleanup)
        self.cartella = Path(temporanea.name)
        self.env = self.cartella / ".env"


class TestLetturaEnv(BaseConEnvTemporaneo):
    def test_file_assente_restituisce_dizionario_vuoto(self) -> None:
        self.assertEqual(_leggi_env(self.env), {})

    def test_coppie_chiave_valore(self) -> None:
        self.env.write_text("A=1\nB=due\n", encoding="utf-8")
        self.assertEqual(_leggi_env(self.env), {"A": "1", "B": "due"})

    def test_ignora_commenti_e_righe_vuote(self) -> None:
        self.env.write_text("# commento\n\n  \nA=1\n", encoding="utf-8")
        self.assertEqual(_leggi_env(self.env), {"A": "1"})

    def test_ignora_righe_senza_uguale(self) -> None:
        self.env.write_text("spazzatura\nA=1\n", encoding="utf-8")
        self.assertEqual(_leggi_env(self.env), {"A": "1"})

    def test_rimuove_spazi_e_apici(self) -> None:
        self.env.write_text("  A  =  'uno'  \nB=\"due\"\n", encoding="utf-8")
        self.assertEqual(_leggi_env(self.env), {"A": "uno", "B": "due"})

    def test_file_binario_non_solleva_eccezioni(self) -> None:
        self.env.write_bytes(b"\xff\xfe\x00binario")
        self.assertEqual(_leggi_env(self.env), {})


class TestImpostazioni(BaseConEnvTemporaneo):
    def test_senza_file_usa_i_default(self) -> None:
        impostazioni = Impostazioni.carica(self.env)
        self.assertEqual(impostazioni.lingua, LINGUA_DEFAULT)
        self.assertEqual(impostazioni.tema, TEMA_DEFAULT)

    def test_valori_non_validi_ricadono_sui_default(self) -> None:
        self.env.write_text(
            "FILEFINGER_LINGUA=klingon\nFILEFINGER_TEMA=fucsia\n", encoding="utf-8"
        )
        impostazioni = Impostazioni.carica(self.env)
        self.assertEqual(impostazioni.lingua, LINGUA_DEFAULT)
        self.assertEqual(impostazioni.tema, TEMA_DEFAULT)

    def test_salvataggio_e_rilettura(self) -> None:
        impostazioni = Impostazioni(lingua="en", tema="scuro", env_path=self.env)
        impostazioni.salva()

        riletta = Impostazioni.carica(self.env)
        self.assertEqual((riletta.lingua, riletta.tema), ("en", "scuro"))

    def test_preserva_le_chiavi_di_altri_programmi(self) -> None:
        self.env.write_text("ALTRA_CHIAVE=non_toccare\n", encoding="utf-8")

        Impostazioni(lingua="en", tema="neutro", env_path=self.env).salva()

        self.assertEqual(_leggi_env(self.env)["ALTRA_CHIAVE"], "non_toccare")

    def _salva_su(self, contenuto: bytes) -> bytes:
        self.env.write_bytes(contenuto)
        Impostazioni(lingua="en", tema="scuro", env_path=self.env).salva()
        return self.env.read_bytes()

    def test_il_resto_del_file_resta_identico(self) -> None:
        """Commenti, righe vuote, apici, fine riga e righe non riconosciute."""
        for a_capo in (b"\n", b"\r\n"):
            with self.subTest(a_capo=a_capo):
                righe = [b"# nota", b"", b"A='x # y'", b"export B=1", b"altro", b""]
                prima = a_capo.join(righe)
                aggiunta = [b"FILEFINGER_LINGUA=en", b"FILEFINGER_TEMA=scuro", b""]
                self.assertEqual(
                    self._salva_su(prima), prima + a_capo.join(aggiunta)
                )

    def test_aggiorna_le_proprie_chiavi_sul_posto(self) -> None:
        dopo = self._salva_su(
            b"A=1\nFILEFINGER_LINGUA=it\nB=2\nFILEFINGER_TEMA=chiaro\nC=3\n"
        )
        self.assertEqual(
            dopo, b"A=1\nFILEFINGER_LINGUA=en\nB=2\nFILEFINGER_TEMA=scuro\nC=3\n"
        )

    def test_ultima_riga_senza_a_capo(self) -> None:
        self.assertTrue(self._salva_su(b"A=1").startswith(b"A=1\nFILEFINGER_"))

    def test_byte_non_utf8_non_vengono_persi(self) -> None:
        prima = "NOME=perché\nSEGRETO=123\n".encode("cp1252")
        self.assertTrue(self._salva_su(prima).startswith(prima))
        self.assertEqual(Impostazioni.carica(self.env).tema, "scuro")

    def test_file_non_testuale_non_viene_modificato(self) -> None:
        """Un .env in UTF-16 (PowerShell lo crea così) diventerebbe illeggibile."""
        prima = "SEGRETO=123\n".encode("utf-16")
        with self.assertRaises(OSError):
            self._salva_su(prima)
        self.assertEqual(self.env.read_bytes(), prima)

    def test_file_con_bom(self) -> None:
        """Il BOM non deve nascondere la prima chiave, né andare perso."""
        prima = "FILEFINGER_LINGUA=en\nA=1\n".encode("utf-8-sig")
        self.env.write_bytes(prima)
        self.assertEqual(Impostazioni.carica(self.env).lingua, "en")
        self.assertEqual(self._salva_su(prima), prima + b"FILEFINGER_TEMA=scuro\n")

    def test_un_testo_piu_corto_non_lascia_residui(self) -> None:
        dopo = self._salva_su(
            b"FILEFINGER_LINGUA=valore-molto-lungo-e-non-valido\nFILEFINGER_TEMA=neutro\n"
        )
        self.assertEqual(dopo, b"FILEFINGER_LINGUA=en\nFILEFINGER_TEMA=scuro\n")

    @unittest.skipUnless(sys.platform == "win32", "attributo presente solo su Windows")
    def test_file_nascosto(self) -> None:
        self.env.write_bytes(b"A=1\n")
        subprocess.run(["attrib", "+h", str(self.env)], check=True)
        Impostazioni(tema="scuro", env_path=self.env).salva()
        self.assertEqual(Impostazioni.carica(self.env).tema, "scuro")

    def test_salvataggi_ripetuti_non_accumulano_righe(self) -> None:
        prima = self._salva_su(b"A=1\n")
        self.assertEqual(self._salva_su(prima), prima)

    def test_crea_la_cartella_al_primo_salvataggio(self) -> None:
        """Serve all'eseguibile, che salva in %APPDATA%\\Filefinger."""
        annidato = self.cartella / "nuova" / "cartella" / ".env"
        Impostazioni(env_path=annidato).salva()
        self.assertTrue(annidato.is_file())

    def test_percorso_non_scrivibile(self) -> None:
        # Un file al posto della cartella rende impossibile la scrittura.
        ostacolo = self.cartella / "ostacolo"
        ostacolo.write_text("sono un file, non una cartella")
        with self.assertRaises(OSError):
            Impostazioni(env_path=ostacolo / ".env").salva()


class TestCartellaImpostazioni(unittest.TestCase):
    """Il .env cambia posizione fra esecuzione dai sorgenti ed eseguibile."""

    def test_dai_sorgenti_usa_la_cartella_del_progetto(self) -> None:
        self.assertFalse(getattr(sys, "frozen", False))
        atteso = Path(config.__file__).resolve().parent.parent
        self.assertEqual(_cartella_impostazioni(), atteso)

    def test_da_eseguibile_su_windows_usa_appdata(self) -> None:
        appdata = Path(tempfile.gettempdir()) / "FintoRoaming"
        with (
            mock.patch.object(sys, "frozen", True, create=True),
            mock.patch.object(sys, "platform", "win32"),
            mock.patch.dict(os.environ, {"APPDATA": str(appdata)}),
        ):
            self.assertEqual(_cartella_impostazioni(), appdata / "Filefinger")

    def test_da_eseguibile_su_posix_usa_xdg_config_home(self) -> None:
        xdg = Path(tempfile.gettempdir()) / "FintoConfig"
        with (
            mock.patch.object(sys, "frozen", True, create=True),
            mock.patch.object(sys, "platform", "linux"),
            mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": str(xdg)}),
        ):
            self.assertEqual(_cartella_impostazioni(), xdg / "Filefinger")

    def test_da_eseguibile_su_posix_senza_xdg_usa_la_home(self) -> None:
        home = Path(tempfile.gettempdir()) / "FintaHome"
        with (
            mock.patch.object(sys, "frozen", True, create=True),
            mock.patch.object(sys, "platform", "linux"),
            mock.patch.dict(os.environ, {}, clear=True),
            mock.patch.object(Path, "home", return_value=home),
        ):
            self.assertEqual(_cartella_impostazioni(), home / ".config" / "Filefinger")

    def test_il_percorso_non_dipende_dalla_cartella_di_lavoro(self) -> None:
        originale = Path.cwd()
        self.addCleanup(os.chdir, originale)
        os.chdir(tempfile.gettempdir())
        self.assertEqual(
            _cartella_impostazioni(), Path(config.__file__).resolve().parent.parent
        )


if __name__ == "__main__":
    unittest.main()
