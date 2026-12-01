from PyQt6.QtWidgets import QToolButton, QMenu, QFrame, QHBoxLayout, QTableWidgetItem
from PyQt6.QtCore import Qt

from applicazioni.tabelle.ui.comandi.layout import MergeCelleCommand, CambiaAllineamentoCommand, CambiaWrapCommand


def crea_bottone_merge(grid) -> QToolButton:
    """Crea il pulsante per la fusione/divisione delle celle selezionate."""
    btn_merge = QToolButton(grid)
    btn_merge.setText("⤢")
    btn_merge.setToolTip("Unisci celle")
    btn_merge.setPopupMode(QToolButton.ToolButtonPopupMode.MenuButtonPopup)

    menu_merge = QMenu(btn_merge)
    act_tutto = menu_merge.addAction("Unisci tutto")
    act_vert = menu_merge.addAction("Unisci verticalmente")
    act_oriz = menu_merge.addAction("Unisci orizzontalmente")
    menu_merge.addSeparator()
    act_dividi = menu_merge.addAction("Dividi")

    btn_merge.clicked.connect(lambda: esegui_merge(grid, "tutto"))
    act_tutto.triggered.connect(lambda: esegui_merge(grid, "tutto"))
    act_vert.triggered.connect(lambda: esegui_merge(grid, "verticale"))
    act_oriz.triggered.connect(lambda: esegui_merge(grid, "orizzontale"))
    act_dividi.triggered.connect(lambda: esegui_merge(grid, "dividi"))

    btn_merge.setMenu(menu_merge)
    return btn_merge

def esegui_merge(grid, modalita: str):
    """Invia il comando di merge all'UndoStack della griglia."""
    cmd = MergeCelleCommand(grid, modalita)
    grid.undo_stack.push(cmd)

def crea_gruppo_allineamenti(grid) -> QFrame:
    """Crea il frame con i controlli per allineamento orizzontale, verticale e wrap del testo."""
    frame = QFrame(grid)
    frame.setStyleSheet("""
        QFrame {
            border: 1px solid #cbd5e1;
            border-radius: 4px;
            background-color: #ffffff;
        }
        QToolButton {
            border: none;
            background: transparent;
            padding: 2px 4px;
            font-size: 13px;
        }
        QToolButton:hover {
            background-color: #f1f5f9;
            border-radius: 3px;
        }
    """)
    layout = QHBoxLayout(frame)
    layout.setContentsMargins(2, 2, 2, 2)
    layout.setSpacing(1)

    # 1. Allineamento Orizzontale
    btn_h = QToolButton(frame)
    btn_h.setText("≡")
    btn_h.setToolTip("Allineamento Orizzontale")
    btn_h.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    menu_h = QMenu(btn_h)
    
    act_left = menu_h.addAction("⬅️ Sinistra")
    act_left.triggered.connect(lambda: applica_allineamento_orizzontale(grid, Qt.AlignmentFlag.AlignLeft))

    act_center = menu_h.addAction("↔️ Centro")
    act_center.triggered.connect(lambda: applica_allineamento_orizzontale(grid, Qt.AlignmentFlag.AlignHCenter))

    act_right = menu_h.addAction("➡️ Destra")
    act_right.triggered.connect(lambda: applica_allineamento_orizzontale(grid, Qt.AlignmentFlag.AlignRight))

    btn_h.setMenu(menu_h)

    # 2. Allineamento Verticale
    btn_v = QToolButton(frame)
    btn_v.setText("⤓")
    btn_v.setToolTip("Allineamento Verticale")
    btn_v.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    menu_v = QMenu(btn_v)

    act_top = menu_v.addAction("⬆️ In alto")
    act_top.triggered.connect(lambda: applica_allineamento_verticale(grid, Qt.AlignmentFlag.AlignTop))

    act_vcenter = menu_v.addAction("↕️ Al centro")
    act_vcenter.triggered.connect(lambda: applica_allineamento_verticale(grid, Qt.AlignmentFlag.AlignVCenter))

    act_bottom = menu_v.addAction("⬇️ In basso")
    act_bottom.triggered.connect(lambda: applica_allineamento_verticale(grid, Qt.AlignmentFlag.AlignBottom))

    btn_v.setMenu(menu_v)

    # 3. Gestione Wrap / A capo
    btn_w = QToolButton(frame)
    btn_w.setText("⤶")
    btn_w.setToolTip("Gestione Testo e A capo")
    btn_w.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    menu_w = QMenu(btn_w)

    act_overflow = menu_w.addAction("➡️ Riversamento")
    act_overflow.triggered.connect(lambda: applica_mode_wrap(grid, "overflow"))

    act_clip = menu_w.addAction("✂️ Clip")
    act_clip.triggered.connect(lambda: applica_mode_wrap(grid, "clip"))

    act_wrap1 = menu_w.addAction("↩️ A capo 1")
    act_wrap1.triggered.connect(lambda: applica_mode_wrap(grid, "wrap_auto"))

    act_wrap2 = menu_w.addAction("📌 A capo 2")
    act_wrap2.triggered.connect(lambda: applica_mode_wrap(grid, "wrap_fisso"))

    btn_w.setMenu(menu_w)

    layout.addWidget(btn_h)
    layout.addWidget(btn_v)
    layout.addWidget(btn_w)

    return frame

