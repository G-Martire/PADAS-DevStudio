from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QColor, QPen
from PyQt6.QtCore import Qt, QRect


class OverlayPaintMixin(QWidget):
    """Mixin per la sincronizzazione geometrica e il rendering visivo dell'overlay bloccato."""

    def __init__(self, parent_grid):
        super().__init__(parent_grid.viewport())
        self.grid = parent_grid
        self.setMouseTracking(True)

    def sync_with_grid(self):
        if not hasattr(self.grid, "gestore_blocchi"):
            self.hide()
            return

        v_pinned = self.grid.gestore_blocchi.get_righe_bloccate_attive()
        h_pinned = self.grid.gestore_blocchi.get_colonne_bloccate_attive()

        if not v_pinned and not h_pinned:
            self.hide()
            return

        vp_w = self.grid.viewport().width()
        vp_h = self.grid.viewport().height()

        self.setGeometry(0, 0, vp_w, vp_h)
        self.show()
        self.raise_()
        self.update()

    def paintEvent(self, event):
        if not hasattr(self.grid, "gestore_blocchi"):
            return

        painter = QPainter(self)
        painter.save()

        v_pinned = self.grid.gestore_blocchi.get_righe_bloccate_attive()
        h_pinned = self.grid.gestore_blocchi.get_colonne_bloccate_attive()

        col_start = max(0, self.grid.columnAt(0))
        row_start = max(0, self.grid.rowAt(0))

        v_pinned_h = sum(self.grid.rowHeight(r) for r in v_pinned.keys()) if v_pinned else 0
        h_pinned_w = sum(self.grid.columnWidth(c) for c in h_pinned.keys()) if h_pinned else 0

        # 1. BANDA ORIZZONTALE (Righe)
        if v_pinned:
            y_off = 0
            for r, col_code in v_pinned.items():
                h_row = self.grid.rowHeight(r)
                x_off = self.grid.columnViewportPosition(col_start)
                for c in range(col_start, self.grid.columnCount()):
                    w_col = self.grid.columnWidth(c)
                    if x_off >= self.width():
                        break
                    rc_target = QRect(x_off, y_off, w_col, h_row)
                    self._disegna_cella_passiva(painter, r, c, rc_target, col_code)
                    x_off += w_col
                y_off += h_row

        # 2. BANDA VERTICALE (Colonne)
        if h_pinned:
            x_off = 0
            for c, col_code in h_pinned.items():
                w_col = self.grid.columnWidth(c)
                y_off = v_pinned_h + self.grid.rowViewportPosition(row_start)
                for r in range(row_start, self.grid.rowCount()):
                    if r in v_pinned:
                        continue
                    h_row = self.grid.rowHeight(r)
                    if y_off >= self.height():
                        break
                    rc_target = QRect(x_off, y_off, w_col, h_row)
                    self._disegna_cella_passiva(painter, r, c, rc_target, col_code)
                    y_off += h_row
                x_off += w_col

        # 3. INCROCIO STATICO
        if v_pinned and h_pinned:
            y_off = 0
            for r, r_code in v_pinned.items():
                h_row = self.grid.rowHeight(r)
                x_off = 0
                for c, c_code in h_pinned.items():
                    w_col = self.grid.columnWidth(c)
                    rc_target = QRect(x_off, y_off, w_col, h_row)
                    
                    if r_code == "blu" or c_code == "blu":
                        col_code = "blu"
                    elif r_code == "verde" or c_code == "verde":
                        col_code = "verde"
                    else:
                        col_code = "giallo"

                    self._disegna_cella_passiva(painter, r, c, rc_target, col_code)
                    x_off += w_col
                y_off += h_row

        painter.restore()

    def _disegna_cella_passiva(self, painter, row, col, rect, col_code="blu"):
        tavolozza = {
            "blu": ("#f0f9ff", "#bae6fd", "#0369a1"),
            "giallo": ("#fef9c3", "#fde047", "#854d0e"),
            "verde": ("#f0fdf4", "#86efac", "#166534")
        }
        bg, border, text_col = tavolozza.get(col_code, tavolozza["blu"])

        is_selected = self.grid.selectionModel().isSelected(self.grid.model().index(row, col))
        if is_selected:
            bg = "#e0f2fe"
            border = "#0284c7"

        painter.fillRect(rect, QColor(bg))
        painter.setPen(QPen(QColor(border), 2 if is_selected else 1))
        painter.drawRect(rect)

        item = self.grid.item(row, col)
        if item and item.text():
            painter.setPen(QColor(text_col))
            font = item.font()
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(rect.adjusted(5, 0, -5, 0),
                             int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
                             item.text())


