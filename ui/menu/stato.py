from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPen
from applicazioni.tabelle.ui.comandi import CaricaStatoGrigliaCommand


def estrai_stato_attuale(grid, lettere_colonne):
    """Utility per fotografare testo, formattazione, note, allineamenti e wrap di ogni cella."""
    dati = []
    dict_note = {}

    for r in range(grid.rowCount()):
        riga_dati = {}
        ha_contenuto = False
        for c, col_name in enumerate(lettere_colonne):
            item = grid.item(r, c)
            
            r_span = grid.rowSpan(r, c)
            c_span = grid.columnSpan(r, c)

            if not item and r_span == 1 and c_span == 1:
                riga_dati[col_name] = ""
                continue

            testo = item.text() if item else ""
            bg_color = item.background().color().name() if item and item.background() and item.background().color().isValid() and item.background().style() != Qt.BrushStyle.NoBrush else None
            fg_color = item.foreground().color().name() if item and item.foreground() and item.foreground().color().isValid() else None
            is_bold = item.font().bold() if item else False
            font_size = item.font().pointSize() if item and item.font().pointSize() > 0 else 10

            dati_nota = item.data(106) if item else None
            if dati_nota:
                cell_key = f"{col_name}{r + 1}"
                if isinstance(dati_nota, dict):
                    dict_note[cell_key] = {
                        "html": dati_nota.get("html", ""),
                        "w": dati_nota.get("size").width() if dati_nota.get("size") else 260,
                        "h": dati_nota.get("size").height() if dati_nota.get("size") else 160
                    }
                else:
                    dict_note[cell_key] = {"html": str(dati_nota), "w": 260, "h": 160}

            b_basso = item.data(100) if item else None
            b_alto = item.data(101) if item else None
            b_sin = item.data(102) if item else None
            b_des = item.data(103) if item else None

            align_val = int(item.textAlignment()) if item and item.textAlignment() != 0 else None
            wrap_val = item.data(104) if item else None

            def _pen_to_dict(p):
                if p and isinstance(p, QPen):
                    return {"c": p.color().name(), "w": p.width(), "s": p.style().value}
                return None

            bordi_dict = {}
            if b_basso: bordi_dict["b"] = _pen_to_dict(b_basso)
            if b_alto: bordi_dict["t"] = _pen_to_dict(b_alto)
            if b_sin: bordi_dict["l"] = _pen_to_dict(b_sin)
            if b_des: bordi_dict["r"] = _pen_to_dict(b_des)

            ha_stile = (
                (bg_color and bg_color != "#000000") or 
                (fg_color and fg_color != "#000000") or 
                is_bold or 
                (font_size != 10) or 
                bool(bordi_dict) or 
                (r_span > 1 or c_span > 1) or
                align_val is not None or
                wrap_val is not None or
                dati_nota is not None
            )

            if ha_stile or testo:
                ha_contenuto = True
                if ha_stile:
                    cell_data = {"v": testo}
                    if bg_color and bg_color != "#000000": cell_data["bg"] = bg_color
                    if fg_color and fg_color != "#000000": cell_data["fg"] = fg_color
                    if is_bold: cell_data["bold"] = True
                    if font_size != 10: cell_data["fs"] = font_size
                    if bordi_dict: cell_data["bd"] = bordi_dict
                    
                    if r_span > 1: cell_data["rs"] = r_span
                    if c_span > 1: cell_data["cs"] = c_span

                    if align_val is not None: cell_data["align"] = align_val
                    if wrap_val is not None: cell_data["wrap"] = wrap_val
                    if dati_nota: cell_data["ha_nota"] = True

                    riga_dati[col_name] = cell_data
                else:
                    riga_dati[col_name] = testo
            else:
                riga_dati[col_name] = ""

        if ha_contenuto:
            dati.append(riga_dati)
        else:
            dati.append({})

    return dati, dict_note


def nuovo_documento(grid, lettere_colonne=None):
    """Resetta la tabella creando un nuovo documento vuoto."""
    try:
        if lettere_colonne is None:
            lettere_colonne = [chr(i) for i in range(ord('A'), ord('Z') + 1)]

        vec_dati, _ = estrai_stato_attuale(grid, lettere_colonne)
        vec_rows = grid.rowCount()
        nuo_dati = []
        nuo_rows = 1000

        cmd = CaricaStatoGrigliaCommand(grid, vec_dati, nuo_dati, vec_rows, nuo_rows)
        grid.undo_stack.push(cmd)

        grid.blockSignals(True)
        grid.verticalHeader().setDefaultSectionSize(22)
        for r in range(grid.rowCount()):
            grid.setRowHeight(r, 22)

        grid.horizontalHeader().setDefaultSectionSize(100)
        for c in range(grid.columnCount()):
            grid.setColumnWidth(c, 100)

        # Reset Formattazione Condizionale
        grid.lista_regole_condizionali = []
        for r in range(grid.rowCount()):
            for c in range(grid.columnCount()):
                item = grid.item(r, c)
                if item:
                    item.setData(105, None)

        if hasattr(grid, "sidebar_ref") and grid.sidebar_ref:
            grid.sidebar_ref.aggiorna_lista_schede_visiva()

        grid.blockSignals(False)
        grid.viewport().update()

    except Exception:
        pass

