from PyQt6.QtWidgets import QTableWidget, QTableWidgetItem, QMenu, QApplication
from PyQt6.QtGui import QKeySequence
from PyQt6.QtCore import Qt

from applicazioni.tabelle.ui.comandi import (
    copia_negli_appunti,
    copia_riferimenti_negli_appunti,
    incolla_da_appunti,
    cancella_celle_selezionate,
)
from applicazioni.tabelle.ui.comandi.copia_incolla.riferimenti import estrai_riferimenti_da_testo
from applicazioni.tabelle.ui.grid.toolbar import converti_range_in_testo





class GridEventsMixin:
    """Mixin per la gestione modulare di tutti gli eventi interattivi (Mouse, Tastiera, ContextMenu) della griglia."""

    def mousePressEvent(self, event):
        self._interazione_mouse = True

        if self.popup_nota_attivo and not getattr(self.popup_nota_attivo, 'modalita_lettura', False):
            self.popup_nota_attivo.salva_nota_su_item()
            self.popup_nota_attivo.close()
            self.popup_nota_attivo = None

        # Intercettazione Mouse per selezione riferimenti a IDE attivo
        if self.popup_ide_attivo:
            pos = event.position().toPoint() if hasattr(event, 'position') else event.pos()
            index = self.indexAt(pos)
            if index.isValid():
                r, c = index.row(), index.column()
                self._ide_drag_start = (r, c)
                testo_ref = converti_range_in_testo(r, c, r, c)
                
                # Rileva se il tasto SHIFT è premuto durante il clic
                shift_premuto = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
                
                self.popup_ide_attivo.aggiorna_riferimento_selezionato(
                    testo_ref, 
                    inizio_nuovo_blocco=True, 
                    con_shift=shift_premuto
                )
                event.accept()
                return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        # 1. Trascinamento Mouse per estensione Range a IDE attivo
        if self.popup_ide_attivo and getattr(self, "_ide_drag_start", None) is not None:
            pos = event.position().toPoint() if hasattr(event, 'position') else event.pos()
            index = self.indexAt(pos)
            if index.isValid():
                r_fine, c_fine = index.row(), index.column()
                r_inizio, c_inizio = self._ide_drag_start
                testo_ref = converti_range_in_testo(r_inizio, c_inizio, r_fine, c_fine)
                
                shift_premuto = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
                
                self.popup_ide_attivo.aggiorna_riferimento_selezionato(
                    testo_ref, 
                    inizio_nuovo_blocco=False, 
                    con_shift=shift_premuto
                )
                event.accept()
                return

        # 2. Gestione Hover Popup Note
        super().mouseMoveEvent(event)
        pos = event.position().toPoint() if hasattr(event, 'position') else event.pos()
        index = self.indexAt(pos)
        
        if index.isValid():
            r, c = index.row(), index.column()
            if (r, c) != self.last_hover_cell:
                self.last_hover_cell = (r, c)
                item = self.item(r, c)
                
                if self.popup_nota_attivo and getattr(self.popup_nota_attivo, 'modalita_lettura', False):
                    self.popup_nota_attivo.close()
                    self.popup_nota_attivo = None

                if item and item.data(106):
                    from applicazioni.tabelle.ui.comandi.note import PopupNotaWidget
                    self.popup_nota_attivo = PopupNotaWidget(item, self, modalita_lettura=True)
                    rect_cell = self.visualItemRect(item)
                    pos_global = self.viewport().mapToGlobal(rect_cell.topRight())
                    self.popup_nota_attivo.move(pos_global.x() + 5, pos_global.y())
                    self.popup_nota_attivo.show()
        else:
            if self.popup_nota_attivo and getattr(self.popup_nota_attivo, 'modalita_lettura', False):
                self.popup_nota_attivo.close()
                self.popup_nota_attivo = None
            self.last_hover_cell = None

    def mouseReleaseEvent(self, event):
        if self.popup_ide_attivo and getattr(self, "_ide_drag_start", None) is not None:
            self._ide_drag_start = None
            
            if hasattr(self.popup_ide_attivo, "editor"):
                self.popup_ide_attivo.editor.setFocus()
                cursor = self.popup_ide_attivo.editor.textCursor()
                cursor.movePosition(cursor.MoveOperation.End)
                self.popup_ide_attivo.editor.setTextCursor(cursor)

            event.accept()
            return

        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        curr_row, curr_col = self.currentRow(), self.currentColumn()
        item = self.item(curr_row, curr_col)

        if item and item.text().startswith("="):
            self._apri_popup_ide(item)
            event.accept()
            return

        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event):
        key = event.key()
        modifiers = event.modifiers()
        text_typed = event.text()

        # 1. Chiusura IDE se si digita un altro tasto d'azione all'esterno
        if self.popup_ide_attivo and (text_typed != "=" or key in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace)):
            self.popup_ide_attivo.chiudi_senza_salvare()
            return

        # 2. Gestione Copia Riferimenti (Ctrl+Shift+C)
        if key == Qt.Key.Key_C and (modifiers & Qt.KeyboardModifier.ControlModifier) and (modifiers & Qt.KeyboardModifier.ShiftModifier):
            copia_riferimenti_negli_appunti(self)
            event.accept()
            return

        # 3. Gestione Incolla e Copia Standard
        elif event.matches(QKeySequence.StandardKey.Paste):
            incolla_da_appunti(self)
            self._aggiorna_ricalcolo_globale()
            return

        elif event.matches(QKeySequence.StandardKey.Copy):
            copia_negli_appunti(self)
            return

        # 4. Gestione Canc e Backspace
        elif key in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            self.blockSignals(True)
            try:
                cancella_celle_selezionate(self)
            finally:
                self.blockSignals(False)

            self._aggiorna_ricalcolo_globale()
            return

        curr_row = self.currentRow()
        curr_col = self.currentColumn()
        item = self.item(curr_row, curr_col)

        if self.state() == QTableWidget.State.EditingState:
            super().keyPressEvent(event)
            return

        formula_presente = False
        if item:
            txt = item.text()
            sorgente = item.data(112) or item.data(102)
            if txt.startswith("=") or (sorgente and str(sorgente).startswith("=")):
                formula_presente = True

        # Apertura IDE se si digita '=' o Invio su formula preesistente
        if text_typed == "=" or (key in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and formula_presente and not modifiers):
            if not item:
                item = QTableWidgetItem()
                self.setItem(curr_row, curr_col, item)

            self._apri_popup_ide(item)
            event.accept()
            return

        # Gestione Invio su celle normali
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if modifiers & Qt.KeyboardModifier.ShiftModifier:
                if curr_row > 0:
                    self.setCurrentCell(curr_row - 1, curr_col)
                event.accept()
                return
            else:
                if not item:
                    item = QTableWidgetItem()
                    self.setItem(curr_row, curr_col, item)
                self._valore_precedente = item.text()
                self.editItem(item)
                event.accept()
                return

        curr_item = self.currentItem()
        self._valore_precedente = curr_item.text() if curr_item else ""
        super().keyPressEvent(event)

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        r, c = self.currentRow(), self.currentColumn()
        item_corrente = self.item(r, c)
        ha_nota = bool(item_corrente.data(106)) if item_corrente else False

        # 1. Copia Riferimenti sempre disponibile
        menu.addAction("🔗 Copia Riferimenti Selezione\tCtrl+Shift+C", lambda: copia_riferimenti_negli_appunti(self))
        menu.addSeparator()

        # 2. Controllo se negli appunti ci sono riferimenti puliti validi
        clipboard_text = QApplication.clipboard().text() or ""
        riferimenti = estrai_riferimenti_da_testo(clipboard_text)

        if riferimenti:
            # Se ci sono riferimenti validi, mostra ESCLUSIVAMENTE l'Incolla Riferimenti
            if len(riferimenti) > 1:
                menu_ref = menu.addMenu("📋 Incolla Riferimenti")
                
                def _incolla_con_shift(modalita):
                    modifiers = QApplication.keyboardModifiers()
                    shift_premuto = bool(modifiers & Qt.KeyboardModifier.ShiftModifier)
                    incolla_da_appunti(self, modalita_riferimento=modalita, ordina=shift_premuto)
                    self._aggiorna_ricalcolo_globale()

                act_unita = menu_ref.addAction("🔗 Stringa Unita (es: A1; B2:C3)")
                act_unita.triggered.connect(lambda: _incolla_con_shift("unita"))

                act_a_capo = menu_ref.addAction("📄 Divise e a Capo")
                act_a_capo.triggered.connect(lambda: _incolla_con_shift("a_capo"))

                menu_ref.addSeparator()
                act_info = menu_ref.addAction("💡 Tieni premuto Shift al clic per ordinare")
                act_info.setEnabled(False)
            else:
                menu.addAction("📋 Incolla Riferimento\tCtrl+V", lambda: (incolla_da_appunti(self), self._aggiorna_ricalcolo_globale()))
            
            menu.addSeparator()

        # 3. Gestione Note
        if ha_nota:
            menu.addAction("✏️ Modifica nota", lambda: self._apri_editor_nota(item_corrente))
            menu.addAction("🗑️ Elimina nota", lambda: self._elimina_nota(item_corrente))
        else:
            menu.addAction("📝 Inserisci nota", lambda: self._apri_editor_nota(item_corrente))

        menu.exec(event.globalPos())


    