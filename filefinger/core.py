"""Logica di business per il calcolo e il salvataggio dell'hash di un file."""

import hashlib
from pathlib import Path

ALGORITMI_SUPPORTATI = {
    "sha256": hashlib.sha256,
    "sha1": hashlib.sha1,
    "md5": hashlib.md5,
}

CHUNK_SIZE = 8192


def calcola_hash(
    filepath: str, algoritmo: str = "sha256", chunk_size: int = CHUNK_SIZE
) -> str:
    path = Path(filepath)

    if not path.is_file():
        raise FileNotFoundError(f"File non trovato: {filepath}")

    if algoritmo not in ALGORITMI_SUPPORTATI:
        raise ValueError(f"Algoritmo non supportato: {algoritmo}")

    hasher = ALGORITMI_SUPPORTATI[algoritmo]()

    try:
        with open(path, "rb") as f:
            while chunk := f.read(chunk_size):
                hasher.update(chunk)
    except OSError as e:
        raise OSError(f"Errore durante la lettura del file '{filepath}': {e}") from e

    return hasher.hexdigest()


def salva_hash(risultato: str, output_path: str) -> None:
    try:
        with open(output_path, "w") as f:
            f.write(f"{risultato}\n")
    except OSError as e:
        raise OSError(
            f"Errore durante la scrittura del file '{output_path}': {e}"
        ) from e
