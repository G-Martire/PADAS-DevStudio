from PyQt6.QtGui import QFontMetrics


class IDEPositioningMixin:
    """Mixin per la gestione dell'ancoraggio, ridimensionamento dinamico e posizionamento dell'IDE."""

    def posiziona_ancorato(self):
        rect_cell = self.grid_widget.visualItemRect(self.item)
        pos_global_cell = self.grid_widget.viewport().mapToGlobal(rect_cell.topLeft())
        window_rect = self.grid_widget.window().geometry()

        if not hasattr(self.grid_widget, "_ide_ultima_larghezza"):
            self.grid_widget._ide_ultima_larghezza = self._dim_larghezza_standard
        if not hasattr(self.grid_widget, "_ide_ultima_altezza"):
            self.grid_widget._ide_ultima_altezza = self._dim_altezza_standard

        target_w = max(self.width(), self.grid_widget._ide_ultima_larghezza)
        target_h = max(self.height(), self.grid_widget._ide_ultima_altezza)

        pos_x = pos_global_cell.x() + rect_cell.width() + 4
        if pos_x + target_w > window_rect.right() - 10:
            pos_x = pos_global_cell.x() - target_w - 4

        pos_y = pos_global_cell.y() - 10
        if pos_y + target_h > window_rect.bottom() - 10:
            pos_y = window_rect.bottom() - target_h - 10

        self.move(max(10, pos_x), max(10, pos_y))
        self.resize(target_w, target_h)

        self.badge_risultato.adjustSize()
        badge_w = max(rect_cell.width(), self.badge_risultato.sizeHint().width() + 12)
        
        self.badge_risultato.setGeometry(
            rect_cell.x(), 
            max(0, rect_cell.y() - 24), 
            badge_w, 
            22
        )
        if self.mostra_overlay:
            self.badge_risultato.show()
        else:
            self.badge_risultato.hide()

    def resizeEvent(self, event):
        # Rimossa la chiamata super() perché il Mixin non eredita direttamente da QWidget
        if self.isVisible():
            self.grid_widget._ide_ultima_larghezza = self.width()
            self.grid_widget._ide_ultima_altezza = self.height()

    def ripristina_dimensioni_standard(self):
        self.grid_widget._ide_ultima_larghezza = self._dim_larghezza_standard
        self.grid_widget._ide_ultima_altezza = self._dim_altezza_standard
        self.resize(self._dim_larghezza_standard, self._dim_altezza_standard)
        self.posiziona_ancorato()

    def _adatta_dimensioni_dinamiche(self):
        doc = self.editor.document()
        metrics = QFontMetrics(self.editor.font())

        max_line_w = 0
        for block_idx in range(doc.blockCount()):
            line_text = doc.findBlockByNumber(block_idx).text()
            max_line_w = max(max_line_w, metrics.horizontalAdvance(line_text))

        attuale_w = getattr(self.grid_widget, "_ide_ultima_larghezza", self._dim_larghezza_standard)
        attuale_h = getattr(self.grid_widget, "_ide_ultima_altezza", self._dim_altezza_standard)

        nuova_w = max(attuale_w, max_line_w + 240)
        num_righe = doc.blockCount()
        nuova_h = max(attuale_h, 140 + (num_righe * 18))

        win_w = self.grid_widget.window().width()
        win_h = self.grid_widget.window().height()
        
        nuova_w = min(nuova_w, int(win_w * 0.8))
        nuova_h = min(nuova_h, int(win_h * 0.8))

        if nuova_w != self.width() or nuova_h != self.height():
            self.resize(nuova_w, nuova_h)
            self.posiziona_ancorato()

    def _riporta_vista_su_cella_origine(self):
        if self.item:
            self.grid_widget.scrollToItem(self.item, self.grid_widget.ScrollHint.EnsureVisible)
            self.grid_widget.setCurrentItem(self.item)

