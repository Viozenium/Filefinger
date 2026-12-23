"""Persistenza delle impostazioni utente su file .env.

Il formato .env viene letto e scritto senza dipendenze esterne:
sono supportate righe `CHIAVE=valore`, commenti (`#`) e righe vuote.
Il salvataggio modifica solo le righe di Filefinger: tutto il resto del file
(altre chiavi, commenti, apici, fine riga) resta com'è.
"""

import errno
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

BOM = "\ufeff"


def _leggi_testo(env_path: Path) -> str:
    """Legge il file senza perdere nulla, qualunque sia il suo contenuto.

    `surrogateescape` conserva i byte che non sono UTF-8 valido e `newline=""` i
    fine riga originali: riscrivendo il testo con le stesse opzioni si riottiene
    esattamente il file di partenza.
    """
    with open(env_path, encoding="utf-8", errors="surrogateescape", newline="") as f:
        return f.read()


def _analizza_riga(riga: str) -> tuple[str, str] | None:
    """Restituisce (chiave, valore), oppure None per commenti e righe senza `=`."""
    riga = riga.strip()
    if riga.startswith("#") or "=" not in riga:
        return None
    chiave, _, valore = riga.partition("=")
    return chiave.strip(), valore.strip().strip("\"'")


def _leggi_env(env_path: Path) -> dict[str, str]:
    """Restituisce le coppie chiave/valore del file .env, o {} se assente o illeggibile."""
    try:
        testo = _leggi_testo(env_path)
    except OSError:
        return {}
    righe = testo.removeprefix(BOM).splitlines()
    return dict(coppia for riga in righe if (coppia := _analizza_riga(riga)))


def _aggiorna_testo(testo: str, valori: dict[str, str]) -> str:
    """Imposta le chiavi indicate, lasciando invariate tutte le altre righe."""
    bom = BOM if testo.startswith(BOM) else ""
    a_capo = "\r\n" if "\r\n" in testo else "\n"
    mancanti = dict(valori)

    righe = []
    for riga in testo.removeprefix(BOM).splitlines(keepends=True):
        coppia = _analizza_riga(riga)
        if coppia is not None and coppia[0] in valori:
            chiave = coppia[0]
            riga = f"{chiave}={valori[chiave]}{a_capo}"
            mancanti.pop(chiave, None)
        righe.append(riga)

    if righe and mancanti and not righe[-1].endswith(("\n", "\r")):
        righe.append(a_capo)
    righe += [f"{chiave}={valore}{a_capo}" for chiave, valore in mancanti.items()]
    return bom + "".join(righe)


def _scrivi_env(env_path: Path, valori: dict[str, str]) -> None:
    """Aggiorna le chiavi indicate nel file .env, creandolo se non esiste."""
    try:
        env_path.parent.mkdir(parents=True, exist_ok=True)
        # "r+" e non "w" se il file esiste: Windows nega "w" sui file nascosti.
        try:
            testo, modo = _leggi_testo(env_path), "r+"
        except FileNotFoundError:
            testo, modo = "", "w"
        if "\0" in testo:  # UTF-16 o binario: aggiungere righe lo renderebbe illeggibile
            raise OSError(errno.EILSEQ, os.strerror(errno.EILSEQ))
        nuovo = _aggiorna_testo(testo, valori)
        with open(
            env_path, modo, encoding="utf-8", errors="surrogateescape", newline=""
        ) as f:
            f.write(nuovo)
            f.truncate()  # il nuovo testo può essere più corto del precedente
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
        """Scrive le impostazioni sul .env, preservando il resto del file."""
        _scrivi_env(
            self.env_path, {CHIAVE_LINGUA: self.lingua, CHIAVE_TEMA: self.tema}
        )
