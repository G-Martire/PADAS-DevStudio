import textwrap
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QSize

from applicazioni.tabelle.ui.comandi.ide.completer.data import REGISTRO_FUNZIONI
from applicazioni.tabelle.ui.comandi.ide.completer.popup_view import CompleterViewUI
from applicazioni.tabelle.ui.comandi.ide.completer.popup_logic import CompleterLogic


class FunctionCompleterPopup(CompleterViewUI):
    """Popup fluttuante avanzato: coordina vista, logica contestuale e geometrie."""
    funzione_selezionata = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        # Collegamento segnali interfacce
        self.btn_close.clicked.connect(self._disattiva_da_tasto_x)
        self.btn_toggle.clicked.connect(self._toggle_modalita_layout)
        self.btn_lingua.clicked.connect(self._toggle_modalita_lingua)
        self.badge.clicked_signal.connect(self.attiva_suggeritore)

        self.list_widget.currentItemChanged.connect(self._on_item_changed)
        self.list_widget.itemClicked.connect(self._on_item_clicked)
        
        self._aggiorna_icona_toggle()
        self._aggiorna_etichetta_lingua()

    def _disattiva_da_tasto_x(self):
        self.toggle_abilitazione(forza_stato=False, permanente=True)

    def toggle_abilitazione(self, forza_stato: bool = None, permanente: bool = True):
        if forza_stato is not None:
            self.abilitato = forza_stato
        else:
            self.abilitato = not self.abilitato

        if permanente:
            self.settings.setValue("completer_enabled", self.abilitato)

        if not self.abilitato:
            self.hide()
            self.badge.show()
        else:
            self.badge.hide()

        if self.parent() and hasattr(self.parent(), "_aggiorna_posizioni_popup_suggerimenti"):
            QTimer.singleShot(0, self.parent()._aggiorna_posizioni_popup_suggerimenti)
    
    def attiva_suggeritore(self):
        self.toggle_abilitazione(forza_stato=True, permanente=True)
    
    def _toggle_modalita_layout(self):
        self.modalita_layout = "in_mezzo" if self.modalita_layout == "in_basso" else "in_basso"
        self.settings.setValue("completer_mode", self.modalita_layout)
        self._aggiorna_icona_toggle()
        
        item_corrente = self.list_widget.currentItem()
        if item_corrente:
            self._on_item_changed(item_corrente, None)

        QTimer.singleShot(0, self._ripristina_focus_genitore)

    def _toggle_modalita_lingua(self):
        if self.modalita_lingua == "it":
            self.modalita_lingua = "en"
        elif self.modalita_lingua == "en":
            self.modalita_lingua = "entrambe"
        else:
            self.modalita_lingua = "it"

        self.settings.setValue("completer_language", self.modalita_lingua)
        self._aggiorna_etichetta_lingua()

        if self.parent() and hasattr(self.parent(), "_aggiorna_posizioni_popup_suggerimenti"):
            self.parent()._aggiorna_posizioni_popup_suggerimenti()

        QTimer.singleShot(0, self._ripristina_focus_genitore)

    def _ripristina_focus_genitore(self):
        if self.parent():
            self.parent().setFocus()

    def _aggiorna_icona_toggle(self):
        if self.modalita_layout == "in_mezzo":
            self.btn_toggle.setText("↕")
            self.btn_toggle.setToolTip("Modalità: In mezzo (Google Sheets). Clicca per spostare in basso")
        else:
            self.btn_toggle.setText("⤓")
            self.btn_toggle.setToolTip("Modalità: In basso (Blocco fisso). Clicca per spostare sotto la riga")

    def _aggiorna_etichetta_lingua(self):
        if self.modalita_lingua == "it":
            self.btn_lingua.setText("IT")
            self.btn_lingua.setToolTip("Suggerimenti: Italiano. Clicca per Inglese")
        elif self.modalita_lingua == "en":
            self.btn_lingua.setText("EN")
            self.btn_lingua.setToolTip("Suggerimenti: Inglese. Clicca per Entrambe (IT+EN)")
        else:
            self.btn_lingua.setText("IT+EN")
            self.btn_lingua.setToolTip("Suggerimenti: Entrambe. Clicca per Italiano")

    def aggiorna_suggerimenti_contestuale(self, testo: str, pos_cursore: int, lingua: str = "it") -> bool:
        if not self.abilitato:
            self.hide()
            self.badge.show()
            return False

        prefisso, valido = CompleterLogic.verifica_eccezioni_e_token(testo, pos_cursore)

        if not valido or not prefisso:
            self.hide()
            self.badge.hide()
            return False

        CompleterLogic.popola_lista_suggerimenti(self.list_widget, prefisso, self.modalita_lingua)

        if self.list_widget.count() > 0:
            self.badge.hide()
            self.list_widget.setCurrentRow(0)
            self.show()
            self.raise_()
            return True
        else:
            self.hide()
            self.badge.hide()
            return False

    def _on_item_changed(self, current, previous):
        if previous:
            nome_prev = previous.data(Qt.ItemDataRole.UserRole) or previous.text().split("\n")[0]
            previous.setText(nome_prev)
            previous.setSizeHint(QSize(0, 20))

        if current:
            str_inserimento = current.data(Qt.ItemDataRole.UserRole) or current.text().split("\n")[0]
            
            info = REGISTRO_FUNZIONI.get(str_inserimento)
            if not info:
                for k, v in REGISTRO_FUNZIONI.items():
                    if v["en"] == str_inserimento:
                        info = v
                        break
            info = info or {}
            desc_testo = info.get("desc", "")

            if self.modalita_layout == "in_mezzo":
                self.desc_block.hide()
                righe_desc = textwrap.wrap(desc_testo, width=48)
                current.setText(f"{str_inserimento}\n" + "\n".join(righe_desc))
                current.setSizeHint(QSize(0, 12 + ((1 + len(righe_desc)) * 16)))
            else:
                current.setText(str_inserimento)
                current.setSizeHint(QSize(0, 20))
                self.lbl_desc.setText(desc_testo)
                self.desc_block.show()

            self._aggiorna_geometria_popup()

    def _aggiorna_geometria_popup(self):
        num_elem = self.list_widget.count()
        if num_elem == 0:
            self.hide()
            return

        h_menu = 28
        h_max = 500

        if self.modalita_layout == "in_mezzo":
            h_contenuto = sum(
                self.list_widget.item(i).sizeHint().height() or 24 
                for i in range(min(10, num_elem)) if self.list_widget.item(i)
            )
            h_tot = min(h_max, h_contenuto + h_menu + 16)
            self.list_widget.setFixedHeight(h_tot - h_menu - 8)
            self.setFixedHeight(h_tot)
        else:
            h_lista = min(10, num_elem) * 22
            h_desc = max(28, self.lbl_desc.sizeHint().height()) + 12
            h_tot = min(h_max, h_lista + h_desc + h_menu + 8)
            self.list_widget.setFixedHeight(h_lista)
            self.desc_block.setFixedHeight(h_desc)
            self.setFixedHeight(h_tot)

        self.setFixedWidth(360)

    def _on_item_clicked(self, item):
        if item:
            nome_pulito = item.data(Qt.ItemDataRole.UserRole) or item.text().split("\n")[0]
            self.funzione_selezionata.emit(nome_pulito)
            self.hide()

    def sposta_selezione(self, delta: int):
        riga = max(0, min(self.list_widget.count() - 1, self.list_widget.currentRow() + delta))
        self.list_widget.setCurrentRow(riga)

    def conferma_selezione(self) -> str:
        item = self.list_widget.currentItem()
        if item:
            nome_pulito = item.data(Qt.ItemDataRole.UserRole) or item.text().split("\n")[0]
            self.hide()
            return nome_pulito
        return ""

