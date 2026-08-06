# Filefinger

## Italiano

Script Python per calcolare l'hash di un file (SHA256, SHA1 o MD5), con possibilità di salvare il risultato in un file di testo.

### Descrizione

Lo script permette di:

- Calcolare l'hash di un file da riga di comando, scegliendo tra SHA256, SHA1 e MD5.
- Calcolare l'hash tramite una semplice interfaccia grafica (GUI), senza usare il terminale.
- Salvare il risultato in un file di output.
- Leggere il file a blocchi (chunk), così da gestire correttamente anche file di grandi dimensioni senza saturare la memoria.

### Funzionalità principali

- Calcolo dell'hash di un file con algoritmo selezionabile (SHA256, SHA1, MD5)
- Interfaccia a riga di comando (CLI) e interfaccia grafica (GUI)
- Output a schermo e, opzionalmente, su file di testo
- Lettura a chunk, adatta anche a file di grandi dimensioni
- Gestione degli errori di I/O (file non trovato, permessi mancanti, percorso di output non scrivibile, ecc.)
- Nessuna dipendenza esterna, solo librerie standard Python

### Struttura del progetto

Il codice è organizzato per separazione delle responsabilità (SoC): la logica di calcolo dell'hash è indipendente dall'interfaccia utilizzata per invocarla.

```
Filefinger/
├── main.py
├── filefinger/
│   ├── __init__.py
│   ├── core.py
│   ├── cli.py
│   ├── config.py
│   ├── i18n.py
│   ├── theme.py
│   └── gui/
│       ├── __init__.py
│       ├── app.py
│       └── views/
│           ├── __init__.py
│           ├── base.py
│           ├── hash_view.py
│           ├── settings_view.py
│           └── info_view.py
├── pyproject.toml
├── LICENSE
└── README.md
```

Ogni modulo ha una responsabilità unica: `core.py` calcola gli hash, `config.py` gestisce la persistenza delle impostazioni, `i18n.py` le traduzioni, `theme.py` le palette dei temi.
La GUI si limita a comporre questi servizi: `app.py` gestisce finestra e navigazione, mentre ogni schermata della sidebar vive in una view separata.

### Requisiti

1. Python >= 3.10

#### Librerie necessarie

Nessuna libreria esterna richiesta.
Il progetto usa esclusivamente la libreria standard Python:
`hashlib`, `argparse`, `pathlib`, `sys`, `tkinter`

### Utilizzo

#### Modalità GUI

Avviata automaticamente se lo script viene lanciato senza argomenti:

```
python main.py
```

Si apre una finestra con una sidebar di navigazione a tre sezioni:

- **Calcolo hash** — selezione del file, scelta dell'algoritmo, calcolo e visualizzazione a schermo del risultato, con salvataggio opzionale su file.
- **Impostazioni** — scelta della lingua (Italiano / Inglese) e del tema (Chiaro / Scuro / Neutro).
- **Informazioni** — autore, versione, licenza e link al profilo GitHub.

Le impostazioni vengono applicate subito e salvate automaticamente in un file `.env` nella cartella del progetto, così da essere ripristinate al riavvio.
Il file usa le chiavi `FILEFINGER_LINGUA` e `FILEFINGER_TEMA`; eventuali altre chiavi già presenti nel `.env` non vengono modificate.
Se il file non esiste o contiene valori non validi, si usano i default (italiano, tema chiaro).

#### Modalità CLI

Attiva automaticamente se viene passato almeno un argomento:

```
python main.py file.exe -c md5 -o hash.txt
```

Algoritmi disponibili: `sha256` (default), `sha1`, `md5`.
Se il parametro `-c` viene omesso, viene usato SHA256:
- python main.py file.exe -o hash.txt

Se il parametro `-o` viene omesso, l'hash viene stampato solo a schermo:
- python main.py file.exe -c sha1

### Note

- Il file di output viene sovrascritto se già esistente.
- Se il file da elaborare non esiste, oppure non è leggibile o scrivibile (es. permessi mancanti, percorso non valido), lo script termina con un messaggio di errore e codice di uscita 1 (CLI) o un avviso a schermo (GUI).
- Se viene specificato un algoritmo non supportato, `argparse` mostra automaticamente un errore con le opzioni valide.

---

## English

