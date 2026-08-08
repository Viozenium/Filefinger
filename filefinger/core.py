"""Logica di business per il calcolo, la verifica e il salvataggio dell'hash di un file."""

import hashlib
from collections.abc import Callable
from pathlib import Path

ALGORITMI_SUPPORTATI = {
    "sha256": hashlib.sha256,
    "sha384": hashlib.sha384,
    "sha512": hashlib.sha512,
    "blake2b": hashlib.blake2b,
    "sha1": hashlib.sha1,
    "md5": hashlib.md5,
}

CHUNK_SIZE = 1024 * 1024
Progresso = Callable[[int, int], None]


def calcola_hash(
    filepath: str,
    algoritmo: str = "sha256",
    chunk_size: int = CHUNK_SIZE,
    progresso: Progresso | None = None,
) -> str:
    """Calcola l'hash del file leggendolo a blocchi.

    Se `progresso` è indicata, viene chiamata dopo ogni blocco: permette a chi
    invoca la funzione di mostrare un avanzamento senza che questo modulo
    conosca l'interfaccia utente.
    """
    path = Path(filepath)

    if not path.is_file():
        raise FileNotFoundError(f"File non trovato: {filepath}")

    if algoritmo not in ALGORITMI_SUPPORTATI:
        raise ValueError(f"Algoritmo non supportato: {algoritmo}")

    hasher = ALGORITMI_SUPPORTATI[algoritmo]()

    try:
        totale = path.stat().st_size
        elaborati = 0
        with open(path, "rb") as f:
            while chunk := f.read(chunk_size):
                hasher.update(chunk)
                elaborati += len(chunk)
                if progresso is not None:
                    progresso(elaborati, totale)
    except OSError as e:
        raise OSError(f"Errore durante la lettura del file '{filepath}': {e}") from e

    return hasher.hexdigest()


def verifica_hash(risultato: str, atteso: str) -> bool:
    """Confronta due hash ignorando maiuscole/minuscole e spazi ai bordi."""
    return risultato.strip().lower() == atteso.strip().lower()


def salva_hash(risultato: str, output_path: str) -> None:
    try:
        with open(output_path, "w") as f:
            f.write(f"{risultato}\n")
    except OSError as e:
        raise OSError(
            f"Errore durante la scrittura del file '{output_path}': {e}"
        ) from e
