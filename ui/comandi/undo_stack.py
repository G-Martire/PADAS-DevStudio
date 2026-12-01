from PyQt6.QtGui import QUndoCommand, QColor, QBrush, QFont, QPen
from PyQt6.QtWidgets import QTableWidgetItem
from PyQt6.QtCore import Qt

class ModificaCellaCommand(QUndoCommand):
    """Comando Undo/Redo per la modifica delle celle preservando gli stili (colore, font, etc.)."""
    def __init__(self, table, row, col, vec_val, nuo_val):
        super().__init__()
        self.table = table
        self.row = row
        self.col = col
        self.vec_val = vec_val
        self.nuo_val = nuo_val

    def _imposta_testo_preservando_stili(self, testo):
        self.table.blockSignals(True)
        item = self.table.item(self.row, self.col)
        
        if not item:
            item = QTableWidgetItem()
            self.table.setItem(self.row, self.col, item)
            
        item.setText(testo)
        self.table.blockSignals(False)

    def undo(self):
        self._imposta_testo_preservando_stili(self.vec_val)

    def redo(self):
        self._imposta_testo_preservando_stili(self.nuo_val)

class RidimensionaColonnaCommand(QUndoCommand):
    """Comando Undo/Redo per la dimensione di una colonna."""
    def __init__(self, table, col_index, vec_width, nuo_width):
        super().__init__()
        self.table = table
        self.col_index = col_index
        self.vec_width = vec_width
        self.nuo_width = nuo_width

    def undo(self):
        self.table.setColumnWidth(self.col_index, self.vec_width)

    def redo(self):
        self.table.setColumnWidth(self.col_index, self.nuo_width)

class RidimensionaRigaCommand(QUndoCommand):
    """Comando Undo/Redo per l'altezza di una riga."""
    def __init__(self, table, row_index, vec_height, nuo_height):
        super().__init__()
        self.table = table
        self.row_index = row_index
        self.vec_height = vec_height
        self.nuo_height = nuo_height

    def undo(self):
        self.table.setRowHeight(self.row_index, self.vec_height)

    def redo(self):
        self.table.setRowHeight(self.row_index, self.nuo_height)

class CaricaStatoGrigliaCommand(QUndoCommand):
    """Comando Undo/Redo per il caricamento o reset della griglia."""
    def __init__(self, grid, vec_dati, nuo_dati, vec_rows, nuo_rows):
        super().__init__()
        self.grid = grid
        self.vec_dati = vec_dati
        self.nuo_dati = nuo_dati
        self.vec_rows = vec_rows
        self.nuo_rows = nuo_rows

    def undo(self):
        self._applica_stato(self.vec_dati, self.vec_rows)

    def redo(self):
        self._applica_stato(self.nuo_dati, self.nuo_rows)

    def _applica_stato(self, dati, target_rows):
        self.grid.blockSignals(True)
        self.grid.setRowCount(target_rows)
        self.grid.clearContents()

        # Resetta tutti gli unmerge
        self.grid.clearSpans()

        # Collega il DelegateBordi
        try:
            from applicazioni.tabelle.ui.comandi.formattazione import DelegateBordi
            if not isinstance(self.grid.itemDelegate(), DelegateBordi):
                self.grid.setItemDelegate(DelegateBordi(self.grid))
        except Exception:
            pass

        lettere_colonne = [chr(i) for i in range(ord('A'), ord('Z') + 1)]

        for r_idx, riga in enumerate(dati):
            if r_idx >= target_rows:
                break

            for c_idx, col_name in enumerate(lettere_colonne):
                if col_name in riga:
                    val = riga[col_name]
                    if val == "" or val is None:
                        continue

                    item = QTableWidgetItem()

                    if isinstance(val, dict):
                        item.setText(str(val.get("v", "")))
                        if "bg" in val: item.setBackground(QBrush(QColor(val["bg"])))
                        if "fg" in val: item.setForeground(QBrush(QColor(val["fg"])))
                        
                        font = QFont()
                        if val.get("bold"): font.setBold(True)
                        if "fs" in val and isinstance(val["fs"], int) and val["fs"] > 0:
                            font.setPointSize(val["fs"])
                        item.setFont(font)

                        # Ripristino Merge (Span)
                        r_span = val.get("rs", 1)
                        c_span = val.get("cs", 1)
                        if r_span > 1 or c_span > 1:
                            self.grid.setSpan(r_idx, c_idx, r_span, c_span)

                        # Ripristino Allineamento e Wrap
                        if "align" in val:
                            item.setTextAlignment(int(val["align"]))
                        if "wrap" in val:
                            item.setData(104, val["wrap"])

                        if "bd" in val:
                            bd = val["bd"]
                            def _dict_to_pen(d):
                                if isinstance(d, dict) and "c" in d and "w" in d and "s" in d:
                                    try:
                                        return QPen(QColor(d["c"]), int(d["w"]), Qt.PenStyle(int(d["s"])))
                                    except Exception:
                                        pass
                                return None

                            if "b" in bd: item.setData(100, _dict_to_pen(bd["b"]))
                            if "t" in bd: item.setData(101, _dict_to_pen(bd["t"]))
                            if "l" in bd: item.setData(102, _dict_to_pen(bd["l"]))
                            if "r" in bd: item.setData(103, _dict_to_pen(bd["r"]))
                    else:
                        item.setText(str(val))

                    self.grid.setItem(r_idx, c_idx, item)

                    if isinstance(val, dict) and "fs" in val and val["fs"] > 0:
                        self.grid.resizeRowToContents(r_idx)

        self.grid.blockSignals(False)
        self.grid.viewport().update()

