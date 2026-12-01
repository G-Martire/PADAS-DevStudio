from PyQt6.QtGui import QUndoCommand

class MergeCelleCommand(QUndoCommand):
    """Comando Undo/Redo per l'unione e separazione delle celle."""
    def __init__(self, table, modalita="tutto"):
        super().__init__()
        self.table = table
        self.modalita = modalita

        ranges = self.table.selectedRanges()
        if ranges:
            r = ranges[0]
            self.top_row = r.topRow()
            self.left_col = r.leftColumn()
            self.bottom_row = r.bottomRow()
            self.right_col = r.rightColumn()
        else:
            self.top_row = self.table.currentRow()
            self.left_col = self.table.currentColumn()
            self.bottom_row = self.top_row
            self.right_col = self.left_col

        self.vecchi_spans = []
        for r in range(self.top_row, self.bottom_row + 1):
            for c in range(self.left_col, self.right_col + 1):
                r_span = self.table.rowSpan(r, c)
                c_span = self.table.columnSpan(r, c)
                if r_span > 1 or c_span > 1:
                    self.vecchi_spans.append((r, c, r_span, c_span))

    def _ripristina_spans(self, spans_list):
        self.table.blockSignals(True)
        # Rimuove gli span presenti nell'area selezionata
        for r in range(self.top_row, self.bottom_row + 1):
            for c in range(self.left_col, self.right_col + 1):
                if self.table.rowSpan(r, c) > 1 or self.table.columnSpan(r, c) > 1:
                    self.table.setSpan(r, c, 1, 1)

        # Ripristina gli span precedenti
        for r, c, r_span, c_span in spans_list:
            if r_span > 1 or c_span > 1:
                self.table.setSpan(r, c, r_span, c_span)
            
        self.table.blockSignals(False)
        self.table.viewport().update()

    def undo(self):
        self._ripristina_spans(self.vecchi_spans)

    def redo(self):
        self.table.blockSignals(True)
        
        num_rows = self.bottom_row - self.top_row + 1
        num_cols = self.right_col - self.left_col + 1

        if self.modalita == "dividi":
            for r in range(self.top_row, self.bottom_row + 1):
                for c in range(self.left_col, self.right_col + 1):
                    if self.table.rowSpan(r, c) > 1 or self.table.columnSpan(r, c) > 1:
                        self.table.setSpan(r, c, 1, 1)

        elif self.modalita == "tutto":
            if num_rows > 1 or num_cols > 1:
                for r in range(self.top_row, self.bottom_row + 1):
                    for c in range(self.left_col, self.right_col + 1):
                        if self.table.rowSpan(r, c) > 1 or self.table.columnSpan(r, c) > 1:
                            self.table.setSpan(r, c, 1, 1)
                self.table.setSpan(self.top_row, self.left_col, num_rows, num_cols)

        elif self.modalita == "orizzontale":
            if num_cols > 1:
                for r in range(self.top_row, self.bottom_row + 1):
                    for c in range(self.left_col, self.right_col + 1):
                        if self.table.rowSpan(r, c) > 1 or self.table.columnSpan(r, c) > 1:
                            self.table.setSpan(r, c, 1, 1)
                    self.table.setSpan(r, self.left_col, 1, num_cols)

        elif self.modalita == "verticale":
            if num_rows > 1:
                for c in range(self.left_col, self.right_col + 1):
                    for r in range(self.top_row, self.bottom_row + 1):
                        if self.table.rowSpan(r, c) > 1 or self.table.columnSpan(r, c) > 1:
                            self.table.setSpan(r, c, 1, 1)
                    self.table.setSpan(self.top_row, c, num_rows, 1)

        self.table.blockSignals(False)
        self.table.viewport().update()

class CambiaAllineamentoCommand(QUndoCommand):
    """Comando Undo/Redo per allineamento Orizzontale e Verticale."""
    def __init__(self, table, modif_list):
        # modif_list: lista di tuple (row, col, vecchio_align, nuovo_align)
        super().__init__()
        self.table = table
        self.modif_list = modif_list

    def _applica(self, usa_nuovo=True):
        self.table.blockSignals(True)
        for r, c, vec_align, nuo_align in self.modif_list:
            item = self.table.item(r, c)
            if item:
                align = nuo_align if usa_nuovo else vec_align
                item.setTextAlignment(align)
        self.table.blockSignals(False)
        self.table.viewport().update()

    def undo(self):
        self._applica(usa_nuovo=False)

    def redo(self):
        self._applica(usa_nuovo=True)

class CambiaWrapCommand(QUndoCommand):
    """Comando Undo/Redo per le modalità di Word Wrap con aggiornamento visivo istantaneo."""
    def __init__(self, table, modif_list):
        super().__init__()
        self.table = table
        self.modif_list = modif_list

    def _applica(self, usa_nuovo=True):
        self.table.blockSignals(True)
        for r, c, vec_mod, nuo_mod in self.modif_list:
            item = self.table.item(r, c)
            if item:
                modalita = nuo_mod if usa_nuovo else vec_mod
                item.setData(104, modalita)

                if modalita == "wrap_auto":
                    self.table.resizeRowToContents(r)
                elif modalita in ("wrap_fisso", "clip", "overflow"):
                    # Ripristina altezza fissa standard se non è in auto-wrap
                    self.table.setRowHeight(r, 22)

        self.table.blockSignals(False)
        self.table.viewport().update()  # Forza il ridisegno della griglia

    def undo(self):
        self._applica(usa_nuovo=False)

    def redo(self):
        self._applica(usa_nuovo=True)


