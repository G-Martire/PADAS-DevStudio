import re

# Registro completo con info visive per autocompletamento e helper argomenti
REGISTRO_FUNZIONI = {
    "SOMMA": {
        "en": "SUM",
        "desc": "Calcola la somma di qualsiasi combinazione di celle, numeri e intervalli.",
        "firma": "SOMMA(valore1; [valore2; ...])",
        "params": ["valore1", "[valore2; ...]"],
        "params_info": [
            {"nome": "valore1", "tipo": "NUMERO / RANGE", "desc": "Primo valore, cella o intervallo da sommare."},
            {"nome": "[valore2; ...]", "tipo": "NUMERO / RANGE", "desc": "Valori o intervalli aggiuntivi opzionali."}
        ]
    },
    "SE": {
        "en": "IF",
        "desc": "Restituisce un valore se una condizione è vera e un altro se è falsa.",
        "firma": "SE(condizione; valore_se_vero; valore_se_falso)",
        "params": ["condizione", "valore_se_vero", "valore_se_falso"],
        "params_info": [
            {"nome": "condizione", "tipo": "LOGICO", "desc": "Espressione o cella che restituisce VERO o FALSO."},
            {"nome": "valore_se_vero", "tipo": "GENERICO", "desc": "Valore restituito se la condizione è VERA."},
            {"nome": "valore_se_falso", "tipo": "GENERICO", "desc": "Valore restituito se la condizione è FALSA."}
        ]
    },
    "PIÙ.SE": {
        "en": "IFS",
        "desc": "Verifica più condizioni e restituisce il valore corrispondente alla prima vera.",
        "firma": "PIÙ.SE(condizione1; valore1; [condizione2; valore2; ...])",
        "params": ["condizione1", "valore1", "[condizione2", "valore2; ...]"],
        "params_info": [
            {"nome": "condizione1", "tipo": "LOGICO", "desc": "Prima condizione logica da verificare."},
            {"nome": "valore1", "tipo": "GENERICO", "desc": "Valore restituito se condizione1 è VERA."},
            {"nome": "[condizione2", "tipo": "LOGICO", "desc": "Seconda condizione opzionale."},
            {"nome": "valore2; ...]", "tipo": "GENERICO", "desc": "Valore restituito se condizione2 è VERA."}
        ]
    },
    "SE.ERRORE": {
        "en": "IFERROR",
        "desc": "Restituisce un valore alternativo se la formula genera un errore.",
        "firma": "SE.ERRORE(valore; valore_se_errore)",
        "params": ["valore", "valore_se_errore"],
        "params_info": [
            {"nome": "valore", "tipo": "GENERICO", "desc": "Formula o valore da verificare per eventuali errori."},
            {"nome": "valore_se_errore", "tipo": "GENERICO", "desc": "Valore restituito se la formula genera un errore."}
        ]
    },
    "MEDIA": {
        "en": "AVERAGE",
        "desc": "Calcola la media aritmetica degli argomenti forniti.",
        "firma": "MEDIA(valore1; [valore2; ...])",
        "params": ["valore1", "[valore2; ...]"],
        "params_info": [
            {"nome": "valore1", "tipo": "NUMERO / RANGE", "desc": "Primo valore o intervallo di cui calcolare la media."},
            {"nome": "[valore2; ...]", "tipo": "NUMERO / RANGE", "desc": "Ulteriori valori o intervalli opzionali."}
        ]
    },
    "MAX": {
        "en": "MAX",
        "desc": "Restituisce il valore massimo in un insieme di dati.",
        "firma": "MAX(valore1; [valore2; ...])",
        "params": ["valore1", "[valore2; ...]"],
        "params_info": [
            {"nome": "valore1", "tipo": "NUMERO / RANGE", "desc": "Primo valore o intervallo da valutare."},
            {"nome": "[valore2; ...]", "tipo": "NUMERO / RANGE", "desc": "Ulteriori valori o intervalli opzionali."}
        ]
    },
    "MIN": {
        "en": "MIN",
        "desc": "Restituisce il valore minimo in un insieme di dati.",
        "firma": "MIN(valore1; [valore2; ...])",
        "params": ["valore1", "[valore2; ...]"],
        "params_info": [
            {"nome": "valore1", "tipo": "NUMERO / RANGE", "desc": "Primo valore o intervallo da valutare."},
            {"nome": "[valore2; ...]", "tipo": "NUMERO / RANGE", "desc": "Ulteriori valori o intervalli opzionali."}
        ]
    },
    "CERCA.X": {
        "en": "XLOOKUP",
        "desc": "Cerca una chiave in un intervallo e restituisce il valore corrispondente.",
        "firma": "CERCA.X(chiave; intervallo_ricerca; intervallo_restituzione; [se_non_trovato])",
        "params": ["chiave", "intervallo_ricerca", "intervallo_restituzione", "[se_non_trovato]"],
        "params_info": [
            {"nome": "chiave", "tipo": "GENERICO", "desc": "Valore da cercare nell'intervallo di ricerca."},
            {"nome": "intervallo_ricerca", "tipo": "RANGE", "desc": "Intervallo di celle in cui effettuare la ricerca."},
            {"nome": "intervallo_restituzione", "tipo": "RANGE", "desc": "Intervallo da cui restituire il valore corrispondente."},
            {"nome": "[se_non_trovato]", "tipo": "GENERICO", "desc": "Valore restituito se la chiave non viene trovata."}
        ]
    },
    "FILTRO": {
        "en": "FILTER",
        "desc": "Filtra un intervallo di dati in base a una condizione booleana.",
        "firma": "FILTRO(intervallo; condizione)",
        "params": ["intervallo", "condizione"],
        "params_info": [
            {"nome": "intervallo", "tipo": "RANGE", "desc": "Intervallo di dati da filtrare."},
            {"nome": "condizione", "tipo": "LOGICO / RANGE", "desc": "Array o condizione booleana per il filtro."}
        ]
    },
    "UNICO": {
        "en": "UNIQUE",
        "desc": "Restituisce i valori unici di un intervallo preservando l'ordine.",
        "firma": "UNICO(intervallo)",
        "params": ["intervallo"],
        "params_info": [
            {"nome": "intervallo", "tipo": "RANGE", "desc": "Intervallo di celle da cui estrarre i valori unici."}
        ]
    },
    "ORDINA": {
        "en": "SORT",
        "desc": "Ordina le righe di un intervallo in base a una colonna specificata.",
        "firma": "ORDINA(intervallo; indice_colonna; [crescente])",
        "params": ["intervallo", "indice_colonna", "[crescente]"],
        "params_info": [
            {"nome": "intervallo", "tipo": "RANGE", "desc": "Intervallo di dati da ordinare."},
            {"nome": "indice_colonna", "tipo": "NUMERO", "desc": "Numero della colonna su cui effettuare l'ordinamento."},
            {"nome": "[crescente]", "tipo": "LOGICO", "desc": "VERO per ordine crescente, FALSO per decrescente."}
        ]
    },
    "ANNULLA.SPAZI": {
        "en": "TRIM",
        "desc": "Rimuove gli spazi iniziali, finali e doppi da una stringa.",
        "firma": "ANNULLA.SPAZI(testo)",
        "params": ["testo"],
        "params_info": [
            {"nome": "testo", "tipo": "TESTO", "desc": "Testo o cella da cui rimuovere gli spazi in eccesso."}
        ]
    },
    "TESTO.UNISCI": {
        "en": "TEXTJOIN",
        "desc": "Unisce più stringhe di testo con un delimitatore specificato.",
        "firma": "TESTO.UNISCI(delimitatore; ignora_vuoti; testo1; [testo2; ...])",
        "params": ["delimitatore", "ignora_vuoti", "testo1", "[testo2; ...]"],
        "params_info": [
            {"nome": "delimitatore", "tipo": "TESTO", "desc": "Carattere o stringa usata come separatore tra gli elementi."},
            {"nome": "ignora_vuoti", "tipo": "LOGICO", "desc": "VERO per saltare le celle vuote, FALSO per includerle."},
            {"nome": "testo1", "tipo": "TESTO / RANGE", "desc": "Primo testo, cella o intervallo da unire."},
            {"nome": "[testo2; ...]", "tipo": "TESTO / RANGE", "desc": "Ulteriori testi o intervalli opzionali."}
        ]
    }
}

# Regex per identificare coordinate di cella (es. A1, B12, $C$5, B3:B4)
REGEX_COORDINATE = re.compile(r'^\$?[A-Z]+\$?\d+(:\$?[A-Z]+\$?\d+)?$', re.IGNORECASE)

