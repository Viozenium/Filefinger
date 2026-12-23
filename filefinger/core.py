"""Logica di business per il calcolo, la verifica e il salvataggio dell'hash di un file."""

import hashlib
import os
import re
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

# Formati in cui gli strumenti più comuni scrivono un hash. Il valore viene preso
# solo dalla posizione prevista dal formato: cercarlo ovunque darebbe una falsa
# corrispondenza quando è il nome del file a contenere un altro hash. Per lo stesso
# motivo un testo su più righe, con più hash possibili, non viene riconosciuto.
_HASH = r"(?P<hash>[0-9a-f]{32,})"
FORMATI_HASH = tuple(
    re.compile(formato, re.IGNORECASE)
    for formato in (
        # sha256sum: "HASH  file", "HASH *file" ("\" iniziale se il nome ha caratteri speciali)
        rf"\\?{_HASH}(?:[ \t]+.+)?",
        # sha256sum --tag, openssl: "SHA256 (file) = HASH", "SHA2-256(file)= HASH"
        rf"[\w/-]+[ \t]*\(.+\)[ \t]*=[ \t]*{_HASH}",
        # Filefinger, Get-FileHash: "SHA256: HASH", "Hash : HASH", "SHA256  HASH  file"
        rf"(?:hash|(?:sha|md|blake)[\w-]*)(?:[ \t]*[:=][ \t]*|[ \t]+){_HASH}(?:[ \t]+.+)?",
    )
)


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

    if chunk_size <= 0:  # con 0 non si leggerebbe nulla: risulterebbe l'hash del file vuoto
        raise ValueError(f"Dimensione dei blocchi non valida: {chunk_size}")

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


def estrai_hash(testo: str) -> str:
    """Ricava l'hash, in minuscolo, dalla riga prodotta da uno degli strumenti comuni.

    Se il formato non è riconosciuto restituisce il testo senza spazi ai bordi.
    """
    testo = testo.strip()
    for formato in FORMATI_HASH:
        if trovato := formato.fullmatch(testo):
            return trovato["hash"].lower()
    return testo.lower()


def verifica_hash(risultato: str, atteso: str) -> bool:
    """Confronta un hash con quello atteso, scritto in uno dei formati riconosciuti."""
    return risultato.strip().lower() == estrai_hash(atteso)


def pulisci_percorso(testo: str) -> str:
    """Toglie le virgolette aggiunte da "Copia come percorso" di Windows."""
    senza_spazi = testo.strip()
    if len(senza_spazi) >= 2 and senza_spazi[0] == senza_spazi[-1] == '"':
        return senza_spazi[1:-1]
    return testo


def stesso_file(percorso_a: str, percorso_b: str) -> bool:
    """Indica se i due percorsi portano allo stesso file esistente.

    Il confronto riguarda il file e non il testo del percorso: riconosce anche
    percorsi relativi, maiuscole diverse su Windows e collegamenti.
    """
    try:
        return os.path.samefile(percorso_a, percorso_b)
    except (OSError, ValueError):  # almeno uno dei due non esiste
        return False


def salva_hash(risultato: str, output_path: str) -> None:
    try:
        with open(output_path, "w") as f:
            f.write(f"{risultato}\n")
    except OSError as e:
        raise OSError(
            f"Errore durante la scrittura del file '{output_path}': {e}"
        ) from e
