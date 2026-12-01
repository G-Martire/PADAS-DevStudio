import time
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QTextEdit, QPushButton, 
    QDialog, QFormLayout, QSpinBox, QColorDialog, QSizeGrip,
    QDialogButtonBox, QMenu, QInputDialog
)
from PyQt6.QtGui import QUndoCommand, QColor, QFont, QTextTableFormat, QBrush, QTextLength, QTextCursor
from PyQt6.QtCore import Qt, QSize


class DialogInserisciTabella(QDialog):
    """Dialog pulita con bottoni OK/Annulla per inserire una mini-tabella nella nota."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Inserisci Tabella")
        self.setFixedSize(220, 140)

        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        self.spin_righe = QSpinBox()
        self.spin_righe.setRange(1, 10)
        self.spin_righe.setValue(2)

        self.spin_colonne = QSpinBox()
        self.spin_colonne.setRange(1, 10)
        self.spin_colonne.setValue(2)

        form_layout.addRow("Righe:", self.spin_righe)
        form_layout.addRow("Colonne:", self.spin_colonne)
        layout.addLayout(form_layout)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_dimensioni(self):
        return self.spin_righe.value(), self.spin_colonne.value()

class EditorNotaTextEdit(QTextEdit):
    """TextEdit avanzato per la nota con supporto al Menu Contestuale e Navigazione Tastiera per le Tabelle."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._ultimo_invio_tempo = 0

    def _aggiorna_larghezze_colonne(self, table):
        """Helper per mantenere le colonne della mini-tabella con una larghezza fissa e uniforme."""
        fmt = table.format()
        num_cols = table.columns()
        fmt.setColumnWidthConstraints([QTextLength(QTextLength.Type.FixedLength, 75) for _ in range(num_cols)])
        table.setFormat(fmt)

    def keyPressEvent(self, event):
        cursor = self.textCursor()
        table = cursor.currentTable()

        if table:
            cell = table.cellAt(cursor)
            row = cell.row()
            col = cell.column()
            max_rows = table.rows()
            max_cols = table.columns()

            key = event.key()
            modifiers = event.modifiers()

            # --- GESTIONE TAB E SHIFT+TAB (Backtab) ---
            if key in (Qt.Key.Key_Tab, Qt.Key.Key_Backtab):
                is_shift = bool(modifiers & Qt.KeyboardModifier.ShiftModifier) or key == Qt.Key.Key_Backtab

                if is_shift:
                    if col > 0:
                        target_cell = table.cellAt(row, col - 1)
                    elif row > 0:
                        target_cell = table.cellAt(row - 1, max_cols - 1)
                    else:
                        target_cell = None
                else:
                    if col < max_cols - 1:
                        target_cell = table.cellAt(row, col + 1)
                    elif row < max_rows - 1:
                        target_cell = table.cellAt(row + 1, 0)
                    else:
                        target_cell = None

                if target_cell:
                    self.setTextCursor(target_cell.firstCursorPosition())
                
                event.accept()
                return

            # --- GESTIONE INVIO, DOPPIO INVIO E SHIFT+INVIO ---
            elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                tempo_attuale = time.time()
                e_doppio_invio = (tempo_attuale - self._ultimo_invio_tempo) < 0.35
                self._ultimo_invio_tempo = tempo_attuale

                if modifiers & Qt.KeyboardModifier.ShiftModifier:
                    if row > 0:
                        target_cell = table.cellAt(row - 1, col)
                        self.setTextCursor(target_cell.firstCursorPosition())
                    event.accept()
                    return

                elif e_doppio_invio:
                    if row < max_rows - 1:
                        target_cell = table.cellAt(row + 1, col)
                        self.setTextCursor(target_cell.firstCursorPosition())
                    else:
                        table.insertRows(max_rows, 1)
                        target_cell = table.cellAt(max_rows, col)
                        self.setTextCursor(target_cell.firstCursorPosition())
                    self._ultimo_invio_tempo = 0
                    event.accept()
                    return

                else:
                    first_pos = cell.firstCursorPosition()
                    last_pos = cell.lastCursorPosition()
                    
                    if cursor.hasSelection():
                        super().keyPressEvent(event)
                    else:
                        cursor.setPosition(first_pos.position())
                        cursor.setPosition(last_pos.position(), QTextCursor.MoveMode.KeepAnchor)
                        self.setTextCursor(cursor)
                    event.accept()
                    return

        super().keyPressEvent(event)

    def contextMenuEvent(self, event):
        cursor = self.cursorForPosition(event.pos())
        self.setTextCursor(cursor)
        
        table = cursor.currentTable()

        if table:
            menu = QMenu(self)
            
            cell = table.cellAt(cursor)
            row = cell.row()
            col = cell.column()

            act_r_sopra = menu.addAction("➕ Aggiungi riga sopra")
            act_r_sotto = menu.addAction("➕ Aggiungi riga sotto")
            menu.addSeparator()
            act_c_sin = menu.addAction("➕ Aggiungi colonna a sinistra")
            act_c_des = menu.addAction("➕ Aggiungi colonna a destra")
            menu.addSeparator()
            act_r_num = menu.addAction("🔢 Aggiungi N righe...")
            act_c_num = menu.addAction("🔢 Aggiungi N colonne...")
            menu.addSeparator()
            act_del_r = menu.addAction("🗑️ Elimina riga")
            act_del_c = menu.addAction("🗑️ Elimina colonna")

            action = menu.exec(event.globalPos())

            if action == act_r_sopra:
                table.insertRows(row, 1)
            elif action == act_r_sotto:
                table.insertRows(row + 1, 1)
            elif action == act_c_sin:
                table.insertColumns(col, 1)
                self._aggiorna_larghezze_colonne(table)
            elif action == act_c_des:
                table.insertColumns(col + 1, 1)
                self._aggiorna_larghezze_colonne(table)
            elif action == act_r_num:
                num, ok = QInputDialog.getInt(self, "Righe", "Quante righe vuoi aggiungere?", 2, 1, 50)
                if ok:
                    table.insertRows(row + 1, num)
            elif action == act_c_num:
                num, ok = QInputDialog.getInt(self, "Colonne", "Quante colonne vuoi aggiungere?", 2, 1, 20)
                if ok:
                    table.insertColumns(col + 1, num)
                    self._aggiorna_larghezze_colonne(table)
            elif action == act_del_r:
                table.removeRows(row, 1)
            elif action == act_del_c:
                table.removeColumns(col, 1)
                self._aggiorna_larghezze_colonne(table)
            
            event.accept()
        else:
            super().contextMenuEvent(event)

