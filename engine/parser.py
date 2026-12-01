import re
from typing import Tuple, Dict, Any, List
from applicazioni.tabelle.engine.lookup import XLOOKUP, FILTER, UNIQUE, SORT
from applicazioni.tabelle.engine.math_stats import SUMIF, COUNTIF, AVERAGEIF, SUM, AVERAGE, MAX, MIN
from applicazioni.tabelle.engine.logic import IF, IFS, IFERROR, AND, OR, NOT

# ==============================================================================
# 1. DIZIONARIO TRADUZIONE FUNZIONI (IT <-> EN)
# ==============================================================================
MAPPA_FUNZIONI_IT_EN: Dict[str, str] = {
    "SE": "IF",
    "PIÙ.SE": "IFS",
    "SE.ERRORE": "IFERROR",
    "E": "AND",
    "O": "OR",
    "NON": "NOT",
    "CERCA.X": "XLOOKUP",
    "CERCA.VERT": "VLOOKUP",
    "FILTRO": "FILTER",
    "UNICO": "UNIQUE",
    "ORDINA": "SORT",
    "SOMMA": "SUM",
    "SOMMA.SE": "SUMIF",
    "CONTA.SE": "COUNTIF",
    "MEDIA": "AVERAGE",
    "MEDIA.SE": "AVERAGEIF",
    "MAX": "MAX",
    "MIN": "MIN",
    "ANNULLA.SPAZI": "TRIM",
    "TESTO.UNISCI": "TEXTJOIN",
    "STRINGA.ESTRAI": "MID",
    "MAIUSC": "UPPER",
    "MINUSC": "LOWER",
    "ASSOLUTO": "ABS",
}

MAPPA_FUNZIONI_EN_IT: Dict[str, str] = {v: k for k, v in MAPPA_FUNZIONI_IT_EN.items()}

# ==============================================================================
# 2. METADATI E PROPRIETÀ DELLE FUNZIONI
# ==============================================================================
METADATI_FUNZIONI: Dict[str, Dict[str, Any]] = {
    "SUM": {"valutazione_parziale": True},
    "AVERAGE": {"valutazione_parziale": True},
    "MAX": {"valutazione_parziale": True},
    "MIN": {"valutazione_parziale": True},
    "IF": {"valutazione_parziale": False},
    "IFS": {"valutazione_parziale": False},
    "IFERROR": {"valutazione_parziale": False},
    "AND": {"valutazione_parziale": False},
    "OR": {"valutazione_parziale": False},
    "NOT": {"valutazione_parziale": False},
    "XLOOKUP": {"valutazione_parziale": False},
    "FILTER": {"valutazione_parziale": False},
    "UNIQUE": {"valutazione_parziale": False},
    "SORT": {"valutazione_parziale": False},
    "SUMIF": {"valutazione_parziale": False},
    "COUNTIF": {"valutazione_parziale": False},
    "AVERAGEIF": {"valutazione_parziale": False},
    "ABS": {"valutazione_parziale": False},
}

def separa_commenti_formula(formula_raw: str) -> Tuple[str, str]:
    """
    Separa la formula reale dai commenti inline (#, '''...''', \"\"\"...\").
    Preserva la struttura multi-riga originaria (\n) per la formattazione dei passaggi.
    Restituisce: (formula_pulita, stringa_commenti)
    """
    if not formula_raw or not formula_raw.startswith("="):
        return formula_raw, ""

    testo = formula_raw[1:]
    commenti_estratti = []

    pattern = r'(\'\'\'[\s\S]*?\'\'\'|\"\"\"[\s\S]*?\"\"\")|(#.*)|("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'

    def _sostituisci_token(match):
        commento_multi = match.group(1)
        commento_singolo = match.group(2)
        stringa_literal = match.group(3)

        if commento_multi:
            commenti_estratti.append(commento_multi.strip())
            return "\n"
        elif commento_singolo:
            commenti_estratti.append(commento_singolo.strip())
            return ""
        elif stringa_literal:
            return stringa_literal

        return match.group(0)

    testo_pulito = re.sub(pattern, _sostituisci_token, testo)

    righe_pulite = [riga.strip() for riga in testo_pulito.splitlines() if riga.strip()]
    formula_pulita = f"={'\n'.join(righe_pulite)}" if righe_pulite else ""
    str_commenti = "\n".join(commenti_estratti)
    
    return formula_pulita, str_commenti

