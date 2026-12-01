import re
from PyQt6.QtWidgets import QApplication

# Pattern per riconoscere A1, B4:C5, A:A, A:C, 1:1, 1:10
PATTERN_REF = re.compile(
    r'^\s*([$]?[A-Za-z]+[$]?\d+(?:\s*:\s*[$]?[A-Za-z]+[$]?\d+)?|'
    r'[$]?[A-Za-z]+\s*:\s*[$]?[A-Za-z]+|'
    r'\d+\s*:\s*\d+)\s*$'
)


def riga_colonna_a_excel(row: int, col: int) -> str:
    """Converte indici numerici (0-based) in formato lettera-numero (es: 0,0 -> A1)."""
    lettera = colonna_a_lettera(col)
    return f"{lettera}{row + 1}"


def colonna_a_lettera(col: int) -> str:
    """Converte un indice di colonna (0-based) in lettera Excel (es: 0 -> A, 25 -> Z)."""
    lettera = ""
    c = col + 1
    while c > 0:
        c, mod = divmod(c - 1, 26)
        lettera = chr(65 + mod) + lettera
    return lettera


def ottieni_riferimenti_selezione(grid) -> list:
    """Restituisce la lista di stringhe dei range selezionati (colonne, righe, intervalli o celle)."""
    sel_ranges = grid.selectionModel().selection()
    if not sel_ranges:
        return []

    tot_rows = grid.rowCount()
    tot_cols = grid.columnCount()
    riferimenti = []

    for rng in sel_ranges:
        is_full_col = (rng.top() == 0 and rng.bottom() == tot_rows - 1)
        is_full_row = (rng.left() == 0 and rng.right() == tot_cols - 1)

        # Caso 1: Intera/e Colonna/e (es: A:A oppure A:C)
        if is_full_col and not is_full_row:
            col_start = colonna_a_lettera(rng.left())
            col_end = colonna_a_lettera(rng.right())
            riferimenti.append(f"{col_start}:{col_end}")

        # Caso 2: Intera/e Riga/e (es: 1:1 oppure 1:5)
        elif is_full_row and not is_full_col:
            riferimenti.append(f"{rng.top() + 1}:{rng.bottom() + 1}")

        # Caso 3: Intera Griglia Selezionata
        elif is_full_col and is_full_row:
            col_end = colonna_a_lettera(tot_cols - 1)
            riferimenti.append(f"A1:{col_end}{tot_rows}")

        # Caso 4: Range di celle standard o cella singola
        else:
            top_left = riga_colonna_a_excel(rng.top(), rng.left())
            bottom_right = riga_colonna_a_excel(rng.bottom(), rng.right())

            if top_left == bottom_right:
                riferimenti.append(top_left)
            else:
                riferimenti.append(f"{top_left}:{bottom_right}")

    return riferimenti


def copia_riferimenti_in_clipboard(grid) -> str:
    """Copia i riferimenti selezionati negli appunti in formato testo pulito."""
    refs = ottieni_riferimenti_selezione(grid)
    if not refs:
        return ""

    testo_pulito = "; ".join(refs)
    clipboard = QApplication.clipboard()
    clipboard.setText(testo_pulito)
    return testo_pulito


def estrai_riferimenti_da_testo(testo: str) -> list | None:
    """Analizza il testo negli appunti e restituisce una lista di riferimenti se il formato è valido."""
    if not testo or not testo.strip():
        return None

    parti = [p.strip() for p in re.split(r'[;\n,]+', testo.strip()) if p.strip()]
    if not parti:
        return None

    riferimenti_trovati = []
    for p in parti:
        if PATTERN_REF.match(p):
            riferimenti_trovati.append(p.upper())
        else:
            return None

    return riferimenti_trovati if riferimenti_trovati else None


def formatta_riferimenti(refs: list, modalita: str, ordina: bool = False) -> str:
    """Formatta la lista dei riferimenti (unita o a capo) applicando facoltativamente l'ordinamento."""
    if not refs:
        return ""

    elenco = list(refs)

    if ordina:
        def chiave_ordinamento(ref):
            base = ref.split(":")[0].replace("$", "")
            col_str = "".join(filter(str.isalpha, base))
            row_str = "".join(filter(str.isdigit, base))
            return (col_str, int(row_str) if row_str else 0)

        elenco.sort(key=chiave_ordinamento)

    if modalita == "a_capo":
        return "\n".join(elenco)
    
    return "; ".join(elenco)

