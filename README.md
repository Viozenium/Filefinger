# Filefinger

## Italiano

Script Python per calcolare l'hash SHA256 di un file, con possibilità di salvare il risultato in un file di testo.

### Descrizione

Lo script permette di:
- Calcolare l'hash SHA256 di un file specificato da riga di comando.
- Salvare il risultato in un file di output tramite il parametro `-o`.
- Leggere il file a blocchi (chunk), così da gestire correttamente anche file di grandi dimensioni senza saturare la memoria.

### Funzionalità principali

- Calcolo dell'hash SHA256 di un file
- Output a schermo e, opzionalmente, su file di testo
- Lettura a chunk, adatta anche a file di grandi dimensioni
- Nessuna dipendenza esterna, solo librerie standard Python

### Struttura del progetto

Filefinger/
├── main.py
├── pyproject.toml
├── LICENSE
└── README.md

### Requisiti

1. Python >= 3.10

#### Librerie necessarie

Nessuna libreria esterna richiesta.
Il progetto usa esclusivamente la libreria standard Python:
`hashlib`, `argparse`, `pathlib`, `sys`

### Utilizzo

python main.py file.exe -o hash.txt

Se il parametro `-o` viene omesso, l'hash viene stampato solo a schermo:

python main.py file.exe

### Note

- Il file di output viene sovrascritto se già esistente.
- Se il file da elaborare non esiste, lo script termina con un messaggio di errore e codice di uscita 1.

---

## English

A Python script to calculate the SHA256 hash of a file, with the option to save the result to a text file.

### Description

The script allows you to:
- Calculate the SHA256 hash of a file specified via command line.
- Save the result to an output file using the `-o` parameter.
- Read the file in chunks, so large files are handled correctly without high memory usage.

### Main features

- SHA256 hash calculation for a file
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

python main.py file.exe -o hash.txt

If the `-o` parameter is omitted, the hash is only printed to screen:

python main.py file.exe

---

## Changelog

### v0.1.0
- Prima release
- Calcolo hash SHA256 di un file
- Output a schermo e su file tramite `-o`
- Lettura a chunk per gestire file di grandi dimensioni