def applica_allineamento_orizzontale(grid, flag_oriz):
    ranges = grid.selectedRanges()
    if not ranges:
        return
    r_sel = ranges[0]
    modif = []
    for r in range(r_sel.topRow(), r_sel.bottomRow() + 1):
        for c in range(r_sel.leftColumn(), r_sel.rightColumn() + 1):
            item = grid.item(r, c)
            if not item:
                item = QTableWidgetItem()
                grid.setItem(r, c, item)
            current_align = item.textAlignment()
            v_part = current_align & int(Qt.AlignmentFlag.AlignVertical_Mask) or int(Qt.AlignmentFlag.AlignVCenter)
            modif.append((r, c, current_align, int(flag_oriz) | v_part))
    grid.undo_stack.push(CambiaAllineamentoCommand(grid, modif))

def applica_allineamento_verticale(grid, flag_vert):
    ranges = grid.selectedRanges()
    if not ranges:
        return
    r_sel = ranges[0]
    modif = []
    for r in range(r_sel.topRow(), r_sel.bottomRow() + 1):
        for c in range(r_sel.leftColumn(), r_sel.rightColumn() + 1):
            item = grid.item(r, c)
            if not item:
                item = QTableWidgetItem()
                grid.setItem(r, c, item)
            current_align = item.textAlignment()
            h_part = current_align & int(Qt.AlignmentFlag.AlignHorizontal_Mask) or int(Qt.AlignmentFlag.AlignLeft)
            modif.append((r, c, current_align, int(flag_vert) | h_part))
    grid.undo_stack.push(CambiaAllineamentoCommand(grid, modif))

def applica_mode_wrap(grid, modalita: str):
    ranges = grid.selectedRanges()
    if not ranges:
        return
    r_sel = ranges[0]
    modif = []
    for r in range(r_sel.topRow(), r_sel.bottomRow() + 1):
        for c in range(r_sel.leftColumn(), r_sel.rightColumn() + 1):
            item = grid.item(r, c)
            if not item:
                item = QTableWidgetItem()
                grid.setItem(r, c, item)
            modif.append((r, c, item.data(104) or "overflow", modalita))
    grid.undo_stack.push(CambiaWrapCommand(grid, modif))

def converti_range_in_testo(r1: int, c1: int, r2: int, c2: int) -> str:
    """Converte due coordinate (start/end) in notazione Excel normalizzata (es. A1:Z7)."""
    min_r, max_r = min(r1, r2), max(r1, r2)
    min_c, max_c = min(c1, c2), max(c1, c2)

    def _col_name(n):
        name = ""
        while n >= 0:
            name = chr(n % 26 + ord('A')) + name
            n = n // 26 - 1
        return name

    start_str = f"{_col_name(min_c)}{min_r + 1}"
    
    if min_r == max_r and min_c == max_c:
        return start_str
    else:
        end_str = f"{_col_name(max_c)}{max_r + 1}"
        return f"{start_str}:{end_str}"