A Python script to calculate the hash of a file (SHA256, SHA1 or MD5), with the option to save the result to a text file.

### Description

The script allows you to:

- Calculate the hash of a file via command line, choosing between SHA256, SHA1 and MD5.
- Calculate the hash through a simple graphical interface (GUI), without using the terminal.
- Save the result to an output file.
- Read the file in chunks, so large files are handled correctly without high memory usage.

### Main features

- Hash calculation with selectable algorithm (SHA256, SHA1, MD5)
- Command-line interface (CLI) and graphical interface (GUI)
- Output to screen and, optionally, to a text file
- Chunked reading, suitable for large files as well
- I/O error handling (file not found, missing permissions, unwritable output path, etc.)
- No external dependencies, standard library only

### Project structure

The code is organized following separation of concerns (SoC): the hash-calculation logic is independent of the interface used to invoke it.

```
Filefinger/
├── main.py
├── filefinger/
│   ├── __init__.py
│   ├── core.py
│   ├── cli.py
│   ├── config.py
│   ├── i18n.py
│   ├── theme.py
│   └── gui/
│       ├── __init__.py
│       ├── app.py
│       └── views/
│           ├── __init__.py
│           ├── base.py
│           ├── hash_view.py
│           ├── settings_view.py
│           └── info_view.py
├── pyproject.toml
├── LICENSE
└── README.md
```

Each module has a single responsibility: `core.py` computes hashes, `config.py` handles settings persistence, `i18n.py` translations, `theme.py` theme palettes.
The GUI only composes these services: `app.py` handles the window and navigation, while each sidebar screen lives in its own view.

### Requirements

1. Python >= 3.10

#### Required libraries

No external libraries required.
Uses only Python's standard library:
`hashlib`, `argparse`, `pathlib`, `sys`, `tkinter`

### Usage

#### GUI mode

Launched automatically when the script is run with no arguments:

```
python main.py
```

A window opens with a three-section navigation sidebar:

- **Hash calculation** — pick the file, choose the algorithm, compute and display the result on screen, optionally saving it to a file.
- **Settings** — language (Italian / English) and theme (Light / Dark / Neutral).
- **About** — author, version, license and a link to the GitHub profile.

Settings are applied immediately and saved automatically to a `.env` file in the project folder, so they are restored on the next launch.
The file uses the `FILEFINGER_LINGUA` and `FILEFINGER_TEMA` keys; any other keys already present in `.env` are left untouched.
If the file is missing or holds invalid values, the defaults are used (Italian, light theme).

#### CLI mode

Activated automatically when at least one argument is passed:

```
python main.py file.exe -c md5 -o hash.txt
```

Available algorithms: `sha256` (default), `sha1`, `md5`.
If `-c` is omitted, SHA256 is used:
- python main.py file.exe -o hash.txt

If `-o` is omitted, the hash is only printed to screen:
- python main.py file.exe -c sha1

### Notes

- The output file is overwritten if it already exists.
- If the file to process does not exist, or is not readable/writable (e.g. missing permissions, invalid path), the script exits with an error message and exit code 1 (CLI) or an on-screen warning (GUI).
- If an unsupported algorithm is specified, `argparse` automatically shows an error with the valid options.

---

## Changelog

### v0.4.0

- GUI riorganizzata con sidebar a tre sezioni: Calcolo hash, Impostazioni, Informazioni
- Aggiunto cambio lingua ITA/EN e cambio tema (chiaro / scuro / neutro)
- Impostazioni salvate e ricaricate automaticamente da un file `.env`
- Nuovi moduli dedicati: `config.py` (persistenza), `i18n.py` (traduzioni), `theme.py` (palette)

### v0.3.0

- Refactor per separazione delle responsabilità (SoC): logica di hashing (`core.py`), CLI (`cli.py`) e GUI (`gui.py`) separate
- Aggiunta interfaccia grafica (GUI) con tkinter
- Aggiunta gestione degli errori di I/O (lettura e scrittura file)

### v0.2.0

- Aggiunto il flag `-c` / `--codifica` per scegliere l'algoritmo di hashing
- Supporto a SHA256, SHA1, MD5

### v0.1.0

- Prima release
- Calcolo hash SHA256 di un file
- Output a schermo e su file tramite `-o`
- Lettura a chunk per gestire file di grandi dimensioni