class PopupNotaWidget(QFrame):
    """Widget Nota con autosalvataggio e gestione tabelle avanzata."""
    def __init__(self, item, grid, modalita_lettura=False, parent=None):
        super().__init__(parent or grid, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)
        self.item = item
        self.grid = grid
        self.modalita_lettura = modalita_lettura
        self.gia_salvato = False

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.setStyleSheet("""
            QFrame#PopupNota {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
            }
            QPushButton {
                background: transparent;
                border: none;
                font-size: 11px;
                font-weight: bold;
                padding: 3px 6px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #f1f5f9;
            }
        """)
        self.setObjectName("PopupNota")

        layout_main = QVBoxLayout(self)
        layout_main.setContentsMargins(6, 6, 6, 6)
        layout_main.setSpacing(4)

        if not self.modalita_lettura:
            layout_tools = QHBoxLayout()
            layout_tools.setSpacing(2)

            self.btn_bold = QPushButton("B")
            self.btn_bold.setStyleSheet("font-weight: bold;")
            self.btn_bold.setToolTip("Grassetto")
            self.btn_bold.clicked.connect(self._toggle_bold)

            self.btn_italic = QPushButton("I")
            self.btn_italic.setStyleSheet("font-style: italic;")
            self.btn_italic.setToolTip("Corsivo")
            self.btn_italic.clicked.connect(self._toggle_italic)

            self.btn_color = QPushButton("🎨")
            self.btn_color.setToolTip("Colore Testo")
            self.btn_color.clicked.connect(self._scegli_colore)

            self.btn_table = QPushButton("📊")
            self.btn_table.setToolTip("Inserisci Mini-Tabella")
            self.btn_table.clicked.connect(self._inserisci_tabella)

            self.btn_reset_size = QPushButton("🔄")
            self.btn_reset_size.setToolTip("Resetta Dimensione Nota")
            self.btn_reset_size.clicked.connect(self._reset_dimensione)

            self.btn_ok = QPushButton("✓ OK")
            self.btn_ok.setStyleSheet("color: #0f766e; font-weight: bold; background-color: #ccfbf1; padding: 2px 8px;")
            self.btn_ok.setToolTip("Salva e Chiudi Nota")
            self.btn_ok.clicked.connect(self.close)

            layout_tools.addWidget(self.btn_bold)
            layout_tools.addWidget(self.btn_italic)
            layout_tools.addWidget(self.btn_color)
            layout_tools.addWidget(self.btn_table)
            layout_tools.addWidget(self.btn_reset_size)
            layout_tools.addStretch()
            layout_tools.addWidget(self.btn_ok)

            layout_main.addLayout(layout_tools)

            linea = QFrame()
            linea.setFrameShape(QFrame.Shape.HLine)
            linea.setStyleSheet("color: #e2e8f0; margin: 2px 0px;")
            layout_main.addWidget(linea)

        self.editor = EditorNotaTextEdit()
        self.editor.setStyleSheet("QTextEdit { background: transparent; border: none; font-size: 12px; }")
        if self.modalita_lettura:
            self.editor.setReadOnly(True)

        dati_nota = self.item.data(106) if self.item else None
        if isinstance(dati_nota, dict):
            self.editor.setHtml(dati_nota.get("html", ""))
            self.size_salvata = dati_nota.get("size", QSize(260, 160))
        else:
            self.editor.setHtml(str(dati_nota or ""))
            self.size_salvata = QSize(260, 160)

        layout_main.addWidget(self.editor)

        if not self.modalita_lettura:
            layout_bottom = QHBoxLayout()
            layout_bottom.setContentsMargins(0, 0, 0, 0)
            layout_bottom.addStretch()
            
            self.grip = QSizeGrip(self)
            self.grip.setStyleSheet("width: 12px; height: 12px;")
            layout_bottom.addWidget(self.grip)
            layout_main.addLayout(layout_bottom)

        self.resize(self.size_salvata)

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        if not self.modalita_lettura:
            self.salva_nota_su_item()
            self.close()

    def _toggle_bold(self):
        fmt = self.editor.currentCharFormat()
        fmt.setFontWeight(QFont.Weight.Bold if fmt.fontWeight() != QFont.Weight.Bold else QFont.Weight.Normal)
        self.editor.mergeCurrentCharFormat(fmt)

    def _toggle_italic(self):
        fmt = self.editor.currentCharFormat()
        fmt.setFontItalic(not fmt.fontItalic())
        self.editor.mergeCurrentCharFormat(fmt)

    def _scegli_colore(self):
        col = QColorDialog.getColor(Qt.GlobalColor.black, self, "Seleziona Colore Testo")
        if col.isValid():
            fmt = self.editor.currentCharFormat()
            fmt.setForeground(col)
            self.editor.mergeCurrentCharFormat(fmt)

    def _inserisci_tabella(self):
        dlg = DialogInserisciTabella(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            righe, cols = dlg.get_dimensioni()
            
            cursor = self.editor.textCursor()
            table_format = QTextTableFormat()
            table_format.setBorder(1)
            table_format.setBorderBrush(QBrush(QColor("#cbd5e1")))
            table_format.setCellPadding(4)
            table_format.setCellSpacing(0)
            
            constraints = [QTextLength(QTextLength.Type.FixedLength, 75) for _ in range(cols)]
            table_format.setColumnWidthConstraints(constraints)
            
            cursor.insertTable(righe, cols, table_format)

    def _reset_dimensione(self):
        self.resize(QSize(260, 160))
        self.salva_nota_su_item()

    def salva_nota_su_item(self):
        if self.modalita_lettura or self.gia_salvato or not self.item:
            return
        
        self.gia_salvato = True
        html_txt = self.editor.toHtml()
        
        if not self.editor.toPlainText().strip():
            nuovi_dati = None
        else:
            nuovi_dati = {
                "html": html_txt,
                "size": self.size()
            }

        vecchi_dati = self.item.data(106)
        
        if vecchi_dati != nuovi_dati:
            cmd = CambiaNotaCommand(self.grid, self.item, vecchi_dati, nuovi_dati)
            self.grid.undo_stack.push(cmd)

class CambiaNotaCommand(QUndoCommand):
    def __init__(self, grid, item, vecchi_dati, nuovi_dati):
        super().__init__()
        self.grid = grid
        self.item = item
        self.vecchi_dati = vecchi_dati
        self.nuovi_dati = nuovi_dati

    def undo(self):
        self.item.setData(106, self.vecchi_dati)
        self.grid.viewport().update()

    def redo(self):
        self.item.setData(106, self.nuovi_dati)
        self.grid.viewport().update()

