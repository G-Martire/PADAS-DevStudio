from PyQt6.QtCore import QObject, QEvent, Qt, QItemSelection, QItemSelectionModel
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFontMetrics

from ..undo_stack import RidimensionaColonnaCommand, RidimensionaRigaCommand
from .struct_commands import InserisciStrutturaCommand
from .menu_actions import mostra_menu_header


class GestoreRidimensionamento(QObject):
    """Gestisce il tracciamento del ridimensionamento, i menu contestuali avanzati e le guide."""

    def __init__(self, grid):
        super().__init__(grid)
        self.grid = grid
        self._col_start_widths = {}
        self._row_start_heights = {}
        self._saved_sel_cols = []
        self._saved_sel_rows = []

        # Inizializza il Gestore Blocchi e Sticky Scroll sulla griglia
        if not hasattr(grid, "gestore_blocchi"):
            from ..blocca import GestoreBlocchi
            grid.gestore_blocchi = GestoreBlocchi(grid)

        h_header = grid.horizontalHeader()
        h_header.viewport().installEventFilter(self)
        h_header.sectionHandleDoubleClicked.connect(lambda idx: self._auto_fit_selezione(idx, is_col=True))
        h_header.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        h_header.customContextMenuRequested.connect(lambda pos: self._mostra_menu_header(pos, is_col=True))

        v_header = grid.verticalHeader()
        v_header.viewport().installEventFilter(self)
        v_header.sectionHandleDoubleClicked.connect(lambda idx: self._auto_fit_selezione(idx, is_col=False))
        v_header.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        v_header.customContextMenuRequested.connect(lambda pos: self._mostra_menu_header(pos, is_col=False))
    
    def _mostra_menu_header(self, pos, is_col=True):
        """Metodo ponte per mostrare il menu contestuale dell'header."""
        mostra_menu_header(self, pos, is_col)

    def _ripristina_selezione_struttura(self, targets, is_col=True):
        """Mantiene e forza la selezione visiva attiva sulle colonne o righe modificate."""
        if not targets:
            return
        sel_model = self.grid.selectionModel()
        sel = QItemSelection()
        tot_r = self.grid.rowCount()
        tot_c = self.grid.columnCount()

        for idx in targets:
            if is_col:
                top_idx = self.grid.model().index(0, idx)
                bot_idx = self.grid.model().index(tot_r - 1, idx)
                sel.select(top_idx, bot_idx)
            else:
                left_idx = self.grid.model().index(idx, 0)
                right_idx = self.grid.model().index(idx, tot_c - 1)
                sel.select(left_idx, right_idx)

        flag = QItemSelectionModel.SelectionFlag.ClearAndSelect | (
            QItemSelectionModel.SelectionFlag.Columns if is_col else QItemSelectionModel.SelectionFlag.Rows
        )
        sel_model.select(sel, flag)

        if is_col:
            self.grid.horizontalHeader().viewport().update()
        else:
            self.grid.verticalHeader().viewport().update()
        self.grid.viewport().update()

    def _auto_fit_selezione(self, index, is_col=True):
        """Calcola e applica la dimensione ottimale per le colonne/righe e MANTIENE la selezione."""
        saved = self._saved_sel_cols if is_col else self._saved_sel_rows
        curr = self._get_selected_columns() if is_col else self._get_selected_rows()

        if saved and (index in saved or (index - 1) in saved):
            items = saved
        elif curr and (index in curr or (index - 1) in curr):
            items = curr
        else:
            items = [index]

        get_size = self.grid.columnWidth if is_col else self.grid.rowHeight
        calc_fn = self._calcola_larghezza_ottimale if is_col else self._calcola_altezza_ottimale
        cmd_cls = RidimensionaColonnaCommand if is_col else RidimensionaRigaCommand

        self.grid.undo_stack.beginMacro(f"Auto-fit {'Colonne' if is_col else 'Righe'}")
        for item in items:
            vec_s = get_size(item)
            nuo_s = calc_fn(item)
            if vec_s != nuo_s:
                self.grid.undo_stack.push(cmd_cls(self.grid, item, vec_s, nuo_s))
        self.grid.undo_stack.endMacro()

        # Ripristina l'evidenziamento blu sul gruppo
        self._ripristina_selezione_struttura(items, is_col)

        # Svuota il congelamento
        if is_col:
            self._saved_sel_cols.clear()
        else:
            self._saved_sel_rows.clear()

    def _calcola_larghezza_ottimale(self, col):
        max_w = 40
        for r in range(self.grid.rowCount()):
            it = self.grid.item(r, col)
            if it and it.text():
                fm = QFontMetrics(it.font() if it.font() and it.font().family() else self.grid.font())
                max_w = max(max_w, fm.horizontalAdvance(it.text()) + 18)
        return max_w

    def _calcola_altezza_ottimale(self, row):
        max_h = 21
        for c in range(self.grid.columnCount()):
            it = self.grid.item(row, c)
            if it and it.text():
                fm = QFontMetrics(it.font() if it.font() and it.font().family() else self.grid.font())
                max_h = max(max_h, fm.height() + 6)
        return max_h

    def _esegui_inserimento(self, index, count, is_col, above_or_left):
        cmd = InserisciStrutturaCommand(self.grid, index, count, is_col, above_or_left)
        self.grid.undo_stack.push(cmd)

    def _get_selected_columns(self):
        idxs = self.grid.selectedIndexes()
        return sorted(list(set(i.column() for i in idxs))) if idxs else []

    def _get_selected_rows(self):
        idxs = self.grid.selectedIndexes()
        return sorted(list(set(i.row() for i in idxs))) if idxs else []

    def eventFilter(self, source, event):
        h_vp = self.grid.horizontalHeader().viewport()
        v_vp = self.grid.verticalHeader().viewport()

        if source == h_vp:
            if event.type() == QEvent.Type.MouseButtonPress:
                self._saved_sel_cols = self._get_selected_columns()
                self._col_start_widths = {c: self.grid.columnWidth(c) for c in range(self.grid.columnCount())}
            elif event.type() == QEvent.Type.MouseButtonRelease:
                self._processa_rilascio_mouse(is_col=True)

        elif source == v_vp:
            if event.type() == QEvent.Type.MouseButtonPress:
                self._saved_sel_rows = self._get_selected_rows()
                self._row_start_heights = {r: self.grid.rowHeight(r) for r in range(self.grid.rowCount())}
            elif event.type() == QEvent.Type.MouseButtonRelease:
                self._processa_rilascio_mouse(is_col=False)

        return super().eventFilter(source, event)
    
    def _processa_rilascio_mouse(self, is_col=True):
        """Applica la dimensione fissa o l'incremento e MANTIENE la selezione attiva."""
        start_dict = self._col_start_widths if is_col else self._row_start_heights
        saved_sel = list(self._saved_sel_cols) if is_col else list(self._saved_sel_rows)

        if not start_dict:
            return

        get_size = self.grid.columnWidth if is_col else self.grid.rowHeight
        set_size = self.grid.setColumnWidth if is_col else self.grid.setRowHeight
        cmd_cls = RidimensionaColonnaCommand if is_col else RidimensionaRigaCommand
        curr_sel = self._get_selected_columns() if is_col else self._get_selected_rows()

        dragged_idx, delta, curr_sz = None, 0, 0
        for idx, start_sz in start_dict.items():
            now_sz = get_size(idx)
            if start_sz != now_sz:
                dragged_idx, delta, curr_sz = idx, now_sz - start_sz, now_sz
                break

        # Se c'è stato un trascinamento reale (delta != 0)
        if dragged_idx is not None and delta != 0:
            is_shift = bool(QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier)

            if saved_sel and (dragged_idx in saved_sel or (dragged_idx - 1) in saved_sel):
                targets = saved_sel
            elif curr_sel and (dragged_idx in curr_sel or (dragged_idx - 1) in curr_sel):
                targets = curr_sel
            else:
                targets = [dragged_idx]

            self.grid.undo_stack.beginMacro(f"Ridimensiona {'Colonne' if is_col else 'Righe'}")
            for item in targets:
                st_sz = start_dict.get(item, get_size(item))
                target_sz = max(10, st_sz + delta) if is_shift else curr_sz
                set_size(item, target_sz)
                if st_sz != target_sz:
                    self.grid.undo_stack.push(cmd_cls(self.grid, item, st_sz, target_sz))
            self.grid.undo_stack.endMacro()

            # Forza l'evidenziamento visivo sul gruppo
            self._ripristina_selezione_struttura(targets, is_col)

            start_dict.clear()
            if is_col:
                self._saved_sel_cols.clear()
            else:
                self._saved_sel_rows.clear()
        else:
            start_dict.clear()

