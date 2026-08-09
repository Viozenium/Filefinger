"""Persistenza delle impostazioni utente su file .env.

Il formato .env viene letto e scritto senza dipendenze esterne:
sono supportate righe `CHIAVE=valore`, commenti (`#`) e righe vuote.
Le chiavi non gestite da Filefinger vengono preservate durante il salvataggio.
"""

import os
import sys
from pathlib import Path


def _cartella_impostazioni() -> Path:
    """Cartella in cui vive il file .env.

    Eseguendo dai sorgenti si usa la cartella del progetto, comoda durante lo
    sviluppo. In un eseguibile PyInstaller non è possibile: `__file__` punta
    alla directory temporanea in cui il pacchetto si scompatta, che viene
    cancellata all'uscita, quindi le impostazioni andrebbero perse a ogni
    chiusura. In quel caso si usa la cartella di configurazione dell'utente.
    """
    if not getattr(sys, "frozen", False):
        return Path(__file__).resolve().parent.parent

    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or Path.home())
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "Filefinger"


ENV_PATH = _cartella_impostazioni() / ".env"

CHIAVE_LINGUA = "FILEFINGER_LINGUA"
CHIAVE_TEMA = "FILEFINGER_TEMA"

LINGUE_SUPPORTATE = ("it", "en")
TEMI_SUPPORTATI = ("chiaro", "scuro", "neutro")

LINGUA_DEFAULT = "it"
TEMA_DEFAULT = "chiaro"


def _leggi_env(env_path: Path) -> dict[str, str]:
    """Restituisce le coppie chiave/valore del file .env, o {} se assente o illeggibile."""
    try:
        contenuto = env_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return {}

    valori: dict[str, str] = {}
    for riga in contenuto.splitlines():
        riga = riga.strip()
        if not riga or riga.startswith("#") or "=" not in riga:
            continue
        chiave, _, valore = riga.partition("=")
        valori[chiave.strip()] = valore.strip().strip("\"'")
    return valori


def _scrivi_env(env_path: Path, valori: dict[str, str]) -> None:
    righe = [f"{chiave}={valore}" for chiave, valore in valori.items()]
    try:
        env_path.parent.mkdir(parents=True, exist_ok=True)
        env_path.write_text("\n".join(righe) + "\n", encoding="utf-8")
    except OSError as e:
        raise OSError(
            f"Errore durante il salvataggio delle impostazioni in '{env_path}': {e}"
        ) from e


class Impostazioni:
    """Impostazioni dell'applicazione, con caricamento e salvataggio su .env."""

    def __init__(
        self,
        lingua: str = LINGUA_DEFAULT,
        tema: str = TEMA_DEFAULT,
        env_path: Path = ENV_PATH,
    ) -> None:
        self.env_path = env_path
        self.lingua = lingua if lingua in LINGUE_SUPPORTATE else LINGUA_DEFAULT
        self.tema = tema if tema in TEMI_SUPPORTATI else TEMA_DEFAULT

    @classmethod
    def carica(cls, env_path: Path = ENV_PATH) -> "Impostazioni":
        """Carica le impostazioni dal .env, ricadendo sui default se assenti o non validi."""
        valori = _leggi_env(env_path)
        return cls(
            lingua=valori.get(CHIAVE_LINGUA, LINGUA_DEFAULT),
            tema=valori.get(CHIAVE_TEMA, TEMA_DEFAULT),
            env_path=env_path,
        )

    def salva(self) -> None:
        """Scrive le impostazioni sul .env, preservando le altre chiavi già presenti."""
        valori = _leggi_env(self.env_path)
        valori[CHIAVE_LINGUA] = self.lingua
        valori[CHIAVE_TEMA] = self.tema
        _scrivi_env(self.env_path, valori)
