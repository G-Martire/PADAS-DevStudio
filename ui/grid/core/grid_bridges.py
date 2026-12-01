from PyQt6.QtCore import Qt, QRect, QItemSelectionModel
from PyQt6.QtWidgets import QAbstractItemView
from applicazioni.tabelle.ui.grid.core.virtual_item import VirtualItem, VirtualRange



class GridBridgesMixin:
    """Mixin che implementa l'interfaccia adapter per retrocompatibilità con la sintassi QTableWidget."""

    def item(self, row, col):
        return VirtualItem(self.model_dati, row, col)

    def setItem(self, row, col, item):
        if hasattr(item, "text"):
            self.model_dati.setData(self.model_dati.index(row, col), item.text())

    def rowCount(self):
        return self.model_dati.rowCount()

    def columnCount(self):
        return self.model_dati.columnCount()

    def setRowCount(self, rows):
        self.model_dati._rows = rows
        self.model_dati.layoutChanged.emit()

    def setColumnCount(self, cols):
        self.model_dati._cols = cols
        self.model_dati.layoutChanged.emit()

    def setHorizontalHeaderLabels(self, labels):
        for c, label in enumerate(labels):
            self.model_dati.setHeaderData(c, Qt.Orientation.Horizontal, label, Qt.ItemDataRole.DisplayRole)

    @property
    def itemSelectionChanged(self):
        return self.selectionModel().selectionChanged

    def currentItem(self):
        idx = self.currentIndex()
        if idx.isValid():
            return VirtualItem(self.model_dati, idx.row(), idx.column())
        return None

    def selectedRanges(self):
        sel_ranges = self.selectionModel().selection()
        return [VirtualRange(rng.top(), rng.bottom(), rng.left(), rng.right()) for rng in sel_ranges]

    def currentRow(self):
        idx = self.currentIndex()
        return idx.row() if idx.isValid() else -1

    def currentColumn(self):
        idx = self.currentIndex()
        return idx.column() if idx.isValid() else -1

    def setCurrentCell(self, row, col):
        if 0 <= row < self.rowCount() and 0 <= col < self.columnCount():
            idx = self.model_dati.index(row, col)
            self.setCurrentIndex(idx)
            self.selectionModel().select(idx, QItemSelectionModel.SelectionFlag.ClearAndSelect)

    def visualItemRect(self, item):
        if hasattr(item, "row") and hasattr(item, "column"):
            r, c = item.row(), item.column()
            return self.visualRect(self.model_dati.index(r, c))
        return QRect()

    def scrollToItem(self, item, hint=QAbstractItemView.ScrollHint.EnsureVisible):
        if hasattr(item, "row") and hasattr(item, "column"):
            self.scrollTo(self.model_dati.index(item.row(), item.column()), hint)

    def takeItem(self, row, col):
        item = self.item(row, col)
        testo = item.text() if item else ""
        if testo:
            item.setText("")
        return item if testo else None

    def insertRow(self, pos):
        self.model_dati.insertRow(pos)

    def removeRow(self, pos):
        self.model_dati.removeRow(pos)

    def insertColumn(self, pos):
        self.model_dati.insertColumn(pos)

    def removeColumn(self, pos):
        self.model_dati.removeColumn(pos)

    def clearContents(self):
        self.model_dati._data.clear()
        self.model_dati._roles.clear()
        self.model_dati.layoutChanged.emit()

    def clear(self):
        self.clearContents()

