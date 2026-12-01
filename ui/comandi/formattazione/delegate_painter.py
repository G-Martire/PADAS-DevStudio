from PyQt6.QtGui import QColor, QPen, QPainter, QFont, QTextOption, QPolygon, QBrush
from PyQt6.QtCore import Qt, QRectF, QPoint
from PyQt6.QtWidgets import QStyleOptionViewItem, QStyle


def disegna_cella(delegate, painter: QPainter, option: QStyleOptionViewItem, index):
    """Logica di disegno custom ultra-veloce diretta sul modello (senza overhead di VirtualItem)."""
    painter.save()

    table = delegate.parent()
    model = index.model()
    r = option.rect
    row = index.row()
    col = index.column()

    # Dati grezzi dal modello virtuale
    display_text = model.data(index, Qt.ItemDataRole.DisplayRole) or ""
    data_105 = model.data(index, 105)
    stile_condizionale = data_105 if isinstance(data_105, dict) else None
    valore_calcolato_formula = data_105 if (data_105 is not None and not isinstance(data_105, dict)) else None

    # 1. DISEGNO SFONDO BASE
    is_errore = (
        valore_calcolato_formula is not None and (
            "#ERRORE" in str(valore_calcolato_formula) or str(valore_calcolato_formula).startswith("#")
        )
    ) or ("#ERRORE" in display_text)

    if stile_condizionale and "bg" in stile_condizionale:
        painter.fillRect(r, QColor(stile_condizionale["bg"]))
    elif is_errore:
        painter.fillRect(r, QColor("#fef2f2"))
    else:
        bg_data = model.data(index, Qt.ItemDataRole.BackgroundRole)
        if isinstance(bg_data, QBrush) and bg_data.style() != Qt.BrushStyle.NoBrush and bg_data.color().isValid():
            painter.fillRect(r, bg_data.color())
        elif isinstance(bg_data, QColor) and bg_data.isValid():
            painter.fillRect(r, bg_data)
        else:
            painter.fillRect(r, QColor("#ffffff"))

    # 1B. EVIDENZIAZIONE VOLATILE IDE
    celle_ide = getattr(table, "celle_evidenziate_ide", [])
    if (row, col) in celle_ide:
        painter.fillRect(r, QColor(191, 219, 254, 100))

    # 2. DISEGNO GRIGLIA BASE AUTOMATICA
    penna_griglia_base = QPen(QColor("#e2e8f0"), 1, Qt.PenStyle.SolidLine)
    painter.setPen(penna_griglia_base)
    painter.drawLine(r.topRight(), r.bottomRight())
    painter.drawLine(r.bottomLeft(), r.bottomRight())

    # 3. GESTIONE TESTO
    testo_da_mostrare = None
    if valore_calcolato_formula is not None:
        testo_da_mostrare = str(valore_calcolato_formula)
    elif display_text:
        testo_da_mostrare = display_text

    if testo_da_mostrare:
        font_data = model.data(index, Qt.ItemDataRole.FontRole)
        font = QFont(font_data) if isinstance(font_data, QFont) else QFont(table.font())

        if stile_condizionale:
            if stile_condizionale.get("bold"): font.setBold(True)
            if stile_condizionale.get("italic"): font.setItalic(True)
            if stile_condizionale.get("strike"): font.setStrikeOut(True)

        painter.setFont(font)

        if is_errore:
            painter.setPen(QColor("#dc2626"))
        elif stile_condizionale and "fg" in stile_condizionale:
            painter.setPen(QColor(stile_condizionale["fg"]))
        else:
            fg_data = model.data(index, Qt.ItemDataRole.ForegroundRole)
            if isinstance(fg_data, QBrush) and fg_data.color().isValid():
                painter.setPen(fg_data.color())
            elif isinstance(fg_data, QColor) and fg_data.isValid():
                painter.setPen(fg_data)
            else:
                painter.setPen(option.palette.text().color())

        mode_wrap = model.data(index, 104) or "overflow"
        align_flags = model.data(index, Qt.ItemDataRole.TextAlignmentRole)
        if align_flags is None or align_flags == 0:
            align_flags = int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        rect = QRectF(r).adjusted(3, 0, -3, 0)
        text_option = QTextOption()

        if align_flags & int(Qt.AlignmentFlag.AlignHCenter):
            text_option.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        elif align_flags & int(Qt.AlignmentFlag.AlignRight):
            text_option.setAlignment(Qt.AlignmentFlag.AlignRight)
        else:
            text_option.setAlignment(Qt.AlignmentFlag.AlignLeft)

        if mode_wrap in ("wrap_auto", "wrap_fisso"):
            text_option.setWrapMode(QTextOption.WrapMode.WordWrap)
        else:
            text_option.setWrapMode(QTextOption.WrapMode.NoWrap)

        if mode_wrap == "overflow":
            if col + 1 < table.columnCount():
                next_idx = model.index(row, col + 1)
                next_text = model.data(next_idx, Qt.ItemDataRole.DisplayRole) or ""
                if not next_text:
                    rect.setRight(rect.right() + table.columnWidth(col + 1))

        painter.drawText(rect, testo_da_mostrare, text_option)

    # 4. DISEGNO BORDI PERSONALIZZATI UTENTE
    b_basso = model.data(index, 100)
    b_alto = model.data(index, 101)
    b_sin = model.data(index, 102)
    b_des = model.data(index, 103)

    if b_basso and isinstance(b_basso, QPen):
        painter.setPen(b_basso)
        painter.drawLine(r.bottomLeft(), r.bottomRight())
    if b_alto and isinstance(b_alto, QPen):
        painter.setPen(b_alto)
        painter.drawLine(r.topLeft(), r.topRight())
    if b_sin and isinstance(b_sin, QPen):
        painter.setPen(b_sin)
        painter.drawLine(r.topLeft(), r.bottomLeft())
    if b_des and isinstance(b_des, QPen):
        painter.setPen(b_des)
        painter.drawLine(r.topRight(), r.bottomRight())

    # 5. DISEGNO TRIANGOLINO NERO IN ALTO A DESTRA SE C'È UNA NOTA (Role 106)
    if model.data(index, 106):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#000000"))

        triangolo = [
            r.topRight(),
            r.topRight() + QPoint(-7, 0),
            r.topRight() + QPoint(0, 7)
        ]
        painter.drawPolygon(QPolygon(triangolo))

    # 6. EVIDENZIAZIONE E BORDO PERIMETRALE DI SELEZIONE
    if option.state & QStyle.StateFlag.State_Selected:
        sel_model = table.selectionModel()

        # Verifica rapida se la selezione è multipla usando i range (senza espandere gli indici)
        selection_ranges = sel_model.selection()
        has_multiple = len(selection_ranges) > 1 or any(rng.width() * rng.height() > 1 for rng in selection_ranges)

        # Tint azzurro uniforme su tutta l'area selezionata
        painter.fillRect(r, QColor(2, 132, 199, 35))

        # Verifica se questa cella è la prima cella cliccata al momento del drag
        drag_start = getattr(table, "cella_inizio_drag", None)
        is_origin_drag_cell = (drag_start == (row, col)) and has_multiple

        # Calcolo selezione dei 4 vicini per delimitare il perimetro esterno (usando isSelected che è ottimizzato)
        top_sel = sel_model.isSelected(model.index(row - 1, col)) if row > 0 else False
        bottom_sel = sel_model.isSelected(model.index(row + 1, col)) if row < table.rowCount() - 1 else False
        left_sel = sel_model.isSelected(model.index(row, col - 1)) if col > 0 else False
        right_sel = sel_model.isSelected(model.index(row, col + 1)) if col < table.columnCount() - 1 else False

        pen_bordo_sel = QPen(QColor("#0284c7"), 2, Qt.PenStyle.SolidLine)
        painter.setPen(pen_bordo_sel)

        # Disegna il riquadro interno solo sulla cella di partenza della selezione
        if is_origin_drag_cell:
            painter.drawRect(r.adjusted(0, 0, -1, -1))

        # Traccia solo le linee esterne del perimetro generale del blocco selezionato
        if not top_sel:
            painter.drawLine(r.topLeft(), r.topRight())
        if not bottom_sel:
            painter.drawLine(r.bottomLeft(), r.bottomRight())
        if not left_sel:
            painter.drawLine(r.topLeft(), r.bottomLeft())
        if not right_sel:
            painter.drawLine(r.topRight(), r.bottomRight())

    painter.setPen(Qt.PenStyle.NoPen)
    painter.restore()

