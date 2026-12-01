from PyQt6.QtGui import QUndoCommand

def col_to_idx(col_str):
    idx = 0
    for c in col_str.upper():
        if 'A' <= c <= 'Z':
            idx = idx * 26 + (ord(c) - ord('A') + 1)
    return max(0, idx - 1)

def idx_to_col(idx):
    idx += 1
    col_str = ""
    while idx > 0:
        idx, remainder = divmod(idx - 1, 26)
        col_str = chr(65 + remainder) + col_str
    return col_str

def normalizza_intervalli(testo_intervallo):
    """Normalizza, ordina e rimuove le sovrapposizioni dagli intervalli."""
    if not testo_intervallo or not testo_intervallo.strip():
        return "A1"

    blocchi_grezzi = testo_intervallo.replace(",", ";").split(";")
    intervalli_parsati = []

    for b in blocchi_grezzi:
        b = b.strip().upper()
        if not b:
            continue
        parti = b.split(":")
        try:
            def _parse_cell(c_str):
                c_code = "".join([c for c in c_str if c.isalpha()])
                r_code = "".join([c for c in c_str if c.isdigit()])
                return int(r_code) - 1, col_to_idx(c_code)

            r1, c1 = _parse_cell(parti[0])
            r2, c2 = _parse_cell(parti[1]) if len(parti) > 1 else (r1, c1)

            rmin, rmax = min(r1, r2), max(r1, r2)
            cmin, cmax = min(c1, c2), max(c1, c2)
            intervalli_parsati.append((rmin, rmax, cmin, cmax))
        except Exception:
            continue

    if not intervalli_parsati:
        return "A1"

    intervalli_parsati.sort(key=lambda x: (x[0], x[2]))

    intervalli_puliti = []
    for rmin, rmax, cmin, cmax in intervalli_parsati:
        esiste_sovrapposizione = False
        for i, (p_rmin, p_rmax, p_cmin, p_cmax) in enumerate(intervalli_puliti):
            if rmin >= p_rmin and rmax <= p_rmax and cmin >= p_cmin and cmax <= p_cmax:
                esiste_sovrapposizione = True
                break
            elif cmin >= p_cmin and cmax <= p_cmax and rmin <= p_rmax < rmax:
                rmin = p_rmax + 1
                
        if not esiste_sovrapposizione and rmin <= rmax and cmin <= cmax:
            intervalli_puliti.append((rmin, rmax, cmin, cmax))

    risultato_str = []
    for rmin, rmax, cmin, cmax in intervalli_puliti:
        c1_str = f"{idx_to_col(cmin)}{rmin + 1}"
        c2_str = f"{idx_to_col(cmax)}{rmax + 1}"
        if c1_str == c2_str:
            risultato_str.append(c1_str)
        else:
            risultato_str.append(f"{c1_str}:{c2_str}")

    return "; ".join(risultato_str)


class RegolaCondizionale:
    def __init__(self, intervallo_str, condizione, valore, bg_hex=None, fg_hex=None, bold=False, italic=False, strike=False):
        self.intervallo_str = normalizza_intervalli(intervallo_str)
        self.condizione = condizione
        self.valore = valore
        self.bg_hex = bg_hex
        self.fg_hex = fg_hex
        self.bold = bold
        self.italic = italic
        self.strike = strike

    def appartiene_all_intervallo(self, row, col):
        blocchi = self.intervallo_str.split(";")
        for b in blocchi:
            b = b.strip()
            parti = b.split(":")
            try:
                def _parse_cell(c_str):
                    c_code = "".join([c for c in c_str if c.isalpha()])
                    r_code = "".join([c for c in c_str if c.isdigit()])
                    return int(r_code) - 1, col_to_idx(c_code)

                r1, c1 = _parse_cell(parti[0])
                r2, c2 = _parse_cell(parti[1]) if len(parti) > 1 else (r1, c1)

                if r1 <= row <= r2 and c1 <= col <= c2:
                    return True
            except Exception:
                continue
        return False

    def valuta(self, testo_cella):
        testo = str(testo_cella or "").strip()
        val_ref = str(self.valore or "").strip()

        if self.condizione == "non_vuota": return len(testo) > 0
        elif self.condizione == "vuota": return len(testo) == 0
        elif self.condizione == "uguale": return testo.lower() == val_ref.lower()
        elif self.condizione == "contiene": return val_ref.lower() in testo.lower()
        elif self.condizione == "maggiore":
            try: return float(testo) > float(val_ref)
            except ValueError: return False
        elif self.condizione == "minore":
            try: return float(testo) < float(val_ref)
            except ValueError: return False
        return False


class CambiaRegoleCondizionaliCommand(QUndoCommand):
    """Comando Undo/Redo per le regole condizionali con notifica alla Sidebar."""
    def __init__(self, grid, vecchie_regole, nuove_regole):
        super().__init__()
        self.grid = grid
        self.vecchie_regole = list(vecchie_regole)
        self.nuove_regole = list(nuove_regole)

    def _applica(self, lista):
        self.grid.blockSignals(True)
        self.grid.lista_regole_condizionali = list(lista)

        # Reset stili Role 105
        for r in range(self.grid.rowCount()):
            for c in range(self.grid.columnCount()):
                item = self.grid.item(r, c)
                if item:
                    item.setData(105, None)

        # Applica regole
        for regola in lista:
            for r in range(self.grid.rowCount()):
                for c in range(self.grid.columnCount()):
                    if regola.appartiene_all_intervallo(r, c):
                        item = self.grid.item(r, c)
                        testo = item.text() if item else ""
                        if regola.valuta(testo):
                            if not item:
                                from PyQt6.QtWidgets import QTableWidgetItem
                                item = QTableWidgetItem()
                                self.grid.setItem(r, c, item)
                            
                            stile = {}
                            if regola.bg_hex: stile["bg"] = regola.bg_hex
                            if regola.fg_hex: stile["fg"] = regola.fg_hex
                            if regola.bold: stile["bold"] = True
                            if regola.italic: stile["italic"] = True
                            if regola.strike: stile["strike"] = True
                            item.setData(105, stile)

        self.grid.blockSignals(False)
        self.grid.viewport().update()

        # NOTIFICA ALLA SIDEBAR PER AGGIORNARE LE SCHEDE VISIVE DURANTE UNDO / REDO!
        if hasattr(self.grid, "sidebar_ref") and self.grid.sidebar_ref:
            self.grid.sidebar_ref.aggiorna_lista_schede_visiva()

    def undo(self):
        self._applica(self.vecchie_regole)

    def redo(self):
        self._applica(self.nuove_regole)