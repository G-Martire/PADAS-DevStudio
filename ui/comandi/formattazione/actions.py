from PyQt6.QtGui import QColor, QFont, QPen
from .color_picker import SelettoreColoreSheets
from .border_menu import SelettoreBordiMenu
from .constants import SCALA_FONT
from ..undo_stack import (
    CambiaColoreSfondoCommand, 
    CambiaColoreTestoCommand, 
    CambiaStileTestoCommand,
    CambiaDimensioneFontCommand,
    CambiaBordiCommand
)


def applica_colore_sfondo(grid):
    indexes = grid.selectedIndexes()
    if not indexes:
        return
    dialog = SelettoreColoreSheets(grid)
    if dialog.exec() and dialog.colore_selezionato:
        nuo_color = dialog.colore_selezionato
        grid.undo_stack.beginMacro("Cambia Colore Sfondo")
        for idx in indexes:
            r, c = idx.row(), idx.column()
            item = grid.item(r, c)
            vec_color = item.background().color() if item and item.background() else QColor("transparent")
            cmd = CambiaColoreSfondoCommand(grid, r, c, vec_color, nuo_color)
            grid.undo_stack.push(cmd)
        grid.undo_stack.endMacro()


def applica_colore_testo(grid):
    indexes = grid.selectedIndexes()
    if not indexes:
        return
    dialog = SelettoreColoreSheets(grid)
    if dialog.exec() and dialog.colore_selezionato:
        nuo_color = dialog.colore_selezionato
        grid.undo_stack.beginMacro("Cambia Colore Testo")
        for idx in indexes:
            r, c = idx.row(), idx.column()
            item = grid.item(r, c)
            vec_color = item.foreground().color() if item and item.foreground() else QColor("black")
            cmd = CambiaColoreTestoCommand(grid, r, c, vec_color, nuo_color)
            grid.undo_stack.push(cmd)
        grid.undo_stack.endMacro()


def toggle_grassetto(grid):
    indexes = grid.selectedIndexes()
    if not indexes:
        return
    grid.undo_stack.beginMacro("Toggle Grassetto")
    for idx in indexes:
        r, c = idx.row(), idx.column()
        item = grid.item(r, c)
        vec_font = item.font() if item else QFont()
        nuo_font = QFont(vec_font)
        nuo_font.setBold(not vec_font.bold())
        cmd = CambiaStileTestoCommand(grid, r, c, vec_font, nuo_font)
        grid.undo_stack.push(cmd)
    grid.undo_stack.endMacro()


def applica_dimensione_font(grid, nuova_dimensione):
    indexes = grid.selectedIndexes()
    if not indexes or nuova_dimensione <= 0:
        return
    grid.undo_stack.beginMacro("Cambia Dimensione Font")
    for idx in indexes:
        r, c = idx.row(), idx.column()
        item = grid.item(r, c)
        vec_size = item.font().pointSize() if item and item.font().pointSize() > 0 else 10
        cmd = CambiaDimensioneFontCommand(grid, r, c, vec_size, nuova_dimensione)
        grid.undo_stack.push(cmd)
    grid.undo_stack.endMacro()


def calcola_prossima_dimensione(dim_attuale, direzione):
    if direzione > 0:
        for s in SCALA_FONT:
            if s > dim_attuale:
                return s
        return dim_attuale + 4
    else:
        for s in reversed(SCALA_FONT):
            if s < dim_attuale:
                return s
        return max(6, dim_attuale - 1)


def applica_bordi(grid, btn_source):
    """Apre il QMenu dei bordi e applica lo stile alle celle selezionate."""
    indexes = grid.selectedIndexes()
    if not indexes:
        return

    from .delegate import DelegateBordi
    if not isinstance(grid.itemDelegate(), DelegateBordi):
        grid.setItemDelegate(DelegateBordi(grid))

    menu = SelettoreBordiMenu(btn_source)
    menu.exec(btn_source.mapToGlobal(btn_source.rect().bottomLeft()))

    if not menu.tipo_bordo:
        return

    tipo = menu.tipo_bordo
    penna = QPen(menu.colore, menu.spessore, menu.stile_linea) if tipo != "none" else None

    rows = [idx.row() for idx in indexes]
    cols = [idx.column() for idx in indexes]
    min_r, max_r = min(rows), max(rows)
    min_c, max_c = min(cols), max(cols)

    modif_list = []

    grid.undo_stack.beginMacro("Cambia Bordi")
    for r in range(min_r, max_r + 1):
        for c in range(min_c, max_c + 1):
            item = grid.item(r, c)

            v_b = item.data(100) if item else None
            v_a = item.data(101) if item else None
            v_s = item.data(102) if item else None
            v_d = item.data(103) if item else None

            n_b, n_a, n_s, n_d = v_b, v_a, v_s, v_d

            if tipo == "none":
                n_b, n_a, n_s, n_d = None, None, None, None
            elif tipo == "all":
                n_b, n_a, n_s, n_d = penna, penna, penna, penna
            elif tipo == "outer":
                if r == min_r: n_a = penna
                if r == max_r: n_b = penna
                if c == min_c: n_s = penna
                if c == max_c: n_d = penna
            elif tipo == "inner":
                if r < max_r: n_b = penna
                if r > min_r: n_a = penna
                if c < max_c: n_d = penna
                if c > min_c: n_s = penna
            elif tipo == "top" and r == min_r: n_a = penna
            elif tipo == "bottom" and r == max_r: n_b = penna
            elif tipo == "left" and c == min_c: n_s = penna
            elif tipo == "right" and c == max_c: n_d = penna

            modif_list.append((r, c, v_b, v_a, v_s, v_d, n_b, n_a, n_s, n_d))

    cmd = CambiaBordiCommand(grid, modif_list)
    grid.undo_stack.push(cmd)
    grid.undo_stack.endMacro()

