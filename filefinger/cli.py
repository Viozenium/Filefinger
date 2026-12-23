"""Interfaccia a riga di comando di Filefinger."""

import argparse
import io
import sys

from filefinger.core import (
    ALGORITMI_SUPPORTATI,
    calcola_hash,
    estrai_hash,
    salva_hash,
    stesso_file,
    verifica_hash,
)

# Codici di uscita: chi usa il comando in uno script deve poter distinguere un file
# diverso da quello atteso da un file che non è stato possibile controllare.
# argparse usa già 2 per gli argomenti non validi.
USCITA_OK = 0
USCITA_HASH_DIVERSO = 1
USCITA_ERRORE = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Calcola l'hash di un file (SHA256, SHA384, SHA512, BLAKE2b, SHA1 o MD5)"
    )
    parser.add_argument("file", help="Percorso del file da elaborare")
    parser.add_argument(
        "-c",
        "--codifica",
        choices=ALGORITMI_SUPPORTATI.keys(),
        default="sha256",
        help="Algoritmo di hashing da utilizzare (default: sha256)",
    )
    parser.add_argument("-o", "--output", help="File dove salvare l'hash (opzionale)")
    parser.add_argument(
        "-v",
        "--verifica",
        metavar="HASH",
        help="Confronta l'hash calcolato con quello indicato "
        "(codice di uscita 0 se corrisponde, 1 se è diverso, 2 in caso di errore)",
    )
    return parser


def _tollera_caratteri_non_codificabili() -> None:
    """Evita che un nome di file non rappresentabile interrompa il programma.

    Con l'output rediretto Windows usa la codepage locale: i caratteri che non
    ne fanno parte vengono scritti in forma `\\uXXXX`, come già avviene su stderr.
    """
    # Le due modalità predefinite di Python, che sollevano entrambe un'eccezione;
    # un'altra modalità è una scelta dell'utente (PYTHONIOENCODING) e va rispettata.
    if isinstance(sys.stdout, io.TextIOWrapper) and sys.stdout.errors in (
        "strict",
        "surrogateescape",
    ):
        sys.stdout.reconfigure(errors="backslashreplace")


def main(argv: list[str] | None = None) -> int:
    _tollera_caratteri_non_codificabili()
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.output is not None and stesso_file(args.file, args.output):
        print(
            "Errore: il file di output coincide con quello da elaborare "
            f"e verrebbe sovrascritto: {args.output}",
            file=sys.stderr,
        )
        return USCITA_ERRORE

    try:
        risultato = calcola_hash(args.file, args.codifica)
    except (OSError, ValueError) as e:
        print(f"Errore: {e}", file=sys.stderr)
        return USCITA_ERRORE

    print(f"{args.codifica.upper()}: {risultato}")

    if args.output is not None:
        try:
            salva_hash(risultato, args.output)
        except OSError as e:
            print(f"Errore: {e}", file=sys.stderr)
            return USCITA_ERRORE
        print(f"Hash salvato in: {args.output}")

    if args.verifica is not None:
        if verifica_hash(risultato, args.verifica):
            print("Verifica: l'hash corrisponde")
        else:
            print(
                f"Verifica: l'hash NON corrisponde (atteso: {estrai_hash(args.verifica)})"
            )
            return USCITA_HASH_DIVERSO

    return USCITA_OK


if __name__ == "__main__":
    sys.exit(main())