def normalizza_formula_in_inglese(formula_pulita: str) -> str:
    """
    Converte qualsiasi formula (IT o EN) nella versione CANONICA INGLESE:
    - Traduce i nomi delle funzioni IT in EN (es. SOMMA -> SUM, SE -> IF)
    - Converte i separatori di argomenti ';' in ',' (proteggendo le stringhe)
    """
    if not formula_pulita or not formula_pulita.startswith("="):
        return formula_pulita

    testo = formula_pulita[1:]

    def _sostituisci_funzione(match):
        nome_fn = match.group(1).upper()
        nome_en = MAPPA_FUNZIONI_IT_EN.get(nome_fn, nome_fn)
        return f"{nome_en}("

    pattern_funzione = r"\b([A-Za-zÀ-ù\.]+)\s*\("
    testo = re.sub(pattern_funzione, _sostituisci_funzione, testo)

    pattern_stringhe_e_separatori = r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')|(;)'

    def _sostituisci_separatore(match):
        stringa_literal = match.group(1)
        separatore = match.group(2)
        if stringa_literal:
            return stringa_literal
        elif separatore:
            return ","
        return match.group(0)

    testo = re.sub(pattern_stringhe_e_separatori, _sostituisci_separatore, testo)

    return f"={testo}"

def localizza_formula_in_italiano(formula_inglese: str) -> str:
    """
    Converte la formula CANONICA INGLESE nella versione LOCALIZZATA ITALIANA:
    - Traduce i nomi delle funzioni EN in IT (es. SUM -> SOMMA, IF -> SE)
    - Converte i separatori di argomenti ',' in ';' (proteggendo le stringhe)
    """
    if not formula_inglese or not formula_inglese.startswith("="):
        return formula_inglese

    testo = formula_inglese[1:]

    def _sostituisci_funzione(match):
        nome_fn = match.group(1).upper()
        nome_it = MAPPA_FUNZIONI_EN_IT.get(nome_fn, nome_fn)
        return f"{nome_it}("

    pattern_funzione = r"\b([A-Za-z\.]+)\s*\("
    testo = re.sub(pattern_funzione, _sostituisci_funzione, testo)

    pattern_stringhe_e_separatori = r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')|(,)'

    def _sostituisci_separatore(match):
        stringa_literal = match.group(1)
        separatore = match.group(2)
        if stringa_literal:
            return stringa_literal
        elif separatore:
            return ";"
        return match.group(0)

    testo = re.sub(pattern_stringhe_e_separatori, _sostituisci_separatore, testo)

    return f"={testo}"

def coord_in_indici(coord_str: str) -> Tuple[int, int]:
    match = re.match(r"^([A-Za-z]+)(\d+)$", coord_str.strip())
    if not match:
        return (-1, -1)
    
    col_str, row_str = match.groups()
    col_str = col_str.upper()
    
    col_idx = 0
    for char in col_str:
        col_idx = col_idx * 26 + (ord(char) - ord('A'))
        
    row_idx = int(row_str) - 1
    return (row_idx, col_idx)

def ottieni_valore_cella_risolto(grid_widget, r: int, c: int) -> str:
    item = grid_widget.item(r, c)
    if not item:
        return "0"

    valore_calcolato = item.data(105) if item.data(105) is not None else item.data(115)

    if valore_calcolato is not None and not isinstance(valore_calcolato, dict):
        val_txt = str(valore_calcolato).strip()
    else:
        val_txt = item.text().strip() if item.text() else "0"

    if not val_txt:
        return "0"

    try:
        float(val_txt.replace(",", "."))
        return val_txt.replace(",", ".")
    except ValueError:
        return f'"{val_txt}"'

