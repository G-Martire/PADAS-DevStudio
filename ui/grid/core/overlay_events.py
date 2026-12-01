from PyQt6.QtWidgets import QLineEdit, QTableWidgetItem
from PyQt6.QtCore import QRect, QItemSelectionModel
from applicazioni.tabelle.ui.grid.core.overlay_paint import OverlayPaintMixin


class PadasStickyOverlay(OverlayPaintMixin):
    """Overlay fluttuante con gestione dell'interazione mouse ed editing al volo per celle bloccate."""

    def mousePressEvent(self, event):
        v_pinned = self.grid.gestore_blocchi.get_righe_bloccate_attive() if hasattr(self.grid, "gestore_blocchi") else {}
        h_pinned = self.grid.gestore_blocchi.get_colonne_bloccate_attive() if hasattr(self.grid, "gestore_blocchi") else {}
        pos = event.pos()

        target_row, target_col, _ = self._trova_info_da_pos(pos, v_pinned, h_pinned)

        if target_row is not None and target_col is not None:
            v_val = self.grid.verticalScrollBar().value()
            h_val = self.grid.horizontalScrollBar().value()

            idx = self.grid.model().index(target_row, target_col)
            self.grid.selectionModel().setCurrentIndex(
                idx, 
                QItemSelectionModel.SelectionFlag.ClearAndSelect
            )

            self.grid.verticalScrollBar().setValue(v_val)
            self.grid.horizontalScrollBar().setValue(h_val)

            self.update()
            self.grid.viewport().update()
            event.accept()
            return

        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        v_pinned = self.grid.gestore_blocchi.get_righe_bloccate_attive() if hasattr(self.grid, "gestore_blocchi") else {}
        h_pinned = self.grid.gestore_blocchi.get_colonne_bloccate_attive() if hasattr(self.grid, "gestore_blocchi") else {}
        pos = event.pos()

        target_row, target_col, rect_target = self._trova_info_da_pos(pos, v_pinned, h_pinned)

        if target_row is not None and target_col is not None and rect_target is not None:
            v_val = self.grid.verticalScrollBar().value()
            h_val = self.grid.horizontalScrollBar().value()

            idx = self.grid.model().index(target_row, target_col)
            self.grid.selectionModel().setCurrentIndex(
                idx, 
                QItemSelectionModel.SelectionFlag.ClearAndSelect
            )

            self.grid.verticalScrollBar().setValue(v_val)
            self.grid.horizontalScrollBar().setValue(h_val)

            editor = QLineEdit(self)
            item = self.grid.item(target_row, target_col)
            editor.setText(item.text() if item else "")
            editor.setGeometry(rect_target)

            def _salva():
                testo = editor.text()
                new_item = self.grid.item(target_row, target_col)
                if not new_item:
                    new_item = QTableWidgetItem()
                    self.grid.setItem(target_row, target_col, new_item)
                new_item.setText(testo)
                editor.deleteLater()
                self.update()
                self.grid.viewport().update()

            editor.returnPressed.connect(_salva)
            editor.editingFinished.connect(editor.deleteLater)
            editor.show()
            editor.setFocus()
            editor.selectAll()
            event.accept()
            return

        super().mouseDoubleClickEvent(event)

    def _trova_info_da_pos(self, pos, v_pinned, h_pinned):
        h_pinned_w = sum(self.grid.columnWidth(c) for c in h_pinned.keys()) if h_pinned else 0
        v_pinned_h = sum(self.grid.rowHeight(r) for r in v_pinned.keys()) if v_pinned else 0

        # 1. Click nell'Incrocio statico
        if pos.x() <= h_pinned_w and pos.y() <= v_pinned_h:
            target_row = None
            y_curr = 0
            for r in v_pinned.keys():
                h_row = self.grid.rowHeight(r)
                if y_curr <= pos.y() < y_curr + h_row:
                    target_row = r
                    break
                y_curr += h_row

            target_col = None
            x_curr = 0
            for c in h_pinned.keys():
                w_col = self.grid.columnWidth(c)
                if x_curr <= pos.x() < x_curr + w_col:
                    target_col = c
                    break
                x_curr += w_col

            rect = QRect(x_curr, y_curr, self.grid.columnWidth(target_col), self.grid.rowHeight(target_row)) if target_row is not None and target_col is not None else None
            return target_row, target_col, rect

        # 2. Click nella Banda Orizzontale (Righe)
        elif pos.y() <= v_pinned_h:
            target_row = None
            y_curr = 0
            for r in v_pinned.keys():
                h_row = self.grid.rowHeight(r)
                if y_curr <= pos.y() < y_curr + h_row:
                    target_row = r
                    break
                y_curr += h_row

            target_col = self.grid.columnAt(pos.x())
            x_curr = self.grid.columnViewportPosition(target_col) if target_col >= 0 else 0
            rect = QRect(x_curr, y_curr, self.grid.columnWidth(target_col), self.grid.rowHeight(target_row)) if target_row is not None and target_col >= 0 else None
            return target_row, target_col, rect

        # 3. Click nella Banda Verticale (Colonne)
        elif pos.x() <= h_pinned_w:
            target_col = None
            x_curr = 0
            for c in h_pinned.keys():
                w_col = self.grid.columnWidth(c)
                if x_curr <= pos.x() < x_curr + w_col:
                    target_col = c
                    break
                x_curr += w_col

            target_row = self.grid.rowAt(pos.y())
            y_curr = self.grid.rowViewportPosition(target_row) if target_row >= 0 else 0
            rect = QRect(x_curr, y_curr, self.grid.columnWidth(target_col), self.grid.rowHeight(target_row)) if target_row >= 0 and target_col is not None else None
            return target_row, target_col, rect

        return None, None, None

