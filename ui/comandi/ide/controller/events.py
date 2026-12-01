import re
from PyQt6.QtCore import Qt, QEvent
from PyQt6.QtGui import QTextCursor


class IDEEventsMixin:
    """Mixin per la gestione degli eventi tastiera, scorciatoie, multiselezione e popup di ausilio."""

    def _inverta_multisel_shortcut(self):
        """Inverte lo stato tramite la scorciatoia tastiera Alt+M."""
        self.btn_multisel.toggle()
        self.toggle_multiselezione()

    def _inverta_autoclose_shortcut(self):
        """Inverte lo stato dell'auto-chiusura tramite la scorciatoia tastiera Alt+A."""
        self.btn_autoclose.toggle()
        self.toggle_auto_close()

    def toggle_multiselezione(self):
        """Attiva o disattiva la multiselezione posizionando il menu fluttuante sotto il pulsante."""
        attivo = self.btn_multisel.isChecked()
        self.grid_widget._ide_multisel_globale = attivo

        if attivo:
            pos_global = self.btn_multisel.mapToGlobal(self.btn_multisel.rect().bottomLeft())
            self.popup_menu_separatori.move(pos_global.x(), pos_global.y() + 2)
            self.popup_menu_separatori.show()
        else:
            self.popup_menu_separatori.hide()

    def _imposta_separatore_bottone(self, simbolo):
        """Seleziona uno dei simboli predefiniti garantendo l'esclusività."""
        self.input_sep_custom.clear()
        self._separatore_corrente = "\n" if simbolo == "enter" else simbolo

    def _imposta_separatore_custom(self, testo):
        """Se il campo custom contiene del testo, deseleziona l'esclusività dei bottoni."""
        if testo:
            btn_attivo = self._group_separatori.checkedButton()
            if btn_attivo:
                self._group_separatori.setExclusive(False)
                btn_attivo.setChecked(False)
                self._group_separatori.setExclusive(True)
            self._separatore_corrente = testo
        else:
            buttons = self._group_separatori.buttons()
            if buttons:
                buttons[0].setChecked(True)
                self._separatore_corrente = "+"

    def toggle_auto_scroll(self):
        self.grid_widget._ide_auto_scroll_globale = self.btn_autoscroll.isChecked()

    def toggle_auto_close(self):
        """Attiva o disattiva l'auto-chiusura automatica di parentesi e virgolette."""
        self.auto_close_attivo = self.btn_autoclose.isChecked()
        self.grid_widget._ide_autoclose_globale = self.auto_close_attivo

    def toggle_overlay(self):
        """Attiva o disattiva la visibilità del badge del risultato finale (Alt+V)."""
        self.mostra_overlay = not self.mostra_overlay
        self.grid_widget._ide_mostra_badge_globale = self.mostra_overlay
        self.btn_overlay.setChecked(self.mostra_overlay)
        
        if hasattr(self, "badge_risultato") and self.badge_risultato:
            if self.mostra_overlay:
                self.badge_risultato.show()
            else:
                self.badge_risultato.hide()

    def changeEvent(self, event):
        """Nasconde automaticamente i popup fluttuanti se la finestra perde il focus."""
        if event.type() == QEvent.Type.ActivationChange:
            if not self.isActiveWindow():
                if hasattr(self, "completer_popup") and self.completer_popup:
                    self.completer_popup.hide()
                    if hasattr(self.completer_popup, "badge"):
                        self.completer_popup.badge.hide()
                if hasattr(self, "signature_hint") and self.signature_hint:
                    self.signature_hint.hide()
        super().changeEvent(event)

    def eventFilter(self, obj, event):
        if obj == self.editor and event.type() == QEvent.Type.KeyPress:
            key = event.key()

            # Scorciatoia Alt + M per attivare/disattivare la Multiselezione
            if bool(event.modifiers() & Qt.KeyboardModifier.AltModifier) and key == Qt.Key.Key_M:
                self._inverta_multisel_shortcut()
                return True

            # Scorciatoia Alt + A per attivare/disattivare l'Auto-Chiusura Parentesi
            if bool(event.modifiers() & Qt.KeyboardModifier.AltModifier) and key == Qt.Key.Key_A:
                self._inverta_autoclose_shortcut()
                return True

            # Scorciatoia Ctrl + D per attivare/disattivare PERMANENTEMENTE il suggeritore
            if event.modifiers() == Qt.KeyboardModifier.ControlModifier and key == Qt.Key.Key_D:
                self.completer_popup.toggle_abilitazione(permanente=True)
                return True

            # 1. Se il popup delle funzioni è visibile (Secondo Cursore Virtuale)
            if self.completer_popup.isVisible():
                if key in (Qt.Key.Key_Down, Qt.Key.Key_Up):
                    delta = 1 if key == Qt.Key.Key_Down else -1
                    self.completer_popup.sposta_selezione(delta)
                    return True

                elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Tab):
                    testo_fn = self.completer_popup.conferma_selezione()
                    if testo_fn:
                        self._inserisci_funzione_completata(testo_fn)
                    return True

                elif key == Qt.Key.Key_Escape:
                    # ESC disattiva TEMPORANEAMENTE il completer
                    self.completer_popup.toggle_abilitazione(forza_stato=False, permanente=False)
                    return True

            # 2. Se il mini-riquadro degli argomenti è visibile
            if self.signature_hint.isVisible() and key == Qt.Key.Key_Escape:
                self.signature_hint.hide()
                return True

        return False

    def _inserisci_funzione_completata(self, nome_funzione: str):
        """Sostituisce il prefisso digitato con il nome completo della funzione + '('."""
        cursor = self.editor.textCursor()
        pos = cursor.position()
        testo = self.editor.toPlainText()[:pos]

        match = re.search(r'([A-Za-zÀ-ù\.]+)$', testo)
        if match:
            len_prefisso = len(match.group(1))
            cursor.setPosition(pos - len_prefisso)
            cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor, len_prefisso)
            cursor.removeSelectedText()

        testo_inserito = f"{nome_funzione}("
        cursor.insertText(testo_inserito)
        self.editor.setTextCursor(cursor)

        self.completer_popup.hide()
        self._aggiorna_posizioni_popup_suggerimenti()

    def _aggiorna_posizioni_popup_suggerimenti(self):
        """Posiziona il popup sotto il cursore oppure ancora il badge [?] all'editor."""
        if not hasattr(self, "completer_popup") or not hasattr(self, "signature_hint"):
            return

        if getattr(self.grid_widget, "_mouse_premutosulla_griglia", False):
            return

        testo = self.editor.toPlainText()
        cursor = self.editor.textCursor()
        pos_cursore = cursor.position()
        lingua = getattr(self.grid_widget, "lingua_utente", "it")

        rect_cursor = self.editor.cursorRect(cursor)
        pos_global = self.editor.mapToGlobal(rect_cursor.bottomLeft())

        ha_risultati = self.completer_popup.aggiorna_suggerimenti_contestuale(
            testo=testo, 
            pos_cursore=pos_cursore, 
            lingua=lingua
        )

        if ha_risultati:
            self.completer_popup.move(pos_global.x(), pos_global.y() + 4)
            self.signature_hint.hide()
        else:
            if hasattr(self.completer_popup, "badge") and self.completer_popup.badge.isVisible():
                pos_editor_top_left = self.editor.mapToGlobal(self.editor.rect().topLeft())
                if pos_editor_top_left.x() > 0 and pos_editor_top_left.y() > 0:
                    self.completer_popup.badge.move(pos_editor_top_left.x() - 24, pos_editor_top_left.y() + 2)

            testo_prima = testo[:pos_cursore]
            self._verifica_e_mostra_signature_hint(testo_prima, pos_global)

    def _verifica_e_mostra_signature_hint(self, testo_prima: str, pos_global):
        """Helper interno per mostrare la firma dei parametri se il completer non è attivo."""
        match_arg = re.search(r'([A-Za-zÀ-ù\.]+)\(([^()]*)$', testo_prima)
        if match_arg:
            nome_fn = match_arg.group(1)
            argomenti_digitati = match_arg.group(2)
            num_parametro = argomenti_digitati.count(";") + argomenti_digitati.count(",")
            self.signature_hint.move(pos_global.x(), pos_global.y() + 4)
            self.signature_hint.mostra_helper(nome_fn, indice_parametro=num_parametro)
        else:
            self.signature_hint.hide()

