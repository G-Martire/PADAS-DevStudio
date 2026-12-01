from PyQt6.QtCore import QObject
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, 
    QTableWidgetItem, QPushButton, QComboBox, QSpinBox, QLineEdit, 
    QHeaderView, QMenu
)


def num_a_colonna(n):
    """Converte un indice 0-based nella lettera della colonna (0 -> A, 25 -> Z, 26 -> AA)."""
    stringa = ""
    n += 1
    while n > 0:
        n, resto = divmod(n - 1, 26)
        stringa = chr(65 + resto) + stringa
    return stringa


def colonna_a_num(col_str):
    """Converte una stringa di lettere colonna (es. 'A', 'AA', 'DO') in un indice 0-based."""
    col_str = str(col_str).strip().upper()
    if not col_str:
        return 0
    num = 0
    for char in col_str:
        if 'A' <= char <= 'Z':
            num = num * 26 + (ord(char) - ord('A') + 1)
    return max(0, num - 1)


class DialogAggiungiBlocco(QDialog):
    """Dialog per la configurazione delle regole di blocco con inserimento diretto di lettere per le colonne."""

    def __init__(self, parent, riga_selezionata=0, max_righe=1000):
        super().__init__(parent)
        self.setWindowTitle("Configura Blocco / Sticky Scroll")
        self.setFixedWidth(420)
        self.max_righe = max_righe

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        layout.addWidget(QLabel("<b>Tipo di Blocco:</b>"))
        self.combo_tipo = QComboBox()
        self.combo_tipo.addItems([
            "Solo righe selezionate e nascondi quelle sopra",
            "Righe fisso (Sticky Permanente)",
            "Righe dinamico (Sticky Delimitato)",
            "Solo colonne selezionate e nascondi quelle a sinistra",
            "Colonne fisso (Sticky Permanente)",
            "Colonne dinamico (Sticky Delimitato)"
        ])
        layout.addWidget(self.combo_tipo)

        # 1. Campo Inizio (SpinBox per righe, LineEdit per lettere colonna)
        layout_inizio = QHBoxLayout()
        self.lbl_inizio = QLabel("<b>Inizio (Riga):</b>")
        
        self.spin_inizio = QSpinBox()
        self.spin_inizio.setRange(1, max_righe)
        self.spin_inizio.setValue(max(1, riga_selezionata + 1))

        self.txt_col_inizio = QLineEdit()
        self.txt_col_inizio.setPlaceholderText("Es. A, B, DO")
        self.txt_col_inizio.setText("A")

        layout_inizio.addWidget(self.lbl_inizio)
        layout_inizio.addWidget(self.spin_inizio)
        layout_inizio.addWidget(self.txt_col_inizio)
        layout.addLayout(layout_inizio)

        # 2. Campo Quantità
        self.container_qty = QHBoxLayout()
        self.lbl_qty = QLabel("<b>Quantità elementi:</b>")
        self.spin_qty = QSpinBox()
        self.spin_qty.setRange(1, 100)
        self.spin_qty.setValue(1)
        self.container_qty.addWidget(self.lbl_qty)
        self.container_qty.addWidget(self.spin_qty)
        layout.addLayout(self.container_qty)

        # 3. Campo Fino A (SpinBox per righe, LineEdit per lettere colonna)
        self.container_fino_a = QHBoxLayout()
        self.lbl_fino_a = QLabel("<b>Fino alla (Riga):</b>")
        
        self.spin_fino_a = QSpinBox()
        self.spin_fino_a.setRange(1, max_righe)
        self.spin_fino_a.setValue(max(1, riga_selezionata + 30))

        self.txt_col_fino_a = QLineEdit()
        self.txt_col_fino_a.setPlaceholderText("Es. Z, AA, ES")
        self.txt_col_fino_a.setText("Z")

        self.container_fino_a.addWidget(self.lbl_fino_a)
        self.container_fino_a.addWidget(self.spin_fino_a)
        self.container_fino_a.addWidget(self.txt_col_fino_a)
        layout.addLayout(self.container_fino_a)

        layout.addWidget(QLabel("<b>Note / Descrizione:</b>"))
        self.txt_note = QLineEdit()
        self.txt_note.setPlaceholderText("-")
        layout.addWidget(self.txt_note)

        layout_btn = QHBoxLayout()
        btn_ok = QPushButton("Conferma")
        btn_cancel = QPushButton("Annulla")
        btn_ok.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.reject)
        layout_btn.addWidget(btn_ok)
        layout_btn.addWidget(btn_cancel)
        layout.addLayout(layout_btn)

        self.combo_tipo.currentIndexChanged.connect(self._aggiorna_interfaccia)
        self._aggiorna_interfaccia(self.combo_tipo.currentIndex())

    def _aggiorna_interfaccia(self, index):
        is_colonna = (index >= 3)
        is_bounded = (index in (2, 5))

        if is_colonna:
            self.lbl_inizio.setText("<b>Inizio (Colonna Lettera):</b>")
            self.lbl_fino_a.setText("<b>Fino alla (Colonna Lettera):</b>")
            self.lbl_qty.setText("<b>Quante Colonne:</b>")
            
            self.spin_inizio.setVisible(False)
            self.txt_col_inizio.setVisible(True)

            self.spin_fino_a.setVisible(False)
            self.txt_col_fino_a.setVisible(is_bounded)
        else:
            self.lbl_inizio.setText("<b>Inizio (Riga):</b>")
            self.lbl_fino_a.setText("<b>Fino alla (Riga):</b>")
            self.lbl_qty.setText("<b>Quante Righe:</b>")

            self.spin_inizio.setVisible(True)
            self.txt_col_inizio.setVisible(False)

            self.spin_fino_a.setVisible(is_bounded)
            self.txt_col_fino_a.setVisible(False)

        self.lbl_fino_a.setVisible(is_bounded)
        self.lbl_qty.setVisible(is_bounded)
        self.spin_qty.setVisible(is_bounded)

    def get_dati(self):
        tipo_idx = self.combo_tipo.currentIndex()
        tipi_map = {
            0: "pin_hide_row", 1: "righe_fisso", 2: "righe_dinamico",
            3: "pin_hide_col", 4: "colonne_fisso", 5: "colonne_dinamico"
        }
        is_colonna = (tipo_idx >= 3)

        if is_colonna:
            idx_inizio = colonna_a_num(self.txt_col_inizio.text())
            idx_fino_a = colonna_a_num(self.txt_col_fino_a.text()) if tipo_idx in (2, 5) else None
        else:
            idx_inizio = self.spin_inizio.value() - 1
            idx_fino_a = self.spin_fino_a.value() - 1 if tipo_idx in (2, 5) else None

        return {
            "tipo": tipi_map.get(tipo_idx, "righe_fisso"),
            "riga": idx_inizio,
            "quantita": self.spin_qty.value() if tipo_idx in (2, 5) else 1,
            "fino_a": idx_fino_a,
            "note": self.txt_note.text().strip() or "-"
        }


