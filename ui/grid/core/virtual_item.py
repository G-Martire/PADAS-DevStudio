from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QBrush, QColor


class VirtualRange:
    """Classe di supporto per emulare QTableWidgetSelectionRange in QTableView."""
    def __init__(self, top, bottom, left, right):
        self._top = top
        self._bottom = bottom
        self._left = left
        self._right = right

    def topRow(self):
        return self._top

    def bottomRow(self):
        return self._bottom

    def leftColumn(self):
        return self._left

    def rightColumn(self):
        return self._right


class VirtualItem:
    """Wrapper leggero per garantire la piena retrocompatibilità con la sintassi item(r, c)."""
    def __init__(self, model, row, col):
        self.model = model
        self._row = row
        self._col = col

    def row(self):
        return self._row

    def column(self):
        return self._col

    def text(self):
        idx = self.model.index(self._row, self._col)
        return self.model.data(idx, Qt.ItemDataRole.DisplayRole) or ""

    def setText(self, val):
        idx = self.model.index(self._row, self._col)
        self.model.setData(idx, val, Qt.ItemDataRole.EditRole)

    def data(self, role):
        idx = self.model.index(self._row, self._col)
        return self.model.data(idx, role)

    def setData(self, role, val):
        idx = self.model.index(self._row, self._col)
        self.model.setData(idx, val, role)

    def font(self):
        f = self.data(Qt.ItemDataRole.FontRole)
        return f if isinstance(f, QFont) else QFont()

    def setFont(self, font):
        self.setData(Qt.ItemDataRole.FontRole, font)

    def background(self):
        bg = self.data(Qt.ItemDataRole.BackgroundRole)
        if isinstance(bg, (QBrush, QColor)):
            return bg
        return QBrush(Qt.BrushStyle.NoBrush)

    def setBackground(self, bg):
        self.setData(Qt.ItemDataRole.BackgroundRole, bg)

    def foreground(self):
        fg = self.data(Qt.ItemDataRole.ForegroundRole)
        if isinstance(fg, (QBrush, QColor)):
            return fg
        return QBrush(QColor("black"))

    def setForeground(self, fg):
        self.setData(Qt.ItemDataRole.ForegroundRole, fg)

    def textAlignment(self):
        align = self.data(Qt.ItemDataRole.TextAlignmentRole)
        return align if align is not None else 0

