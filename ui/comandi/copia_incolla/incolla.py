from PyQt6.QtWidgets import QApplication, QMenu
from PyQt6.QtGui import QAction
from PyQt6.QtCore import Qt
from ..undo_stack import ModificaCellaCommand
from .riferimenti import estrai_riferimenti_da_testo, formatta_riferimenti


def incolla_da_appunti(grid, modalita_riferimento: str = None, ordina: bool = False):
    """Incolla i dati dagli appunti nella griglia, gestendo sia i dati tabellari che i riferimenti speciali."""
    clipboard = QApplication.clipboard()
    testo_clipboard = clipboard.text() or ""

    riferimenti = estrai_riferimenti_da_testo(testo_clipboard)

    # --- CASO 1: INCOLLA RIFERIMENTI SPECIALI ---
    if riferimenti:
        if len(riferimenti) > 1 and modalita_riferimento is None:
            _mostra_menu_scelta_incolla_riferimenti(grid, riferimenti)
            return

        modalita = modalita_riferimento or "unita"
        testo_da_incollare = formatta_riferimenti(riferimenti, modalita, ordina=ordina)

        r = grid.currentRow() if grid.currentRow() >= 0 else 0
        c = grid.currentColumn() if grid.currentColumn() >= 0 else 0
        
        vec_val = grid.model().data(grid.model().index(r, c)) or ""

        cmd = ModificaCellaCommand(grid, r, c, vec_val, testo_da_incollare)
        grid.undo_stack.push(cmd)
        return

    # --- CASO 2: INCOLLA TABELLARE STANDARD ---
    if not testo_clipboard:
        return

    selected_indexes = grid.selectedIndexes()
    start_row = selected_indexes[0].row() if selected_indexes else 0
    start_col = selected_indexes[0].column() if selected_indexes else 0

    testo_norm = testo_clipboard.replace('\r\n', '\n').replace('\r', '\n')
    righe = testo_norm.split('\n')

    model = grid.model()
    grid.undo_stack.beginMacro("Incolla Dati Integrale")
    for r_idx, riga in enumerate(righe):
        valori = riga.split('\t')
        for c_idx, val in enumerate(valori):
            target_row = start_row + r_idx
            target_col = start_col + c_idx

            if target_row >= grid.rowCount():
                grid.setRowCount(target_row + 1)
            if target_col < grid.columnCount():
                idx = model.index(target_row, target_col)
                vec_val = model.data(idx) or ""
                nuo_val = val
                
                cmd = ModificaCellaCommand(grid, target_row, target_col, vec_val, nuo_val)
                grid.undo_stack.push(cmd)
    grid.undo_stack.endMacro()


def _mostra_menu_scelta_incolla_riferimenti(grid, riferimenti):
    """Apre un menu contestuale rapido per scegliere la modalità di incollaggio dei riferimenti."""
    menu = QMenu(grid)
    menu.setTitle("Incolla Riferimenti")

    def _esegui_incolla(modalita):
        modifiers = QApplication.keyboardModifiers()
        shift_premuto = bool(modifiers & Qt.KeyboardModifier.ShiftModifier)
        incolla_da_appunti(grid, modalita_riferimento=modalita, ordina=shift_premuto)

    act_unita = QAction("🔗 Stringa Unita (es: A1; B2:C3)", grid)
    act_unita.triggered.connect(lambda: _esegui_incolla("unita"))
    menu.addAction(act_unita)

    act_a_capo = QAction("📄 Divise e a Capo", grid)
    act_a_capo.triggered.connect(lambda: _esegui_incolla("a_capo"))
    menu.addAction(act_a_capo)

    menu.addSeparator()
    act_info = menu.addAction("💡 Tieni premuto Shift al clic per ordinare (A-Z / 1-9)")
    act_info.setEnabled(False)

    r = grid.currentRow() if grid.currentRow() >= 0 else 0
    c = grid.currentColumn() if grid.currentColumn() >= 0 else 0
    rect_cell = grid.visualRect(grid.model().index(r, c))
    pos_global = grid.viewport().mapToGlobal(rect_cell.bottomLeft())
    menu.exec(pos_global)