class DialogGestioneBlocchi(QDialog):
    """Dashboard di controllo per la gestione e rimozione di tutte le regole attive."""

    def __init__(self, parent, gestore):
        super().__init__(parent)
        self.gestore = gestore
        self.setWindowTitle("Gestione Blocchi")
        self.resize(650, 360)

        layout = QVBoxLayout(self)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "Tipo Blocco", "Inizio (N°/Lett)", "Dettagli", "Note / Descrizione", "Azione"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)

        layout_ctrl = QHBoxLayout()
        btn_nuovo = QPushButton("➕ Nuova Regola...")
        btn_rimuovi_tutti = QPushButton("🗑️ Rimuovi Tutti i Blocchi")
        btn_chiudi = QPushButton("Chiudi")

        btn_nuovo.clicked.connect(self._nuova_regola)
        btn_rimuovi_tutti.clicked.connect(self._svuota_regole)
        btn_chiudi.clicked.connect(self.accept)

        layout_ctrl.addWidget(btn_nuovo)
        layout_ctrl.addWidget(btn_rimuovi_tutti)
        layout_ctrl.addStretch()
        layout_ctrl.addWidget(btn_chiudi)
        layout.addLayout(layout_ctrl)

        self._ricarica_tabella()

    def _ricarica_tabella(self):
        self.table.setRowCount(0)
        tipi_labels = {
            "pin_hide_row": "Solo selezionate (nascondi sopra)",
            "pin_hide_col": "Solo selezionate (nascondi sinistra)",
            "righe_fisso": "Righe fisso (Permanente)",
            "righe_dinamico": "Righe dinamico (Delimitato)",
            "colonne_fisso": "Colonne fisso (Permanente)",
            "colonne_dinamico": "Colonne dinamico (Delimitato)",
            "fino_a_riga": "Blocco fino a riga",
            "fino_a_colonna": "Blocco fino a colonna"
        }
        for i, rule in enumerate(self.gestore.regole):
            self.table.insertRow(i)
            tipo_text = tipi_labels.get(rule["tipo"], rule["tipo"])

            is_col = "col" in rule["tipo"]
            pos_str = num_a_colonna(rule['riga']) if is_col else f"Riga {rule['riga'] + 1}"

            qty = rule.get("quantita", 1)
            fino_a = rule.get("fino_a")
            if fino_a is not None:
                fino_str = num_a_colonna(fino_a) if is_col else f"Riga {fino_a + 1}"
                dettagli = f"Qtà: {qty} | Fino a: {fino_str}"
            else:
                dettagli = f"Qtà: {qty}"

            self.table.setItem(i, 0, QTableWidgetItem(tipo_text))
            self.table.setItem(i, 1, QTableWidgetItem(pos_str))
            self.table.setItem(i, 2, QTableWidgetItem(dettagli))
            self.table.setItem(i, 3, QTableWidgetItem(rule.get("note", "-")))

            btn_del = QPushButton("❌")
            btn_del.setFixedWidth(30)
            btn_del.clicked.connect(lambda ch, idx=i: self._elimina_regola(idx))
            self.table.setCellWidget(i, 4, btn_del)

    def _nuova_regola(self):
        riga_curr = self.gestore.grid.currentRow()
        dlg = DialogAggiungiBlocco(self, riga_selezionata=max(0, riga_curr), max_righe=self.gestore.grid.rowCount())
        if dlg.exec():
            dati = dlg.get_dati()
            self.gestore.aggiungi_regola(dati)
            self._ricarica_tabella()

    def _elimina_regola(self, index):
        self.gestore.rimuovi_regola(index)
        self._ricarica_tabella()

    def _svuota_regole(self):
        self.gestore.svuota_regole()
        self._ricarica_tabella()


