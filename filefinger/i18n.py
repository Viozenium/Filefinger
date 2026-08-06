"""Traduzioni dell'interfaccia (italiano / inglese)."""

from filefinger.config import LINGUA_DEFAULT

TRADUZIONI: dict[str, dict[str, str]] = {
    "it": {
        "app.titolo": "Filefinger",
        "nav.hash": "Calcolo hash",
        "nav.impostazioni": "Impostazioni",
        "nav.info": "Informazioni",
        "hash.titolo": "Calcolo hash",
        "hash.file": "File:",
        "hash.sfoglia": "Sfoglia...",
        "hash.dialogo_file": "Seleziona un file",
        "hash.algoritmo": "Algoritmo:",
        "hash.calcola": "Calcola hash",
        "hash.risultato": "Risultato:",
        "hash.salva": "Salva su file...",
        "hash.dialogo_salva": "Salva hash come...",
        "hash.nessun_file": "Seleziona un file prima di continuare.",
        "hash.nessun_hash": "Calcola prima un hash da salvare.",
        "hash.salvato": "Hash salvato in: {percorso}",
        "impostazioni.titolo": "Impostazioni",
        "impostazioni.lingua": "Lingua:",
        "impostazioni.tema": "Tema:",
        "impostazioni.salvate": "Impostazioni salvate in: {percorso}",
        "impostazioni.nota": "Le modifiche vengono applicate e salvate immediatamente.",
        "info.titolo": "Informazioni",
        "info.intestazione": "INFORMAZIONI",
        "info.descrizione": "Calcolo dell'hash di un file (SHA256, SHA1, MD5).",
        "info.autore": "Autore",
        "info.versione": "Versione",
        "info.licenza": "Licenza",
        "info.github": "GitHub",
        "lingua.it": "Italiano",
        "lingua.en": "Inglese",
        "tema.chiaro": "Chiaro",
        "tema.scuro": "Scuro",
        "tema.neutro": "Neutro",
        "dialogo.errore": "Errore",
        "dialogo.attenzione": "Attenzione",
        "dialogo.salvato": "Salvato",
        "dialogo.file_testo": "File di testo",
        "dialogo.tutti_file": "Tutti i file",
    },
    "en": {
        "app.titolo": "Filefinger",
        "nav.hash": "Hash calculation",
        "nav.impostazioni": "Settings",
        "nav.info": "About",
        "hash.titolo": "Hash calculation",
        "hash.file": "File:",
        "hash.sfoglia": "Browse...",
        "hash.dialogo_file": "Select a file",
        "hash.algoritmo": "Algorithm:",
        "hash.calcola": "Compute hash",
        "hash.risultato": "Result:",
        "hash.salva": "Save to file...",
        "hash.dialogo_salva": "Save hash as...",
        "hash.nessun_file": "Select a file before continuing.",
        "hash.nessun_hash": "Compute a hash first.",
        "hash.salvato": "Hash saved to: {percorso}",
        "impostazioni.titolo": "Settings",
        "impostazioni.lingua": "Language:",
        "impostazioni.tema": "Theme:",
        "impostazioni.salvate": "Settings saved to: {percorso}",
        "impostazioni.nota": "Changes are applied and saved immediately.",
        "info.titolo": "About",
        "info.intestazione": "ABOUT",
        "info.descrizione": "File hash calculation (SHA256, SHA1, MD5).",
        "info.autore": "Author",
        "info.versione": "Version",
        "info.licenza": "License",
        "info.github": "GitHub",
        "lingua.it": "Italian",
        "lingua.en": "English",
        "tema.chiaro": "Light",
        "tema.scuro": "Dark",
        "tema.neutro": "Neutral",
        "dialogo.errore": "Error",
        "dialogo.attenzione": "Warning",
        "dialogo.salvato": "Saved",
        "dialogo.file_testo": "Text files",
        "dialogo.tutti_file": "All files",
    },
}


class Traduttore:
    """Traduce le chiavi dell'interfaccia nella lingua corrente."""

    def __init__(self, lingua: str = LINGUA_DEFAULT) -> None:
        self.lingua = lingua if lingua in TRADUZIONI else LINGUA_DEFAULT

    def __call__(self, chiave: str, **formato: object) -> str:
        """Restituisce la traduzione della chiave; se assente, restituisce la chiave stessa."""
        testo = TRADUZIONI[self.lingua].get(chiave, chiave)
        return testo.format(**formato) if formato else testo
