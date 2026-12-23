# Filefinger

## Italiano

Script Python per calcolare e verificare l'hash di un file (SHA256, SHA384, SHA512, BLAKE2b, SHA1 o MD5), con possibilità di salvare il risultato in un file di testo.

### Descrizione

Lo script permette di:

- Calcolare l'hash di un file da riga di comando, scegliendo fra sei algoritmi.
- Calcolare l'hash tramite una semplice interfaccia grafica (GUI), senza usare il terminale.
- Verificare l'integrità di un file confrontando l'hash calcolato con quello atteso.
- Salvare il risultato in un file di output o copiarlo negli appunti.
- Leggere il file a blocchi (chunk), così da gestire correttamente anche file di grandi dimensioni senza saturare la memoria.

### Funzionalità principali

- Calcolo dell'hash con algoritmo selezionabile: SHA256, SHA384, SHA512, BLAKE2b, SHA1, MD5
- Interfaccia a riga di comando (CLI) e interfaccia grafica (GUI)
- Verifica dell'hash rispetto a un valore atteso, con codice di uscita dedicato per gli script
- Output a schermo, su file di testo o negli appunti
- Lettura a chunk con barra di avanzamento, su file grandi la GUI resta reattiva perché il calcolo avviene in un thread separato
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
│   ├── assets/
│   │   └── filefinger.ico
│   └── gui/
│       ├── __init__.py
│       ├── app.py
│       └── views/
│           ├── __init__.py
│           ├── base.py
│           ├── hash_view.py
│           ├── settings_view.py
│           └── info_view.py
├── tests/
│   ├── test_core.py
│   ├── test_config.py
│   ├── test_cli.py
│   ├── test_i18n.py
│   ├── test_theme.py
│   └── test_gui.py
├── filefinger.spec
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

- **Calcolo hash** - selezione del file, scelta dell'algoritmo, calcolo e visualizzazione a schermo del risultato, con copia negli appunti e salvataggio opzionale su file. Il percorso si può anche incollare, con o senza virgolette.
- **Impostazioni** - scelta della lingua (Italiano / Inglese) e del tema (Chiaro / Scuro / Neutro).
- **Informazioni** - autore, versione, licenza e link al profilo GitHub.

Le impostazioni vengono applicate subito e salvate automaticamente in un file `.env`, così da essere ripristinate al riavvio.
Il file usa le chiavi `FILEFINGER_LINGUA` e `FILEFINGER_TEMA`; il resto del `.env` (altre chiavi, commenti, apici) non viene modificato.
Se il salvataggio fallisce viene mostrato un errore e restano attive le impostazioni precedenti.
Se il file non esiste o contiene valori non validi, si usano i default (italiano, tema chiaro).

La posizione del file dipende da come si avvia il programma:

