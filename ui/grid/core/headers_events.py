from PyQt6.QtWidgets import QHeaderView
from PyQt6.QtCore import Qt, QItemSelection, QItemSelectionModel
from applicazioni.tabelle.ui.grid.core.headers_paint import HeaderPaintMixin


class HeaderMultilivelloEditabile(HeaderPaintMixin, QHeaderView):
    """Header con supporto al disegno fisso, emulazione colore per blocchi, evidenziamento indici e selezione a trascinamento."""

    def __init__(self, orientation, parent_grid):
        super().__init__(orientation, parent_grid)
        self.grid = parent_grid
        self._drag_start_idx = None
        self._last_drag_idx = None
        self._anchor_idx = None

    def _is_su_bordo_ridimensionamento(self, pos):
        """Rileva se il mouse è vicino alla linea di demarcazione (per consentire il resize)."""
        idx = self.logicalIndexAt(pos)
        if idx < 0:
            return False
        pos_sec = self.sectionViewportPosition(idx)
        sz_sec = self.sectionSize(idx)
        pos_rel = pos.x() if self.orientation() == Qt.Orientation.Horizontal else pos.y()
        soglia = 5
        return abs(pos_rel - pos_sec) <= soglia or abs(pos_rel - (pos_sec + sz_sec)) <= soglia

    def mousePressEvent(self, event):
        pos = event.pos()
        
        if self._is_su_bordo_ridimensionamento(pos):
            super().mousePressEvent(event)
            return

        logical_idx = self.logicalIndexAt(pos)
        if logical_idx >= 0:
            if event.button() == Qt.MouseButton.LeftButton:
                modifiers = event.modifiers()
                sel_model = self.grid.selectionModel()
                is_horiz = (self.orientation() == Qt.Orientation.Horizontal)
                
                # 1. SHIFT + CLICK (Selezione continua A -> C)
                if modifiers & Qt.KeyboardModifier.ShiftModifier:
                    anchor = self._anchor_idx if self._anchor_idx is not None else logical_idx
                    min_idx = min(anchor, logical_idx)
                    max_idx = max(anchor, logical_idx)
                    
                    if is_horiz:
                        top_idx = self.grid.model().index(0, min_idx)
                        bot_idx = self.grid.model().index(self.grid.rowCount() - 1, max_idx)
                        sel_model.select(QItemSelection(top_idx, bot_idx), QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Columns)
                    else:
                        left_idx = self.grid.model().index(min_idx, 0)
                        right_idx = self.grid.model().index(max_idx, self.grid.columnCount() - 1)
                        sel_model.select(QItemSelection(left_idx, right_idx), QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Rows)
                
                # 2. CTRL + CLICK (Aggiunta/Commutazione selezione)
                elif modifiers & Qt.KeyboardModifier.ControlModifier:
                    self._anchor_idx = logical_idx
                    self._drag_start_idx = logical_idx
                    self._last_drag_idx = logical_idx
                    
                    if is_horiz:
                        top_idx = self.grid.model().index(0, logical_idx)
                        bot_idx = self.grid.model().index(self.grid.rowCount() - 1, logical_idx)
                        sel_model.select(QItemSelection(top_idx, bot_idx), QItemSelectionModel.SelectionFlag.Toggle | QItemSelectionModel.SelectionFlag.Columns)
                    else:
                        left_idx = self.grid.model().index(logical_idx, 0)
                        right_idx = self.grid.model().index(logical_idx, self.grid.columnCount() - 1)
                        sel_model.select(QItemSelection(left_idx, right_idx), QItemSelectionModel.SelectionFlag.Toggle | QItemSelectionModel.SelectionFlag.Rows)
                
                # 3. CLICK STANDARD
                else:
                    self._anchor_idx = logical_idx
                    self._drag_start_idx = logical_idx
                    self._last_drag_idx = logical_idx
                    
                    if is_horiz:
                        top_idx = self.grid.model().index(0, logical_idx)
                        bot_idx = self.grid.model().index(self.grid.rowCount() - 1, logical_idx)
                        sel_model.select(QItemSelection(top_idx, bot_idx), QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Columns)
                    else:
                        left_idx = self.grid.model().index(logical_idx, 0)
                        right_idx = self.grid.model().index(logical_idx, self.grid.columnCount() - 1)
                        sel_model.select(QItemSelection(left_idx, right_idx), QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Rows)
                
                self.viewport().update()
                self.grid.viewport().update()
                return

            elif event.button() == Qt.MouseButton.RightButton:
                if self.orientation() == Qt.Orientation.Horizontal:
                    self.grid._menu_header_orizzontale(pos)
                else:
                    self.grid._menu_header_verticale(pos)
                return

        super().mousePressEvent(event)
        
    def mouseMoveEvent(self, event):
        if self._drag_start_idx is not None and (event.buttons() & Qt.MouseButton.LeftButton):
            pos = event.pos()
            logical_idx = self.logicalIndexAt(pos)
            
            if logical_idx >= 0 and logical_idx != self._last_drag_idx:
                self._last_drag_idx = logical_idx
                sel_model = self.grid.selectionModel()
                min_idx = min(self._drag_start_idx, logical_idx)
                max_idx = max(self._drag_start_idx, logical_idx)
                
                if self.orientation() == Qt.Orientation.Horizontal:
                    top_idx = self.grid.model().index(0, min_idx)
                    bot_idx = self.grid.model().index(self.grid.rowCount() - 1, max_idx)
                    sel_model.select(QItemSelection(top_idx, bot_idx), QItemSelectionModel.SelectionFlag.ClearAndSelect | QItemSelectionModel.SelectionFlag.Columns)
                else:
                    left_idx = self.grid.model().index(min_idx, 0)
                    right_idx = self.grid.model().index(max_idx, self.grid.columnCount() - 1)
                    sel_model.select(QItemSelection(left_idx, right_idx), QItemSelectionModel.SelectionFlag.ClearAndSelect | QItemSelectionModel.SelectionFlag.Rows)
                
                self.viewport().update()
                self.grid.viewport().update()
                return

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_start_idx = None
            self._last_drag_idx = None
        super().mouseReleaseEvent(event)

