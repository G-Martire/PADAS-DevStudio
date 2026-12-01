from PyQt6.QtCore import Qt, QAbstractTableModel, QModelIndex


class PadasTableModel(QAbstractTableModel):
    """Modello dati virtualizzato a Matrice Sparsa: memorizza solo celle valorizzate per massima velocità e zero spreco di RAM."""
    def __init__(self, rows=1000, cols=26, parent=None):
        super().__init__(parent)
        self._rows = rows
        self._cols = cols
        self._data = {}       # {(r, c): testo_visibile}
        self._roles = {}      # {(r, c, role): valore}

    def rowCount(self, parent=QModelIndex()):
        return self._rows

    def columnCount(self, parent=QModelIndex()):
        return self._cols

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        r, c = index.row(), index.column()

        if role in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole):
            return self._data.get((r, c), "")
        
        return self._roles.get((r, c, role), None)

    def setData(self, index, value, role=Qt.ItemDataRole.EditRole):
        if not index.isValid():
            return False
        r, c = index.row(), index.column()

        if role in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole):
            self._data[(r, c)] = str(value) if value is not None else ""
        else:
            if value is None:
                self._roles.pop((r, c, role), None)
            else:
                self._roles[(r, c, role)] = value

        self.dataChanged.emit(index, index, [role])
        return True

    def flags(self, index):
        if not index.isValid():
            return Qt.ItemFlag.NoItemFlags
        return Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsEditable

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return chr(65 + section) if section < 26 else f"Col{section+1}"
        return super().headerData(section, orientation, role)

    def setHeaderData(self, section, orientation, value, role=Qt.ItemDataRole.DisplayRole):
        return False

    def insertColumn(self, pos):
        """Inserisce una colonna spostando a destra i dati esistenti."""
        nuovi_dati = {}
        nuovi_roles = {}
        for (r, c), val in self._data.items():
            if c >= pos:
                nuovi_dati[(r, c + 1)] = val
            else:
                nuovi_dati[(r, c)] = val
        for (r, c, role), val in self._roles.items():
            if c >= pos:
                nuovi_roles[(r, c + 1, role)] = val
            else:
                nuovi_roles[(r, c, role)] = val
        self._data = nuovi_dati
        self._roles = nuovi_roles
        self._cols += 1
        self.layoutChanged.emit()

    def removeColumn(self, pos):
        """Rimuove una colonna e riallinea i dati successivi."""
        nuovi_dati = {}
        nuovi_roles = {}
        for (r, c), val in self._data.items():
            if c == pos:
                continue
            elif c > pos:
                nuovi_dati[(r, c - 1)] = val
            else:
                nuovi_dati[(r, c)] = val
        for (r, c, role), val in self._roles.items():
            if c == pos:
                continue
            elif c > pos:
                nuovi_roles[(r, c - 1, role)] = val
            else:
                nuovi_roles[(r, c, role)] = val
        self._data = nuovi_dati
        self._roles = nuovi_roles
        self._cols = max(1, self._cols - 1)
        self.layoutChanged.emit()

    def insertRow(self, pos):
        """Inserisce una riga spostando in basso i dati esistenti."""
        nuovi_dati = {}
        nuovi_roles = {}
        for (r, c), val in self._data.items():
            if r >= pos:
                nuovi_dati[(r + 1, c)] = val
            else:
                nuovi_dati[(r, c)] = val
        for (r, c, role), val in self._roles.items():
            if r >= pos:
                nuovi_roles[(r + 1, c, role)] = val
            else:
                nuovi_roles[(r, c, role)] = val
        self._data = nuovi_dati
        self._roles = nuovi_roles
        self._rows += 1
        self.layoutChanged.emit()

    def removeRow(self, pos):
        """Rimuove una riga e riallinea i dati successivi."""
        nuovi_dati = {}
        nuovi_roles = {}
        for (r, c), val in self._data.items():
            if r == pos:
                continue
            elif r > pos:
                nuovi_dati[(r - 1, c)] = val
            else:
                nuovi_dati[(r, c)] = val
        for (r, c, role), val in self._roles.items():
            if r == pos:
                continue
            elif r > pos:
                nuovi_roles[(r - 1, c, role)] = val
            else:
                nuovi_roles[(r, c, role)] = val
        self._data = nuovi_dati
        self._roles = nuovi_roles
        self._rows = max(1, self._rows - 1)
        self.layoutChanged.emit()

