def _col_to_letter(col_idx):
    """Converte un indice di colonna 0-based nella relativa etichetta alfabetica (0->A, 25->Z, 26->AA, ecc.)."""
    result = ""
    col_idx += 1
    while col_idx > 0:
        col_idx, remainder = divmod(col_idx - 1, 26)
        result = chr(65 + remainder) + result
    return result


def ripristina_intestazioni_colonne(grid):
    """Ricalcola e applica la sequenza alfabetica corretta per tutte le colonne della griglia."""
    labels = [_col_to_letter(c) for c in range(grid.columnCount())]
    grid.setHorizontalHeaderLabels(labels)