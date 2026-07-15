# Filefinger

## Italiano

Script Python per calcolare l'hash di un file (SHA256, SHA1 o MD5), con possibilità di salvare il risultato in un file di testo.

### Descrizione

Lo script permette di:

- Calcolare l'hash di un file specificato da riga di comando, scegliendo tra SHA256, SHA1 e MD5.
- Salvare il risultato in un file di output tramite il parametro `-o`.
- Leggere il file a blocchi (chunk), così da gestire correttamente anche file di grandi dimensioni senza saturare la memoria.

### Funzionalità principali

- Calcolo dell'hash di un file con algoritmo selezionabile (SHA256, SHA1, MD5)
- Output a schermo e, opzionalmente, su file di testo
- Lettura a chunk, adatta anche a file di grandi dimensioni
- Nessuna dipendenza esterna, solo librerie standard Python

### Struttura del progetto

```
Filefinger/
├── main.py
├── pyproject.toml
├── LICENSE
└── README.md
```

### Requisiti

1. Python >= 3.10

#### Librerie necessarie

Nessuna libreria esterna richiesta.
Il progetto usa esclusivamente la libreria standard Python:
`hashlib`, `argparse`, `pathlib`, `sys`

### Utilizzo

python main.py file.exe -c md5 -o hash.txt.
Algoritmi disponibili: `sha256` (default), `sha1`, `md5`.
Se il parametro `-c` viene omesso, viene usato SHA256:
- python main.py file.exe -o hash.txt

Se il parametro `-o` viene omesso, l'hash viene stampato solo a schermo:
- python main.py file.exe -c sha1

### Note

- Il file di output viene sovrascritto se già esistente.
- Se il file da elaborare non esiste, lo script termina con un messaggio di errore e codice di uscita 1.
- Se viene specificato un algoritmo non supportato, `argparse` mostra automaticamente un errore con le opzioni valide.

---

## English

A Python script to calculate the hash of a file (SHA256, SHA1 or MD5), with the option to save the result to a text file.

### Description

The script allows you to:

- Calculate the hash of a file specified via command line, choosing between SHA256, SHA1 and MD5.
- Save the result to an output file using the `-o` parameter.
- Read the file in chunks, so large files are handled correctly without high memory usage.

### Main features

- Hash calculation with selectable algorithm (SHA256, SHA1, MD5)
- Output to screen and, optionally, to a text file
- Chunked reading, suitable for large files as well
- No external dependencies, standard library only

### Requirements

1. Python >= 3.10

#### Required libraries

No external libraries required.
Uses only Python's standard library:
`hashlib`, `argparse`, `pathlib`, `sys`

### Usage

python main.py file.exe -c md5 -o hash.txt
Available algorithms: `sha256` (default), `sha1`, `md5`.
If `-c` is omitted, SHA256 is used:
- python main.py file.exe -o hash.txt

If `-o` is omitted, the hash is only printed to screen:
- python main.py file.exe -c sha1

### Notes

- The output file is overwritten if it already exists.
- If the file to process does not exist, the script exits with an error message and exit code 1.
- If an unsupported algorithm is specified, `argparse` automatically shows an error with the valid options.

---

## Changelog

### v0.2.0

- Aggiunto il flag `-c` / `--codifica` per scegliere l'algoritmo di hashing
- Supporto a SHA256, SHA1, MD5

### v0.1.0

- Prima release
- Calcolo hash SHA256 di un file
- Output a schermo e su file tramite `-o`
- Lettura a chunk per gestire file di grandi dimensioni