| Avvio | Percorso del `.env` |
| --- | --- |
| Dai sorgenti | cartella del progetto |
| Da eseguibile (Windows) | `%APPDATA%\Filefinger\` |
| Da eseguibile (Linux/macOS) | `$XDG_CONFIG_HOME/Filefinger/`, altrimenti `~/.config/Filefinger/` |

L'eseguibile non può usare la propria cartella perché PyInstaller si scompatta in una directory temporanea, cancellata alla chiusura, le impostazioni andrebbero perse a ogni uscita.

#### Modalità CLI

Attiva automaticamente se viene passato almeno un argomento:

```
python main.py file.exe -c md5 -o hash.txt
```

Algoritmi disponibili: `sha256` (default), `sha384`, `sha512`, `blake2b`, `sha1`, `md5`.
Se il parametro `-c` viene omesso, viene usato SHA256:

- python main.py file.exe -o hash.txt

Se il parametro `-o` viene omesso, l'hash viene stampato solo a schermo:

- python main.py file.exe -c sha1

Con `-v` / `--verifica` l'hash calcolato viene confrontato con quello indicato:

```
python main.py file.exe -v 9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08
```

Il confronto ignora maiuscole/minuscole e spazi ai bordi.
Oltre al solo hash si può indicare, nella CLI come nella GUI, la riga prodotta dagli strumenti più comuni:

| Strumento | Formato |
| --- | --- |
| `sha256sum` e simili | `HASH  file`, `HASH *file` |
| `sha256sum --tag`, `openssl` | `SHA256 (file) = HASH`, `SHA2-256(file)= HASH` |
| Filefinger, `Get-FileHash` | `SHA256: HASH`, `Hash : HASH`, `SHA256  HASH  file` |

L'algoritmo non viene ricavato dalla riga: va sempre scelto con `-c`, o dal menu nella GUI.

Il codice di uscita permette di usare il comando negli script:

| Codice | Significato |
| --- | --- |
| 0 | hash calcolato e, con `-v`, corrispondente |
| 1 | l'hash non corrisponde a quello atteso |
| 2 | errore: file non leggibile, output non scrivibile, argomenti non validi |

### Test

I test usano `unittest` della libreria standard:

```
python -m unittest discover -s tests
```

Sono compatibili anche con pytest:

```
pytest
```

La suite copre il calcolo e la verifica degli hash, la persistenza delle impostazioni (compresi i percorsi usati dall'eseguibile), la CLI con i suoi codici di uscita, la coerenza
delle traduzioni e delle palette, e l'interfaccia grafica.
I test della GUI vengono saltati automaticamente dove tkinter non può aprire una finestra.

### Creare l'eseguibile

Il repository contiene `filefinger.spec`, la configurazione di build già pronta.
Con [PyInstaller](https://pyinstaller.org/) installato basta un comando:

```
pyinstaller --clean filefinger.spec
```

L'eseguibile viene prodotto in `dist/Filefinger.exe`, un unico file, che non richiede Python sulla macchina di destinazione.
L'opzione `--clean` svuota la cache di PyInstaller prima del build e non è obbligatoria, non può stare nello spec perché riguarda il processo di build e non ciò che viene costruito.

Due impostazioni si trovano nel blocco `EXE` in fondo allo spec:

- `console=False` - nessuna finestra di console all'avvio della GUI.
    Con questa impostazione la modalità CLI resta silenziosa, perché l'eseguibile non ha uno stdout su cui stampare.
    Imposta `console=True` se ti serve un eseguibile utilizzabile da riga di comando.
- `icon='filefinger/assets/filefinger.ico'` - icona dell'eseguibile, la stessa della finestra e della barra delle applicazioni di Windows.
    È un disegno originale, realizzato per il progetto senza materiale di terzi e distribuito con la stessa licenza MIT.
    Per cambiarla basta sostituire il file.

Note pratiche:

- L'eseguibile pesa una decina di MB, tkinter porta con sé le librerie Tcl/Tk.
- Gli eseguibili "onefile" prodotti da PyInstaller vengono spesso segnalati come falsi positivi da Windows Defender e SmartScreen.
    È un problema noto, che si risolve solo firmando l'eseguibile con un certificato.
- Lo spec esclude dal pacchetto alcuni moduli della libreria standard che Filefinger non usa, per alleggerire l'eseguibile.
    Se il build fallisce con un errore di import, svuotare la lista `excludes` è la prima cosa da provare.
- `build/` e `dist/` sono già esclusi dal versionamento, `filefinger.spec` invece è versionato, perché è configurazione e non un file rigenerato a ogni build.

### Note

- Il file di output viene sovrascritto se già esistente. Non può però coincidere con il file da elaborare: in quel caso il programma si ferma con un errore, senza modificarlo.
- Se il file da elaborare non esiste, oppure non è leggibile o scrivibile (es. permessi mancanti, percorso non valido), lo script termina con un messaggio di errore e codice di uscita 2 (CLI) o un avviso a schermo (GUI).
- Se viene specificato un algoritmo non supportato, `argparse` mostra automaticamente un errore con le opzioni valide.

---

## English

A Python script to calculate and verify the hash of a file (SHA256, SHA384, SHA512, BLAKE2b, SHA1 or MD5), with the option to save the result to a text file.

### Description

The script allows you to:

- Calculate the hash of a file via command line, choosing among six algorithms.
- Calculate the hash through a simple graphical interface (GUI), without using the terminal.
- Verify a file's integrity by comparing the computed hash against an expected one.
- Save the result to an output file or copy it to the clipboard.
- Read the file in chunks, so large files are handled correctly without high memory usage.

### Main features

- Hash calculation with selectable algorithm: SHA256, SHA384, SHA512, BLAKE2b, SHA1, MD5
- Command-line interface (CLI) and graphical interface (GUI)
- Hash verification against an expected value, with a dedicated exit code for scripting
- Output to screen, to a text file or to the clipboard
- Chunked reading with a progress bar, on large files the GUI stays responsive because hashing runs in a separate thread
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
│   ├── assets/
│   │   └── filefinger.ico
│   └── gui/
│       ├── __init__.py
│       ├── app.py
│       └── views/
│           ├── __init__.py
│           ├── base.py
│           ├── hash_view.py
│           ├── settings_view.py
│           └── info_view.py
├── tests/
│   ├── test_core.py
│   ├── test_config.py
│   ├── test_cli.py
│   ├── test_i18n.py
│   ├── test_theme.py
│   └── test_gui.py
├── filefinger.spec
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

- **Hash calculation** - pick the file, choose the algorithm, compute and display the result on screen, copy it to the clipboard or save it to a file. The path can also be pasted, with or without quotes.
- **Settings** - language (Italian / English) and theme (Light / Dark / Neutral).
- **About** - author, version, license and a link to the GitHub profile.

Settings are applied immediately and saved automatically to a `.env` file, so they are restored on the next launch.
The file uses the `FILEFINGER_LINGUA` and `FILEFINGER_TEMA` keys; the rest of `.env` (other keys, comments, quotes) is left untouched.
If saving fails an error is shown and the previous settings stay active.
If the file is missing or holds invalid values, the defaults are used (Italian, light theme).

Its location depends on how the program is started:

| Launched | `.env` path |
| --- | --- |
| From source | project folder |
| From executable (Windows) | `%APPDATA%\Filefinger\` |
| From executable (Linux/macOS) | `$XDG_CONFIG_HOME/Filefinger/`, otherwise `~/.config/Filefinger/` |

The executable cannot use its own folder because PyInstaller unpacks into a temporary directory that is deleted on exit, settings would be lost every time the app closes.

#### CLI mode

Activated automatically when at least one argument is passed:

```
python main.py file.exe -c md5 -o hash.txt
```

Available algorithms: `sha256` (default), `sha384`, `sha512`, `blake2b`, `sha1`, `md5`.
If `-c` is omitted, SHA256 is used:

- python main.py file.exe -o hash.txt

If `-o` is omitted, the hash is only printed to screen:

- python main.py file.exe -c sha1

With `-v` / `--verifica` the computed hash is compared against the one provided:

```
python main.py file.exe -v 9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08
```

The comparison ignores case and surrounding whitespace.
Besides the bare hash, both the CLI and the GUI accept the line printed by the most common tools:

| Tool | Format |
| --- | --- |
| `sha256sum` and similar | `HASH  file`, `HASH *file` |
| `sha256sum --tag`, `openssl` | `SHA256 (file) = HASH`, `SHA2-256(file)= HASH` |
| Filefinger, `Get-FileHash` | `SHA256: HASH`, `Hash : HASH`, `SHA256  HASH  file` |

The algorithm is not inferred from the line: always choose it with `-c`, or from the menu in the GUI.

The exit code makes the command usable in scripts:

| Code | Meaning |
| --- | --- |
| 0 | hash computed and, with `-v`, matching |
| 1 | the hash does not match the expected one |
| 2 | error: unreadable file, unwritable output, invalid arguments |

### Tests

Tests use the standard library's `unittest`, so they run without installing anything:

```
python -m unittest discover -s tests
```

They are pytest-compatible too:

```
pytest
```

The suite covers hash computation and verification, settings persistence (including the paths used by the executable), the CLI with its exit codes, translation and palette consistency, and the graphical interface.
GUI tests are skipped automatically where tkinter cannot open a window.

### Building the executable

The repository ships `filefinger.spec`, a ready-made build configuration.
With [PyInstaller](https://pyinstaller.org/) installed, a single command is enough:

```
pyinstaller --clean filefinger.spec
```

The executable is produced at `dist/Filefinger.exe`, a single file that does not require Python on the target machine.
The `--clean` option wipes PyInstaller's cache before building and is not mandatory, it cannot live in the spec because it concerns the build process rather than what gets built.

Two settings live in the `EXE` block at the bottom of the spec:

- `console=False` - no console window when the GUI starts.
    With this setting CLI mode stays silent, because the executable has no stdout to print to.
    Set `console=True` if you need a command-line usable executable.
- `icon='filefinger/assets/filefinger.ico'` - the executable's icon, also used for the window and the Windows taskbar.
    It is an original drawing, made for this project without third-party material and distributed under the same MIT license.
    To change it, just replace the file.

Practical notes:

- The executable weighs around ten MB: tkinter brings the Tcl/Tk libraries along.
- PyInstaller "onefile" executables are frequently flagged as false positives by Windows Defender and SmartScreen.
    This is a known issue, solved only by signing the executable with a certificate.
- The spec excludes a few standard-library modules Filefinger does not use, to keep the executable smaller.
    If the build fails with an import error, emptying the `excludes` list is the first thing to try.
- `build/` and `dist/` are already excluded from version control; `filefinger.spec` is versioned instead, since it is configuration rather than a file regenerated on every build.

### Notes

- The output file is overwritten if it already exists. It cannot be the file being processed, though: in that case the program stops with an error and leaves it untouched.
- If the file to process does not exist, or is not readable/writable (e.g. missing permissions, invalid path), the script exits with an error message and exit code 2 (CLI) or an on-screen warning (GUI).
- If an unsupported algorithm is specified, `argparse` automatically shows an error with the valid options.

---

## Changelog

### v1.1.0

**Attenzione:** gli errori della CLI ora escono con codice 2 invece di 1, il codice 1 indica solo che l'hash non corrisponde.

- Aggiunta l'icona di Filefinger, usata da eseguibile, finestra e barra delle applicazioni di Windows
- La verifica accetta anche le righe prodotte da `sha256sum`, `openssl`, `Get-FileHash` e da Filefinger stesso
- La GUI accetta i percorsi tra virgolette, come quelli di "Copia come percorso" di Windows
- Il file di output non può più coincidere con quello da elaborare, che veniva sovrascritto
- Il salvataggio delle impostazioni non modifica più il resto del `.env`: prima si perdevano commenti e apici, e l'intero contenuto se il file non era in UTF-8
- `-v` e `-o` con un valore vuoto non vengono più ignorati
- Nella GUI risultato ed esito si aggiornano quando cambiano file, algoritmo o hash atteso, e durante il calcolo file e algoritmo sono bloccati
- Se il salvataggio delle impostazioni fallisce restano attive quelle precedenti
- Le schermate nascoste non sono più raggiungibili con Tab
- Corretti il crash della CLI con nomi di file Unicode, il blocco della GUI dopo un errore imprevisto e la lettura dei `.env` con BOM
- I messaggi di errore della GUI seguono la lingua scelta
- Corretti nel tema scuro i colori di bordi, radio button e tendina degli algoritmi

### v1.0.0

- Aggiunta la suite di test automatici (83 test): logica di hashing, persistenza delle impostazioni, CLI, traduzioni, palette e interfaccia grafica
- I test usano `unittest` della libreria standard, quindi girano senza installare dipendenze, e restano compatibili con pytest
- Rimossa la chiave di traduzione `info.titolo`, rimasta inutilizzata dopo il rifacimento della sezione Informazioni e individuata dai nuovi test

### v0.6.0

- Aggiunto `filefinger.spec`, configurazione PyInstaller per generare l'eseguibile standalone con un solo comando
- Le impostazioni vengono salvate nella cartella di configurazione dell'utente (`%APPDATA%\Filefinger\`) quando il programma gira come eseguibile, la cartella temporanea di PyInstaller viene cancellata alla chiusura e le impostazioni andrebbero perse
- La cartella delle impostazioni viene creata automaticamente al primo salvataggio

### v0.5.0

- Aggiunta la verifica dell'hash rispetto a un valore atteso, nella GUI e con il flag `-v` / `--verifica` nella CLI (codice di uscita 1 se non corrisponde)
- Il calcolo nella GUI avviene in un thread separato con barra di avanzamento, la finestra non si blocca più sui file di grandi dimensioni
- Aggiunto il pulsante per copiare l'hash negli appunti
- Aggiunti gli algoritmi SHA384, SHA512 e BLAKE2b
- Blocchi di lettura portati da 8 KiB a 1 MiB, per ridurre le letture sui file grandi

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
