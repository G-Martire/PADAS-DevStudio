import re
from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QTextCursor, QKeySequence, QShortcut
from PyQt6.QtCore import Qt

from applicazioni.tabelle.ui.comandi.ide.builder import IDEUIBuilder
from applicazioni.tabelle.ui.comandi.ide.completer import FunctionCompleterPopup, FunctionSignatureHint
from applicazioni.tabelle.ui.grid.toolbar import converti_range_in_testo
from applicazioni.tabelle.engine.parser import coord_in_indici

from applicazioni.tabelle.ui.comandi.ide.controller.positioning import IDEPositioningMixin
from applicazioni.tabelle.ui.comandi.ide.controller.evaluation import IDEEvaluationMixin
from applicazioni.tabelle.ui.comandi.ide.controller.events import IDEEventsMixin


class PopupFormuleIDEWidget(QWidget, IDEPositioningMixin, IDEEvaluationMixin, IDEEventsMixin):
    """Controller principale dell'IDE: coordina l'interfaccia, i mixin di calcolo/eventi e l'interazione con la griglia."""
    def __init__(self, item, grid_widget, parent=None):
        super().__init__(parent or grid_widget.window())
        self.item = item
        self.grid_widget = grid_widget
        
        # Disattiva SIA la barra strumenti della griglia SIA la menu bar in alto della finestra principale
        self._gestisci_stato_menu(attivo=False)

        # Testo iniziale letto dai metadati
        self.testo_iniziale_cella = ""
        if self.item:
            sorgente = self.item.data(112) or self.item.data(102)
            self.testo_iniziale_cella = sorgente if sorgente else self.item.text()

        # Inizializzazione stati di memoria sulla griglia principale
        if not hasattr(self.grid_widget, "_ide_auto_scroll_globale"):
            self.grid_widget._ide_auto_scroll_globale = True
        if not hasattr(self.grid_widget, "_ide_mostra_badge_globale"):
            self.grid_widget._ide_mostra_badge_globale = True
        if not hasattr(self.grid_widget, "_ide_multisel_globale"):
            self.grid_widget._ide_multisel_globale = False
        if not hasattr(self.grid_widget, "_ide_autoclose_globale"):
            self.grid_widget._ide_autoclose_globale = True
        if not hasattr(self.grid_widget, "_ide_modalita_dev_globale"):
            self.grid_widget._ide_modalita_dev_globale = False

        self.auto_close_attivo = self.grid_widget._ide_autoclose_globale
        self.modalita_dev_attiva = self.grid_widget._ide_modalita_dev_globale

        self.setWindowFlags(Qt.WindowType.SubWindow | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        self._dim_larghezza_standard = 460
        self._dim_altezza_standard = 180

        # Delegata la costruzione dell'interfaccia a IDEUIBuilder
        IDEUIBuilder.costruisci_interfaccia(self)

        self._carica_dati()
        self.posiziona_ancorato()

        self.shortcut_reset = QShortcut(QKeySequence("Ctrl+R"), self)
        self.shortcut_reset.activated.connect(self.ripristina_dimensioni_standard)

        self.shortcut_autoscroll = QShortcut(QKeySequence("Ctrl+K"), self)
        self.shortcut_autoscroll.activated.connect(self.toggle_auto_scroll)

        # Memoria per la gestione della selezione e sostituzione dinamica da mouse
        self._pos_inserimento_ref = None
        self._lunghezza_ultimo_ref = 0

        # Inizializzazione Completer e Signature Hint
        self.completer_popup = FunctionCompleterPopup(self)
        self.signature_hint = FunctionSignatureHint(self)

        self.completer_popup.funzione_selezionata.connect(self._inserisci_funzione_completata)

        # Event Filter per l'editor di testo
        self.editor.installEventFilter(self)

        # Se il completer era disattivato, mostra subito il badge ancorato
        if not self.completer_popup.abilitato:
            from PyQt6.QtCore import QTimer
            self.completer_popup.badge.show()
            QTimer.singleShot(0, self._aggiorna_posizioni_popup_suggerimenti)

    def toggle_modalita_dev(self):
        """Inverte la modalità tra Foglio (Invio=Salva, Shift+Invio=A capo) e Dev (Invio=A capo, Shift+Invio=Salva)."""
        self.modalita_dev_attiva = not self.modalita_dev_attiva
        self.grid_widget._ide_modalita_dev_globale = self.modalita_dev_attiva
        if hasattr(self, "btn_mode_dev"):
            self.btn_mode_dev.setChecked(self.modalita_dev_attiva)

    def _gestisci_stato_menu(self, attivo: bool):
        """Abilita o disabilita sia la barra menu principale della finestra che la toolbar interna."""
        # 1. Toolbar della griglia
        if hasattr(self.grid_widget, "barra_menu") and self.grid_widget.barra_menu:
            self.grid_widget.barra_menu.setEnabled(attivo)

        # 2. QMenuBar principale in alto alla finestra
        finestra_principale = self.grid_widget.window()
        if finestra_principale and hasattr(finestra_principale, "menuBar"):
            menu_bar = finestra_principale.menuBar()
            if menu_bar:
                menu_bar.setEnabled(attivo)

    def _carica_dati(self):
        sorgente = None
        if self.item:
            sorgente = self.item.data(112) or self.item.data(102)
        testo = sorgente if sorgente else (self.item.text() if self.item else "=")
        if not testo.startswith("="):
            testo = f"={testo}"
        self.editor.setPlainText(testo)
        self.editor.moveCursor(QTextCursor.MoveOperation.End)

    def salva_e_chiudi(self):
        """Applica la formula alla griglia (completando le ')' mancanti), nasconde/distrugge l'IDE e sposta la selezione SOTTO."""
        self._pulisci_evidenziazioni_precedenti()
        testo_finale = self.editor.toPlainText().strip()
        
        # Auto-completamento parentesi ')' mancanti prima del salvataggio reale
        open_p = testo_finale.count('(')
        close_p = testo_finale.count(')')
        if open_p > close_p:
            testo_finale += ")" * (open_p - close_p)

        if self.item:
            self.grid_widget._valore_precedente = self.item.text()
            self.item.setText(testo_finale)
        
        if hasattr(self, "badge_risultato") and self.badge_risultato:
            self.badge_risultato.hide()
            self.badge_risultato.close()

        if hasattr(self, "popup_menu_separatori") and self.popup_menu_separatori:
            self.popup_menu_separatori.close()

        self._gestisci_stato_menu(attivo=True)
        self.hide()
        self.grid_widget.popup_ide_attivo = None

        if self.item:
            r_attuale = self.item.row()
            c_attuale = self.item.column()
            r_sotto = r_attuale + 1 if r_attuale < self.grid_widget.rowCount() - 1 else r_attuale
            
            self.grid_widget.setCurrentCell(r_sotto, c_attuale)
            item_sotto = self.grid_widget.item(r_sotto, c_attuale)
            if item_sotto:
                self.grid_widget.scrollToItem(item_sotto, self.grid_widget.ScrollHint.EnsureVisible)

        self.grid_widget.setFocus()
        self.close()
        self.deleteLater()

    def chiudi_senza_salvare(self):
        """Annulla la sessione: nasconde/distrugge l'IDE mantenendo la selezione sulla cella originale."""
        self._pulisci_evidenziazioni_precedenti()

        if hasattr(self, "badge_risultato") and self.badge_risultato:
            self.badge_risultato.hide()
            self.badge_risultato.close()

        if hasattr(self, "popup_menu_separatori") and self.popup_menu_separatori:
            self.popup_menu_separatori.close()

        self._gestisci_stato_menu(attivo=True)
        self.hide()
        self.grid_widget.popup_ide_attivo = None

        if self.item:
            r_attuale = self.item.row()
            c_attuale = self.item.column()
            self.grid_widget.setCurrentCell(r_attuale, c_attuale)

        self.grid_widget.setFocus()
        self.close()
        self.deleteLater()

    def closeEvent(self, event):
        self._pulisci_evidenziazioni_precedenti()
        if hasattr(self, "badge_risultato") and self.badge_risultato:
            self.badge_risultato.close()
        if hasattr(self, "popup_menu_separatori") and self.popup_menu_separatori:
            self.popup_menu_separatori.close()
        self._gestisci_stato_menu(attivo=True)
        super().closeEvent(event)

    def aggiorna_riferimento_selezionato(self, testo_ref, inizio_nuovo_blocco=True, con_shift=False):
        """Gestisce l'inserimento, sostituzione o estensione con SHIFT delle coordinate nell'editor."""
        cursor = self.editor.textCursor()

        if inizio_nuovo_blocco:
            pos_corrente = cursor.position()
            testo_completo = self.editor.toPlainText()
            testo_prima = testo_completo[:pos_corrente]

            # CASO 1: GESTIONE SHIFT (Estensione Range)
            if con_shift:
                match = re.search(r'([A-Za-z]+\d+)(?::([A-Za-z]+\d+))?$', testo_prima)
                if match:
                    coord_start = match.group(1)
                    coord_end_vecchia = match.group(2)
                    len_token = len(match.group(0))

                    if coord_start.upper() == testo_ref.upper() and not coord_end_vecchia:
                        self._pos_inserimento_ref = None
                        self._lunghezza_ultimo_ref = 0
                        return

                    r1, c1 = coord_in_indici(coord_start)
                    r2, c2 = coord_in_indici(testo_ref)
                    nuovo_range_str = converti_range_in_testo(r1, c1, r2, c2)

                    cursor.setPosition(pos_corrente - len_token)
                    cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor, len_token)
                    cursor.removeSelectedText()

                    self._pos_inserimento_ref = cursor.position()
                    self._lunghezza_ultimo_ref = 0
                    testo_ref = nuovo_range_str
                else:
                    con_shift = False

            # CASO 2: CLIC NORMALE (SENZA SHIFT)
            if not con_shift:
                modalita_attiva = self.btn_multisel.isChecked()

                if modalita_attiva:
                    sep = getattr(self, "_separatore_corrente", "+")
                    if testo_prima and not re.search(r'[\+\-\*\/\,\;\=\<\>\(\s\n]$', testo_prima):
                        cursor.insertText(sep)

                    self._pos_inserimento_ref = cursor.position()
                    self._lunghezza_ultimo_ref = 0

                else:
                    match = re.search(r'([A-Za-z]+\d+(?::[A-Za-z]+\d+)?)$', testo_prima)
                    if match:
                        stringa_da_sostituire = match.group(1)
                        len_vecchia = len(stringa_da_sostituire)
                        
                        cursor.setPosition(pos_corrente - len_vecchia)
                        cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor, len_vecchia)
                        cursor.removeSelectedText()

                    self._pos_inserimento_ref = cursor.position()
                    self._lunghezza_ultimo_ref = 0

        # Inserimento/aggiornamento del testo nel cursore dell'IDE
        if self._pos_inserimento_ref is not None:
            cursor.setPosition(self._pos_inserimento_ref)
            
            if self._lunghezza_ultimo_ref > 0:
                cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor, self._lunghezza_ultimo_ref)
                cursor.removeSelectedText()

            cursor.insertText(testo_ref)
            self._lunghezza_ultimo_ref = len(testo_ref)
            
            self.editor.setTextCursor(cursor)

        self._aggiorna_posizioni_popup_suggerimenti()

