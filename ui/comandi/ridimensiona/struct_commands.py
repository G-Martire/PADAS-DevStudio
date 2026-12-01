from PyQt6.QtGui import QUndoCommand
from .utils import ripristina_intestazioni_colonne


class InserisciStrutturaCommand(QUndoCommand):
    """Command Undo/Redo per l'inserimento di N righe o colonne."""
    def __init__(self, grid, index, count, is_col, above_or_left):
        tipo = "Colonna" if is_col else "Riga"
        super().__init__(f"Inserisci {count} {tipo}")
        self.grid = grid
        self.index = index
        self.count = count
        self.is_col = is_col
        self.above_or_left = above_or_left

    def redo(self):
        pos = self.index if self.above_or_left else self.index + 1
        for _ in range(self.count):
            if self.is_col:
                self.grid.insertColumn(pos)
            else:
                self.grid.insertRow(pos)
        if self.is_col:
            ripristina_intestazioni_colonne(self.grid)

    def undo(self):
        pos = self.index if self.above_or_left else self.index + 1
        for _ in range(self.count):
            if self.is_col:
                self.grid.removeColumn(pos)
            else:
                self.grid.removeRow(pos)
        if self.is_col:
            ripristina_intestazioni_colonne(self.grid)


class EliminaStrutturaCommand(QUndoCommand):
    """Command Undo/Redo per l'eliminazione fisica di N righe o colonne."""
    def __init__(self, grid, indices, is_col):
        tipo = "Colonne" if is_col else "Righe"
        super().__init__(f"Elimina {tipo}")
        self.grid = grid
        self.indices = sorted(indices)
        self.is_col = is_col
        self.saved_data = []

    def redo(self):
        self.saved_data.clear()
        if self.is_col:
            for c in reversed(self.indices):
                col_w = self.grid.columnWidth(c)
                col_items = [self.grid.takeItem(r, c) for r in range(self.grid.rowCount())]
                self.saved_data.append((c, col_w, col_items))
                self.grid.removeColumn(c)
            ripristina_intestazioni_colonne(self.grid)
        else:
            for r in reversed(self.indices):
                row_h = self.grid.rowHeight(r)
                row_items = [self.grid.takeItem(r, c) for r in range(self.grid.columnCount())]
                self.saved_data.append((r, row_h, row_items))
                self.grid.removeRow(r)

    def undo(self):
        for idx, size, items in reversed(self.saved_data):
            if self.is_col:
                self.grid.insertColumn(idx)
                self.grid.setColumnWidth(idx, size)
                for r, item in enumerate(items):
                    if item:
                        self.grid.setItem(r, idx, item)
            else:
                self.grid.insertRow(idx)
                self.grid.setRowHeight(idx, size)
                for c, item in enumerate(items):
                    if item:
                        self.grid.setItem(idx, c, item)
        if self.is_col:
            ripristina_intestazioni_colonne(self.grid)


class NascondiStrutturaCommand(QUndoCommand):
    """Command Undo/Redo per nascondere o mostrare righe o colonne."""
    def __init__(self, grid, indices, is_col, nascondi=True):
        tipo = "Colonne" if is_col else "Righe"
        azione = "Nascondi" if nascondi else "Mostra"
        super().__init__(f"{azione} {tipo}")
        self.grid = grid
        self.indices = indices
        self.is_col = is_col
        self.nascondi = nascondi

    def redo(self):
        setter = self.grid.setColumnHidden if self.is_col else self.grid.setRowHidden
        for idx in self.indices:
            setter(idx, self.nascondi)

    def undo(self):
        setter = self.grid.setColumnHidden if self.is_col else self.grid.setRowHidden
        for idx in self.indices:
            setter(idx, not self.nascondi)