class GestoreBlocchi(QObject):
    """Controller delle regole di blocco con supporto a fasce dinamiche multiple (Blu, Giallo, Verde)."""

    def __init__(self, grid):
        super().__init__(grid)
        self.grid = grid
        self.regole = []

        self.grid.verticalScrollBar().valueChanged.connect(self._on_scroll)
        self.grid.horizontalScrollBar().valueChanged.connect(self._on_scroll)

    def crea_menu_blocca(self):
        """Genera la struttura del sub-menu 'Blocca' per il menu 'Visualizza'."""
        menu = QMenu("Blocca", self.grid)

        act_fino_r = menu.addAction("Fino alla riga (selezionato)")
        act_fino_c = menu.addAction("Fino alla colonna (selezionato)")
        menu.addSeparator()

        act_hide_r = menu.addAction("Solo righe selezionate e nascondi quelle sopra")
        act_hide_c = menu.addAction("Solo colonne selezionate e nascondi quelle a sinistra")
        menu.addSeparator()

        lbl_hdr = menu.addAction("--- A INTERVALLO (Sticky) ---")
        lbl_hdr.setEnabled(False)

        act_rf = menu.addAction("Righe fisso (Sticky Permanente)")
        act_rd = menu.addAction("Righe dinamico (Sticky Delimitato)")
        act_cf = menu.addAction("Colonne fisso (Sticky Permanente)")
        act_cd = menu.addAction("Colonne dinamico (Sticky Delimitato)")
        menu.addSeparator()

        act_gestione = menu.addAction("Gestione blocchi")

        act_fino_r.triggered.connect(lambda: self._blocca_fino_a("fino_a_riga", max(0, self.grid.currentRow())))
        act_fino_c.triggered.connect(lambda: self._blocca_fino_a("fino_a_colonna", max(0, self.grid.currentColumn())))

        act_hide_r.triggered.connect(lambda: self.aggiungi_regola({"tipo": "pin_hide_row", "riga": max(0, self.grid.currentRow()), "note": "Nascondi pre."}))
        act_hide_c.triggered.connect(lambda: self.aggiungi_regola({"tipo": "pin_hide_col", "riga": max(0, self.grid.currentColumn()), "note": "Nascondi pre."}))

        act_rf.triggered.connect(lambda: self.aggiungi_regola({"tipo": "righe_fisso", "riga": max(0, self.grid.currentRow()), "note": "Sticky Permanente"}))
        act_rd.triggered.connect(lambda: self._apri_dialog_con_tipo(2))
        act_cf.triggered.connect(lambda: self.aggiungi_regola({"tipo": "colonne_fisso", "riga": max(0, self.grid.currentColumn()), "note": "Sticky Permanente"}))
        act_cd.triggered.connect(lambda: self._apri_dialog_con_tipo(5))

        act_gestione.triggered.connect(self.ApriDashboard)
        return menu

    def _blocca_fino_a(self, tipo, limite):
        for idx in range(0, limite + 1):
            self.aggiungi_regola({"tipo": tipo, "riga": idx, "note": "Blocco base"})

    def _apri_dialog_con_tipo(self, idx_tipo):
        dlg = DialogAggiungiBlocco(self.grid, riga_selezionata=max(0, self.grid.currentRow()), max_righe=self.grid.rowCount())
        dlg.combo_tipo.setCurrentIndex(idx_tipo)
        if dlg.exec():
            self.aggiungi_regola(dlg.get_dati())

    def aggiungi_regola(self, regola):
        self.regole.append(regola)
        self._applica_regole()

    def rimuovi_regola(self, index):
        if 0 <= index < len(self.regole):
            r = self.regole.pop(index)
            if r["tipo"] in ("pin_hide_row", "fino_a_riga"):
                for row in range(0, r["riga"]):
                    self.grid.setRowHidden(row, False)
            elif r["tipo"] in ("pin_hide_col", "fino_a_colonna"):
                for col in range(0, r["riga"]):
                    self.grid.setColumnHidden(col, False)
            self._applica_regole()

    def svuota_regole(self):
        for r in self.regole:
            if r["tipo"] in ("pin_hide_row", "fino_a_riga"):
                for row in range(0, r["riga"]):
                    self.grid.setRowHidden(row, False)
            elif r["tipo"] in ("pin_hide_col", "fino_a_colonna"):
                for col in range(0, r["riga"]):
                    self.grid.setColumnHidden(col, False)
        self.regole.clear()
        self._applica_regole()

    def _applica_regole(self):
        for rule in self.regole:
            r = rule.get("riga")
            if rule["tipo"] == "pin_hide_row":
                for row in range(0, r):
                    self.grid.setRowHidden(row, True)
            elif rule["tipo"] == "pin_hide_col":
                for col in range(0, r):
                    self.grid.setColumnHidden(col, True)

        if hasattr(self.grid, "overlay_corner") and self.grid.overlay_corner:
            self.grid.overlay_corner.sync_with_grid()
        self.grid.viewport().update()

    def _on_scroll(self, value=0):
        if hasattr(self.grid, "overlay_corner") and self.grid.overlay_corner:
            self.grid.overlay_corner.sync_with_grid()
        self.grid.viewport().update()

    def get_righe_bloccate_attive(self):
        """Restituisce dict {indice_riga: "colore"} ordinato per gerarchia (Blu -> Verde -> Giallo)."""
        attive = {}
        curr_scroll = self.grid.rowAt(0)
        if curr_scroll < 0: curr_scroll = 0

        for rule in self.regole:
            t = rule.get("tipo")
            r = rule.get("riga")
            qty = rule.get("quantita", 1)
            if r is None: continue

            # 1. Classico (BLU)
            if t in ("fino_a_riga", "pin_hide_row"):
                for offset in range(qty):
                    attive[r + offset] = "blu"

            # 2. Sticky Permanente (VERDE)
            elif t == "righe_fisso":
                if curr_scroll >= r:
                    for offset in range(qty):
                        attive[r + offset] = "verde"

            # 3. Sticky Dinamico (GIALLO)
            elif t == "righe_dinamico":
                fino_a = rule.get("fino_a", r)
                if r <= curr_scroll <= fino_a:
                    for offset in range(qty):
                        attive[r + offset] = "giallo"

        # Mappa priorità cromatica: Blu (1), Verde (2), Giallo (3)
        priorita = {"blu": 1, "verde": 2, "giallo": 3}
        chiavi_ordinate = sorted(attive.keys(), key=lambda k: (priorita.get(attive[k], 99), k))

        return {k: attive[k] for k in chiavi_ordinate}

    def get_colonne_bloccate_attive(self):
        """Restituisce dict {indice_colonna: "colore"} ordinato per gerarchia (Blu -> Verde -> Giallo)."""
        attive = {}
        curr_scroll = self.grid.columnAt(0)
        if curr_scroll < 0: curr_scroll = 0

        for rule in self.regole:
            t = rule.get("tipo")
            c = rule.get("riga")
            qty = rule.get("quantita", 1)
            if c is None: continue

            # 1. Classico (BLU)
            if t in ("fino_a_colonna", "pin_hide_col"):
                for offset in range(qty):
                    attive[c + offset] = "blu"

            # 2. Sticky Permanente (VERDE)
            elif t == "colonne_fisso":
                if curr_scroll >= c:
                    for offset in range(qty):
                        attive[c + offset] = "verde"

            # 3. Sticky Dinamico (GIALLO)
            elif t == "colonne_dinamico":
                fino_a = rule.get("fino_a", c)
                if c <= curr_scroll <= fino_a:
                    for offset in range(qty):
                        attive[c + offset] = "giallo"

        # Mappa priorità cromatica: Blu (1), Verde (2), Giallo (3)
        priorita = {"blu": 1, "verde": 2, "giallo": 3}
        chiavi_ordinate = sorted(attive.keys(), key=lambda k: (priorita.get(attive[k], 99), k))

        return {k: attive[k] for k in chiavi_ordinate}

    def ApriDashboard(self):
        dlg = DialogGestioneBlocchi(self.grid, self)
        dlg.exec()