def _formatta_valore_pulito(val: Any) -> str:
    """Formatta i numeri rimuovendo lo '.0' se sono interi e pulendo le stringhe."""
    if isinstance(val, (int, float)):
        if float(val).is_integer():
            return str(int(val))
        return str(round(val, 4))
    val_str = str(val).strip()
    try:
        f = float(val_str.replace('"', '').replace(',', '.'))
        if f.is_integer():
            return str(int(f))
        return str(round(f, 4))
    except ValueError:
        return val_str

def valuta_formula(formula_canonica_en: str, grid_widget=None) -> str:
    if not formula_canonica_en or not formula_canonica_en.startswith("="):
        return formula_canonica_en

    formula_senza_commenti, _ = separa_commenti_formula(formula_canonica_en)
    # Rimuove il cursore '|' e sostituisce i '\n' con spazi per evitare SyntaxError in eval
    espressione = formula_senza_commenti[1:].replace("|", "").replace("\n", " ").strip()
    
    if not espressione:
        return ""

    def _sostituisci_range(match):
        start_coord, end_coord = match.group(1), match.group(2)
        r1, c1 = coord_in_indici(start_coord)
        r2, c2 = coord_in_indici(end_coord)
        
        if r1 < 0 or c1 < 0 or r2 < 0 or c2 < 0 or not grid_widget:
            return "[]"
        
        min_r, max_r = min(r1, r2), max(r1, r2)
        min_c, max_c = min(c1, c2), max(c1, c2)
        
        valori_range = []
        for r in range(min_r, max_r + 1):
            for c in range(min_c, max_c + 1):
                val_str = ottieni_valore_cella_risolto(grid_widget, r, c)
                try:
                    val_num = float(val_str.replace('"', '').replace(',', '.'))
                    valori_range.append(val_num)
                except ValueError:
                    valori_range.append(val_str)
                    
        return str(valori_range)

    pattern_range = r'\b([A-Za-z]+\d+):([A-Za-z]+\d+)\b'
    espressione_con_range = re.sub(pattern_range, _sostituisci_range, espressione)

    def _sostituisci_cella(match):
        coord = match.group(0)
        r, c = coord_in_indici(coord)
        if r >= 0 and c >= 0 and grid_widget:
            return ottieni_valore_cella_risolto(grid_widget, r, c)
        return "0"

    pattern_celle = r'\b[A-Za-z]+\d+\b'
    espressione_valutabile = re.sub(pattern_celle, _sostituisci_cella, espressione_con_range)

    pattern_operatori = r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')|(<>)|(?<![<>=!])=(?!=)'

    def _sostituisci_operatori(match):
        stringa_literal = match.group(1)
        diverso = match.group(2)
        if stringa_literal:
            return stringa_literal
        elif diverso:
            return "!="
        return "=="

    espressione_valutabile = re.sub(pattern_operatori, _sostituisci_operatori, espressione_valutabile)

    open_p = espressione_valutabile.count('(')
    close_p = espressione_valutabile.count(')')
    if open_p > close_p:
        espressione_valutabile += ")" * (open_p - close_p)

    context_funzioni = {
        "__builtins__": None,
        "IF": IF, "IFS": IFS, "IFERROR": IFERROR, "AND": AND, "OR": OR, "NOT": NOT,
        "XLOOKUP": XLOOKUP, "FILTER": FILTER, "UNIQUE": UNIQUE, "SORT": SORT,
        "SUMIF": SUMIF, "COUNTIF": COUNTIF, "AVERAGEIF": AVERAGEIF,
        "SUM": SUM, "AVERAGE": AVERAGE, "MAX": MAX, "MIN": MIN, "ABS": abs
    }

    try:
        risultato = eval(espressione_valutabile, context_funzioni, {})
        if isinstance(risultato, float) and risultato.is_integer():
            return str(int(risultato))
        return str(risultato)
    except SyntaxError:
        return "#ERR_SINTASSI!"
    except ZeroDivisionError:
        return "#DIV/0!"
    except Exception:
        return "#ERRORE!"

