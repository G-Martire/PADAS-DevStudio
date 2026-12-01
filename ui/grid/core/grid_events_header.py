from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt, QItemSelection, QItemSelectionModel


class GridEventsHeaderMixin:
    """Mixin per la gestione delle interazioni ed eventi avanzati sugli header della griglia."""

    def _on_horizontal_header_clicked(self, logicalIndex):
        modifiers = QApplication.keyboardModifiers()
        sel_model = self.selectionModel()
        
        if modifiers & Qt.KeyboardModifier.ShiftModifier:
            start_col = self.currentColumn() if self.currentColumn() >= 0 else logicalIndex
            min_c, max_c = min(start_col, logicalIndex), max(start_col, logicalIndex)
            top_idx = self.model().index(0, min_c)
            bot_idx = self.model().index(self.rowCount() - 1, max_c)
            sel_model.select(QItemSelection(top_idx, bot_idx), QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Columns)
        elif modifiers & Qt.KeyboardModifier.ControlModifier:
            top_idx = self.model().index(0, logicalIndex)
            bot_idx = self.model().index(self.rowCount() - 1, logicalIndex)
            sel_model.select(QItemSelection(top_idx, bot_idx), QItemSelectionModel.SelectionFlag.Toggle | QItemSelectionModel.SelectionFlag.Columns)
        else:
            top_idx = self.model().index(0, logicalIndex)
            bot_idx = self.model().index(self.rowCount() - 1, logicalIndex)
            sel_model.select(QItemSelection(top_idx, bot_idx), QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Columns)

        self.horizontalHeader().viewport().update()
        self.viewport().update()

    def _on_vertical_header_clicked(self, logicalIndex):
        modifiers = QApplication.keyboardModifiers()
        sel_model = self.selectionModel()
        
        if modifiers & Qt.KeyboardModifier.ShiftModifier:
            start_row = self.currentRow() if self.currentRow() >= 0 else logicalIndex
            min_r, max_r = min(start_row, logicalIndex), max(start_row, logicalIndex)
            left_idx = self.model().index(min_r, 0)
            right_idx = self.model().index(max_r, self.columnCount() - 1)
            sel_model.select(QItemSelection(left_idx, right_idx), QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Rows)
        elif modifiers & Qt.KeyboardModifier.ControlModifier:
            left_idx = self.model().index(logicalIndex, 0)
            right_idx = self.model().index(logicalIndex, self.columnCount() - 1)
            sel_model.select(QItemSelection(left_idx, right_idx), QItemSelectionModel.SelectionFlag.Toggle | QItemSelectionModel.SelectionFlag.Rows)
        else:
            left_idx = self.model().index(logicalIndex, 0)
            right_idx = self.model().index(logicalIndex, self.columnCount() - 1)
            sel_model.select(QItemSelection(left_idx, right_idx), QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Rows)

        self.verticalHeader().viewport().update()
        self.viewport().update()

    def _menu_header_orizzontale(self, pos):
        if hasattr(self, "gestore_resize") and self.gestore_resize:
            self.gestore_resize._mostra_menu_header(pos, is_col=True)

    def _menu_header_verticale(self, pos):
        if hasattr(self, "gestore_resize") and self.gestore_resize:
            self.gestore_resize._mostra_menu_header(pos, is_col=False)

    def _aggiorna_ricalcolo_globale(self):
        # L'importazione è posizionata all'interno del metodo per evitare l'import circolare all'avvio
        from applicazioni.tabelle.engine.parser import prepara_formula_per_esecuzione

        self.blockSignals(True)
        try:
            for r in range(self.rowCount()):
                for c in range(self.columnCount()):
                    item = self.item(r, c)
                    if item:
                        testo = item.text()
                        if testo and testo.startswith("="):
                            try:
                                info = prepara_formula_per_esecuzione(testo, lingua_utente=self.lingua_utente, grid_widget=self)
                                val_calc = info["valore_calcolato"]
                                item.setData(112, testo)
                                item.setData(105, val_calc)
                            except Exception:
                                pass
                        else:
                            if item.data(105) is not None and not isinstance(item.data(105), dict):
                                item.setData(105, None)
                            if item.data(112) is not None:
                                item.setData(112, None)
        finally:
            self.blockSignals(False)
            self.viewport().update()

