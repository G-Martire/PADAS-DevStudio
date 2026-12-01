from PyQt6.QtCore import QItemSelection, QItemSelectionRange, QItemSelectionModel
from applicazioni.tabelle.ui.comandi.condizionale import col_to_idx


def seleziona_intervallo_grafico(grid, intervallo_str):
    """Seleziona visivamente sulla griglia l'intervallo passato come stringa (es. 'A1:B10')."""
    grid.blockSignals(True)
    selection = QItemSelection()
    blocchi = intervallo_str.split(";")

    for b in blocchi:
        b = b.strip()
        parti = b.split(":")
        try:
            def _parse_cell(c_str):
                c_code = "".join([c for c in c_str if c.isalpha()])
                r_code = "".join([c for c in c_str if c.isdigit()])
                return int(r_code) - 1, col_to_idx(c_code)

            r1, c1 = _parse_cell(parti[0])
            r2, c2 = _parse_cell(parti[1]) if len(parti) > 1 else (r1, c1)

            top_left = grid.model().index(r1, c1)
            bottom_right = grid.model().index(r2, c2)
            selection.append(QItemSelectionRange(top_left, bottom_right))
        except Exception:
            continue

    grid.selectionModel().select(
        selection,
        QItemSelectionModel.SelectionFlag.ClearAndSelect
    )
    grid.blockSignals(False)


def estrai_intervallo_da_selezione(grid):
    """Restituisce la stringa formattata rappresentativa delle celle selezionate."""
    ranges = grid.selectedRanges()
    if not ranges:
        return ""
    str_list = []
    for r_sel in ranges:
        c1 = f"{chr(ord('A') + r_sel.leftColumn())}{r_sel.topRow() + 1}"
        c2 = f"{chr(ord('A') + r_sel.rightColumn())}{r_sel.bottomRow() + 1}"
        str_list.append(c1 if c1 == c2 else f"{c1}:{c2}")
    
    return "; ".join(str_list)