"""Interfaccia a riga di comando di Filefinger."""

import argparse
import sys

from filefinger.core import (
    ALGORITMI_SUPPORTATI,
    calcola_hash,
    salva_hash,
    verifica_hash,
)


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
        "(codice di uscita 0 se corrisponde, 1 altrimenti)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        risultato = calcola_hash(args.file, args.codifica)
    except (FileNotFoundError, OSError, ValueError) as e:
        print(f"Errore: {e}", file=sys.stderr)
        return 1

    print(f"{args.codifica.upper()}: {risultato}")

    if args.output:
        try:
            salva_hash(risultato, args.output)
        except OSError as e:
            print(f"Errore: {e}", file=sys.stderr)
            return 1
        print(f"Hash salvato in: {args.output}")

    if args.verifica:
        if verifica_hash(risultato, args.verifica):
            print("Verifica: l'hash corrisponde")
        else:
            print(
                f"Verifica: l'hash NON corrisponde (atteso: {args.verifica.strip().lower()})"
            )
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
