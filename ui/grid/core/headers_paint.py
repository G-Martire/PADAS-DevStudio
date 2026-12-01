from PyQt6.QtWidgets import QHeaderView
from PyQt6.QtGui import QPainter, QColor
from PyQt6.QtCore import Qt, QRect


class HeaderPaintMixin:
    """Mixin per il rendering e l'evidenziazione visiva dell'header multilivello."""

    def paintEvent(self, event):
        super().paintEvent(event)

        painter = QPainter(self.viewport())
        painter.save()

        is_horiz = (self.orientation() == Qt.Orientation.Horizontal)
        sel_model = self.grid.selectionModel() if hasattr(self.grid, "selectionModel") else None

        # 1. Evidenziazione Indici Selezionati (Stile Google Sheets)
        if sel_model:
            font_bold = painter.font()
            font_bold.setBold(True)
            painter.setFont(font_bold)

            if is_horiz:
                for c in range(self.count()):
                    if sel_model.isColumnSelected(c, self.rootIndex()):
                        x = self.sectionViewportPosition(c)
                        w = self.sectionSize(c)
                        rect = QRect(x, 0, w, self.height())
                        painter.fillRect(rect, QColor("#e0f2fe"))
                        painter.setPen(QColor("#0284c7"))
                        painter.drawRect(rect)
                        
                        col_label = chr(ord('A') + c) if c < 26 else f"Col{c+1}"
                        painter.drawText(rect, int(Qt.AlignmentFlag.AlignCenter), col_label)
            else:
                for r in range(self.count()):
                    if sel_model.isRowSelected(r, self.rootIndex()):
                        y = self.sectionViewportPosition(r)
                        h = self.sectionSize(r)
                        rect = QRect(0, y, self.width(), h)
                        painter.fillRect(rect, QColor("#e0f2fe"))
                        painter.setPen(QColor("#0284c7"))
                        painter.drawRect(rect)
                        
                        painter.drawText(rect, int(Qt.AlignmentFlag.AlignCenter), str(r + 1))

        # 2. Emulazione Colore per Righe/Colonne Bloccate
        if hasattr(self.grid, "gestore_blocchi"):
            v_pinned = self.grid.gestore_blocchi.get_righe_bloccate_attive()
            h_pinned = self.grid.gestore_blocchi.get_colonne_bloccate_attive()

            tavolozza = {
                "blu": ("#bae6fd", "#0284c7", "#0369a1"),
                "giallo": ("#fef08a", "#ca8a04", "#854d0e"),
                "verde": ("#bbf7d0", "#15803d", "#166534")
            }

            if is_horiz and h_pinned:
                x_off = 0
                for c, col_code in h_pinned.items():
                    w_col = self.grid.columnWidth(c)
                    bg, border, text_col = tavolozza.get(col_code, tavolozza["blu"])
                    rc_hdr = QRect(x_off, 0, w_col, self.height())
                    painter.fillRect(rc_hdr, QColor(bg))
                    painter.setPen(QColor(border))
                    painter.drawRect(rc_hdr)

                    col_label = chr(ord('A') + c) if c < 26 else f"Col{c+1}"
                    painter.setPen(QColor(text_col))
                    painter.drawText(rc_hdr, int(Qt.AlignmentFlag.AlignCenter), col_label)
                    x_off += w_col

            elif not is_horiz and v_pinned:
                y_off = 0
                for r, col_code in v_pinned.items():
                    h_row = self.grid.rowHeight(r)
                    bg, border, text_col = tavolozza.get(col_code, tavolozza["blu"])
                    rc_hdr = QRect(0, y_off, self.width(), h_row)
                    painter.fillRect(rc_hdr, QColor(bg))
                    painter.setPen(QColor(border))
                    painter.drawRect(rc_hdr)

                    painter.setPen(QColor(text_col))
                    painter.drawText(rc_hdr, int(Qt.AlignmentFlag.AlignCenter), str(r + 1))
                    y_off += h_row

        painter.restore()

