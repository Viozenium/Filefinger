import argparse
import hashlib
import sys
from pathlib import Path


def calcola_sha256(filepath: str, chunk_size: int = 8192) -> str:
    path = Path(filepath)

    if not path.is_file():
        raise FileNotFoundError(f"File non trovato: {filepath}")

    hasher = hashlib.sha256()

    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):
            hasher.update(chunk)

    return hasher.hexdigest()


def main():
    parser = argparse.ArgumentParser(description="Calcola l'hash SHA256 di un file")
    parser.add_argument("file", help="Percorso del file da elaborare")
    parser.add_argument("-o", "--output", help="File dove salvare l'hash (opzionale)")
    args = parser.parse_args()

    try:
        risultato = calcola_sha256(args.file)
    except FileNotFoundError as e:
        print(f"Errore: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"SHA256: {risultato}")

    if args.output:
        with open(args.output, "w") as f:
            f.write(f"{risultato}\n")
        print(f"Hash salvato in: {args.output}")


if __name__ == "__main__":
    main()