def valuta_formula_con_passaggi(formula_canonica_en: str, grid_widget=None, lingua_utente: str = "it") -> Tuple[str, List[str]]:
    """Valuta la formula riducendo in parallelo le sotto-funzioni e calcolando parzialmente gli argomenti aggregabili."""
    if not formula_canonica_en or not formula_canonica_en.startswith("="):
        return formula_canonica_en, [formula_canonica_en] if formula_canonica_en else []

    formula_senza_commenti, _ = separa_commenti_formula(formula_canonica_en)
    espressione = formula_senza_commenti[1:].strip()
    
    if not espressione:
        return "", []

    passaggi = []

    def _con_uguale_bold(testo: str) -> str:
        t = testo.strip()
        if t.startswith("="):
            return f"<b>=</b> {t[1:].strip()}"
        return f"<b>=</b> {t}"

    # Passo 0: Formula visiva iniziale in Inglese
    passaggi.append(_con_uguale_bold(f"={espressione}"))

    context_funzioni = {
        "__builtins__": None,
        "IF": IF, "IFS": IFS, "IFERROR": IFERROR, "AND": AND, "OR": OR, "NOT": NOT,
        "XLOOKUP": XLOOKUP, "FILTER": FILTER, "UNIQUE": UNIQUE, "SORT": SORT,
        "SUMIF": SUMIF, "COUNTIF": COUNTIF, "AVERAGEIF": AVERAGEIF,
        "SUM": SUM, "AVERAGE": AVERAGE, "MAX": MAX, "MIN": MIN, "ABS": abs
    }

    pattern_range = r'\b([A-Za-z]+\d+):([A-Za-z]+\d+)\b'
    pattern_celle = r'\b[A-Za-z]+\d+\b'

    def _get_range_data_raw(match):
        start_coord, end_coord = match.group(1), match.group(2)
        r1, c1 = coord_in_indici(start_coord)
        r2, c2 = coord_in_indici(end_coord)
        if r1 < 0 or c1 < 0 or r2 < 0 or c2 < 0 or not grid_widget:
            return []
        min_r, max_r, min_c, max_c = min(r1, r2), max(r1, r2), min(c1, c2), max(c1, c2)
        valori_raw = []
        for r in range(min_r, max_r + 1):
            for c in range(min_c, max_c + 1):
                val_str = ottieni_valore_cella_risolto(grid_widget, r, c)
                try:
                    valori_raw.append(float(val_str.replace('"', '').replace(',', '.')))
                except ValueError:
                    valori_raw.append(val_str)
        return valori_raw

    def _get_range_display(match):
        valori_raw = _get_range_data_raw(match)
        if not valori_raw:
            return "[]"
        valori_puliti = [_formatta_valore_pulito(v) for v in valori_raw]
        sep = ", "
        if len(valori_puliti) > 3:
            return f"[{sep.join(valori_puliti[:3])}, [+{len(valori_puliti)-3}]]"
        return f"[{sep.join(valori_puliti)}]"

    def _sostituisci_cella_disp(match):
        coord = match.group(0)
        r, c = coord_in_indici(coord)
        if r >= 0 and c >= 0 and grid_widget:
            return _formatta_valore_pulito(ottieni_valore_cella_risolto(grid_widget, r, c))
        return "0"

    # Passo 1: Espansione Range e Celle nel formato compatto [1, 3, 0, [+6]]
    expr_disp = re.sub(pattern_range, _get_range_display, espressione)
    expr_disp = re.sub(pattern_celle, _sostituisci_cella_disp, expr_disp)

    # Passo 1.2: Riduzione PARALLELA e Valutazione Parziale degli argomenti aggregabili (senza \n per eval)
    expr_eval_pulita = espressione.replace("\n", " ")
    expr_eval_base = re.sub(pattern_range, lambda m: str(_get_range_data_raw(m)), expr_eval_pulita)
    expr_eval_base = re.sub(pattern_celle, _sostituisci_cella_disp, expr_eval_base)

    f_passo1_bold = _con_uguale_bold(f"={expr_disp}")
    if f_passo1_bold != passaggi[-1]:
        passaggi.append(f_passo1_bold)

    # Passo 2: Riduzione PARALLELA e Valutazione Parziale degli argomenti aggregabili
    pattern_innermost_fn = r'\b(IF|IFS|IFERROR|AND|OR|NOT|XLOOKUP|FILTER|UNIQUE|SORT|SUMIF|COUNTIF|AVERAGEIF|SUM|AVERAGE|MAX|MIN|ABS)\s*\(([^()]*)\)'

    curr_disp = expr_disp
    curr_eval = expr_eval_base

    for _ in range(10):
        matches_eval = list(re.finditer(pattern_innermost_fn, curr_eval))
        matches_disp = list(re.finditer(pattern_innermost_fn, curr_disp))

        if not matches_eval or not matches_disp:
            break

        sostituzioni_eval = []
        sostituzioni_disp = []

        for m_ev, m_di in zip(matches_eval, matches_disp):
            fn_name = m_ev.group(1).upper()
            fn_code_ev = m_ev.group(0)
            meta = METADATI_FUNZIONI.get(fn_name, {"valutazione_parziale": False})

            try:
                res = eval(fn_code_ev, context_funzioni, {})
                res_str = _formatta_valore_pulito(res)
            except Exception:
                res_str = "!ERRORE"

            sostituzioni_eval.append((m_ev.span(), res_str))
            sostituzioni_disp.append((m_di.span(), res_str))

            # Gestione Valutazione Parziale: Se la funzione consente la valutazione parziale (es. SUM),
            # riduciamo anche gli argomenti di tipo array/range già presenti nella funzione madre
            if meta.get("valutazione_parziale", False):
                pattern_array_disp = r'\[[^\[\]]*\]'
                curr_disp = re.sub(
                    rf'\b{fn_name}\s*\(\s*{pattern_array_disp}\s*,',
                    f'{fn_name}({res_str},',
                    curr_disp
                )

        # Applica le sostituzioni da destra verso sinistra per preservare gli indici
        new_eval = curr_eval
        new_disp = curr_disp

        for (start_ev, end_ev), res_str in reversed(sostituzioni_eval):
            new_eval = new_eval[:start_ev] + res_str + new_eval[end_ev:]

        for (start_di, end_di), res_str in reversed(sostituzioni_disp):
            new_disp = new_disp[:start_di] + res_str + new_disp[end_di:]

        curr_eval = new_eval
        curr_disp = new_disp

        f_step_bold = _con_uguale_bold(f"={curr_disp}")
        if f_step_bold != passaggi[-1]:
            passaggi.append(f_step_bold)

    # Passo Finale: Calcolo algebrico conclusivo
    valore_raw = valuta_formula(formula_canonica_en, grid_widget=grid_widget)
    valore_finale = _formatta_valore_pulito(valore_raw)

    f_passo_fin = _con_uguale_bold(f"={valore_finale}")
    if f_passo_fin != passaggi[-1]:
        passaggi.append(f_passo_fin)

    return valore_finale, passaggi

def prepara_formula_per_esecuzione(formula_grezza: str, lingua_utente: str = "it", grid_widget=None) -> Dict[str, Any]:
    """Prepara ed esegue la formula in modo puro su architettura canonica in Inglese."""
    formula_pulita, commenti = separa_commenti_formula(formula_grezza)
    formula_canonica_en = normalizza_formula_in_inglese(formula_pulita)
    
    valore_calcolato, passaggi_calcolo = valuta_formula_con_passaggi(
        formula_canonica_en, 
        grid_widget=grid_widget, 
        lingua_utente=lingua_utente
    )

    return {
        "sorgente_grezzo": formula_grezza,
        "formula_pulita": formula_pulita,
        "formula_canonica_en": formula_canonica_en,
        "formula_visiva": formula_canonica_en,
        "commenti": commenti,
        "valore_calcolato": valore_calcolato,
        "passaggi_calcolo": passaggi_calcolo
    }




