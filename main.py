import argparse
import hashlib
import sys
from pathlib import Path

ALGORITMI_SUPPORTATI = {
    "sha256": hashlib.sha256,
    "sha1": hashlib.sha1,
    "md5": hashlib.md5,
}


def calcola_hash(filepath: str, algoritmo: str = "sha256", chunk_size: int = 8192) -> str:
    path = Path(filepath)

    if not path.is_file():
        raise FileNotFoundError(f"File non trovato: {filepath}")

    hasher = ALGORITMI_SUPPORTATI[algoritmo]()

    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):
            hasher.update(chunk)

    return hasher.hexdigest()


def main():
    parser = argparse.ArgumentParser(
        description="Calcola l'hash di un file (SHA256, SHA1 o MD5)"
    )
    parser.add_argument("file", help="Percorso del file da elaborare")
    parser.add_argument(
        "-c", "--codifica",
        choices=ALGORITMI_SUPPORTATI.keys(),
        default="sha256",
        help="Algoritmo di hashing da utilizzare (default: sha256)"
    )
    parser.add_argument(
        "-o", "--output",
        help="File dove salvare l'hash (opzionale)"
    )
    args = parser.parse_args()

    try:
        risultato = calcola_hash(args.file, args.codifica)
    except FileNotFoundError as e:
        print(f"Errore: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"{args.codifica.upper()}: {risultato}")

    if args.output:
        with open(args.output, "w") as f:
            f.write(f"{risultato}\n")
        print(f"Hash salvato in: {args.output}")


if __name__ == "__main__":
    main()