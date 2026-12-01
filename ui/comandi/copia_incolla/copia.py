from PyQt6.QtWidgets import QApplication
from .riferimenti import copia_riferimenti_in_clipboard


def copia_negli_appunti(grid):
    """Copia la selezione negli appunti in formato tabellare."""
    selection = grid.selectedRanges()
    if not selection:
        return

    r_range = selection[0]
    testo_copiato = []

    for r in range(r_range.topRow(), r_range.bottomRow() + 1):
        riga_vals = []
        for c in range(r_range.leftColumn(), r_range.rightColumn() + 1):
            item = grid.item(r, c)
            riga_vals.append(item.text() if item else "")
        testo_copiato.append("\t".join(riga_vals))

    risultato_finale = "\n".join(testo_copiato)
    QApplication.clipboard().setText(risultato_finale)


def copia_riferimenti_negli_appunti(grid):
    """Copia i riferimenti delle celle/aree selezionate negli appunti (es. A1:B3)."""
    return copia_riferimenti_in_clipboard(grid)