class CambiaColoreSfondoCommand(QUndoCommand):
    """Comando Undo/Redo per il colore di sfondo con protezione dal nero di default."""
    def __init__(self, table, row, col, vec_color, nuo_color):
        super().__init__()
        self.table = table
        self.row = row
        self.col = col
        self.vec_color = vec_color
        self.nuo_color = nuo_color

    def _imposta_sfondo(self, color):
        self.table.blockSignals(True)
        
        item = self.table.item(self.row, self.col)
        if not item:
            item = QTableWidgetItem()
            self.table.setItem(self.row, self.col, item)

        if not color.isValid() or color == QColor("transparent") or color.name() == "#000000" and self.vec_color == QColor("transparent"):
            item.setBackground(QBrush())
        else:
            item.setBackground(QBrush(color))

        testo = item.text()
        if testo:
            item.setText(str(testo).strip())

        self.table.blockSignals(False)

    def undo(self):
        self._imposta_sfondo(self.vec_color)

    def redo(self):
        self._imposta_sfondo(self.nuo_color)

class CambiaColoreTestoCommand(QUndoCommand):
    """Comando Undo/Redo per il colore del testo (foreground) con protezione segnali."""
    def __init__(self, table, row, col, vec_color, nuo_color):
        super().__init__()
        self.table = table
        self.row = row
        self.col = col
        self.vec_color = vec_color
        self.nuo_color = nuo_color

    def _imposta_colore_testo(self, color):
        self.table.blockSignals(True)
        item = self.table.item(self.row, self.col)
        if not item:
            item = QTableWidgetItem()
            self.table.setItem(self.row, self.col, item)

        if color == QColor("transparent") or not color.isValid():
            item.setForeground(QBrush(QColor("black")))
        else:
            item.setForeground(QBrush(color))

        self.table.blockSignals(False)

    def undo(self):
        self._imposta_colore_testo(self.vec_color)

    def redo(self):
        self._imposta_colore_testo(self.nuo_color)

class CambiaStileTestoCommand(QUndoCommand):
    """Comando Undo/Redo per lo stile del font (Grassetto, Corsivo)."""
    def __init__(self, table, row, col, vec_font, nuo_font):
        super().__init__()
        self.table = table
        self.row = row
        self.col = col
        self.vec_font = vec_font
        self.nuo_font = nuo_font

    def _imposta_font(self, font):
        self.table.blockSignals(True)
        item = self.table.item(self.row, self.col)
        if not item:
            item = QTableWidgetItem()
            self.table.setItem(self.row, self.col, item)

        item.setFont(font)
        self.table.blockSignals(False)

    def undo(self):
        self._imposta_font(self.vec_font)

    def redo(self):
        self._imposta_font(self.nuo_font)

class CambiaDimensioneFontCommand(QUndoCommand):
    """Comando Undo/Redo per la dimensione del font con adattamento riga."""
    def __init__(self, table, row, col, vec_size, nuo_size):
        super().__init__()
        self.table = table
        self.row = row
        self.col = col
        self.vec_size = vec_size
        self.nuo_size = nuo_size

    def _imposta_dimensione(self, size):
        self.table.blockSignals(True)
        item = self.table.item(self.row, self.col)
        if not item:
            item = QTableWidgetItem()
            self.table.setItem(self.row, self.col, item)

        font = item.font()
        font.setPointSize(max(1, size) if size > 0 else 10)
        item.setFont(font)

        self.table.resizeRowToContents(self.row)
        self.table.blockSignals(False)

    def undo(self):
        self._imposta_dimensione(self.vec_size)

    def redo(self):
        self._imposta_dimensione(self.nuo_size)

class CambiaBordiCommand(QUndoCommand):
    """Comando Undo/Redo per la formattazione dei bordi delle celle."""
    def __init__(self, table, modif_list):
        super().__init__()
        self.table = table
        self.modif_list = modif_list

    def _applica_penne(self, applica_nuovi=True):
        self.table.blockSignals(True)
        for r, c, v_b, v_a, v_s, v_d, n_b, n_a, n_s, n_d in self.modif_list:
            item = self.table.item(r, c)
            if not item:
                item = QTableWidgetItem()
                self.table.setItem(r, c, item)

            basso = n_b if applica_nuovi else v_b
            alto = n_a if applica_nuovi else v_a
            sin = n_s if applica_nuovi else v_s
            des = n_d if applica_nuovi else v_d

            item.setData(100, basso)  
            item.setData(101, alto)   
            item.setData(102, sin)    
            item.setData(103, des)    

        self.table.blockSignals(False)
        self.table.viewport().update()

    def undo(self):
        self._applica_penne(applica_nuovi=False)

    def redo(self):
        self._applica_penne(applica_nuovi=True)

