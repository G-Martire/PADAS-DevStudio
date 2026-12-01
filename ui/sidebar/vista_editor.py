from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QComboBox, QPushButton, QLineEdit, QStackedWidget, QColorDialog
)
from PyQt6.QtGui import QColor
from PyQt6.QtCore import Qt
from applicazioni.tabelle.ui.comandi.condizionale import (
    RegolaCondizionale, normalizza_intervalli, CambiaRegoleCondizionaliCommand
)
from .selection_helpers import seleziona_intervallo_grafico


class VistaEditorRegola(QWidget):
    """Componente visivo per la creazione e la modifica di una regola condizionale."""
    def __init__(self, sidebar, parent=None):
        super().__init__(parent)
        self.sidebar = sidebar
        self.cur_bg = "#d1fae5"
        self.cur_fg = "#065f46"
        self.cur_bold = False
        self.cur_italic = False
        self.cur_strike = False
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        layout.addWidget(QLabel("<b>Applica all'intervallo</b>"))
        self.txt_intervallo = QLineEdit("A1")
        self.txt_intervallo.setToolTip("Es. A1:C10; Z5 (Premi Tab per confermare)")
        self.txt_intervallo.editingFinished.connect(self._applica_intervallo_a_griglia)
        layout.addWidget(self.txt_intervallo)

        layout.addSpacing(4)
        layout.addWidget(QLabel("<b>Regole di formattazione</b>"))
        self.combo_condizione = QComboBox()
        self.combo_condizione.addItems([
            "La cella non è vuota", "La cella è vuota", "Testo contiene",
            "Testo è esattamente", "Maggiore di", "Minore di"
        ])
        self.combo_condizione.currentIndexChanged.connect(self._gestisci_visibilita_valore)
        layout.addWidget(self.combo_condizione)

        self.stack_input_valore = QStackedWidget()
        self.stack_input_valore.setFixedHeight(30)
        self.txt_valore = QLineEdit()
        self.txt_valore.setPlaceholderText("Valore o testo...")
        self.stack_input_valore.addWidget(self.txt_valore)
        self.stack_input_valore.addWidget(QWidget())
        layout.addWidget(self.stack_input_valore)

        layout.addSpacing(4)
        layout.addWidget(QLabel("<b>Stile di formattazione</b>"))
        self.lbl_anteprima = QLabel("Testo di esempio")
        self.lbl_anteprima.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_anteprima.setFixedHeight(30)
        self._aggiorna_anteprima()
        layout.addWidget(self.lbl_anteprima)

        layout_tools = QHBoxLayout()
        layout_tools.setSpacing(3)
        self.btn_bold = QPushButton("B")
        self.btn_bold.setCheckable(True)
        self.btn_bold.setStyleSheet("font-weight: bold; width: 26px;")
        self.btn_bold.clicked.connect(self._toggle_bold)

        self.btn_italic = QPushButton("I")
        self.btn_italic.setCheckable(True)
        self.btn_italic.setStyleSheet("font-style: italic; width: 26px;")
        self.btn_italic.clicked.connect(self._toggle_italic)

        self.btn_strike = QPushButton("S")
        self.btn_strike.setCheckable(True)
        self.btn_strike.setStyleSheet("text-decoration: line-through; width: 26px;")
        self.btn_strike.clicked.connect(self._toggle_strike)

        self.btn_fg = QPushButton("A")
        self.btn_fg.setToolTip("Colore Testo")
        self.btn_fg.setStyleSheet("font-weight: bold; width: 26px;")
        self.btn_fg.clicked.connect(self._scegli_colore_testo)

        self.btn_bg = QPushButton("🎨")
        self.btn_bg.setToolTip("Colore Sfondo")
        self.btn_bg.setStyleSheet("width: 26px;")
        self.btn_bg.clicked.connect(self._scegli_colore_sfondo)

        for w in (self.btn_bold, self.btn_italic, self.btn_strike, self.btn_fg, self.btn_bg):
            layout_tools.addWidget(w)
        layout_tools.addStretch()
        layout.addLayout(layout_tools)

        layout.addSpacing(6)
        layout_azioni = QHBoxLayout()
        btn_annulla = QPushButton("Annulla")
        btn_annulla.clicked.connect(self.sidebar._mostra_vista_lista)

        btn_fine = QPushButton("Fine")
        btn_fine.setStyleSheet("background-color: #0f766e; color: white; font-weight: bold; padding: 4px;")
        btn_fine.clicked.connect(self._applica_e_salva_regola)

        layout_azioni.addWidget(btn_annulla)
        layout_azioni.addWidget(btn_fine)
        layout.addLayout(layout_azioni)
        layout.addStretch()
        self._gestisci_visibilita_valore()

    def carica_nuova_regola(self):
        """Resetta l'editor per una nuova regola."""
        self.txt_valore.clear()
        self.cur_bg, self.cur_fg = "#d1fae5", "#065f46"
        self.cur_bold = self.cur_italic = self.cur_strike = False
        for b in (self.btn_bold, self.btn_italic, self.btn_strike):
            b.setChecked(False)
        self.combo_condizione.setCurrentIndex(0)
        self.sidebar.aggiorna_intervallo_da_selezione()
        self._aggiorna_anteprima()

    def carica_regola_esistente(self, reg):
        """Carica nell'editor i dettagli della regola passata."""
        self.txt_intervallo.setText(reg.intervallo_str)
        self.txt_valore.setText(reg.valore or "")
        self.cur_bg, self.cur_fg = reg.bg_hex or "#d1fae5", reg.fg_hex or "#065f46"
        self.cur_bold, self.cur_italic, self.cur_strike = reg.bold, reg.italic, reg.strike

        self.btn_bold.setChecked(reg.bold)
        self.btn_italic.setChecked(reg.italic)
        self.btn_strike.setChecked(reg.strike)

        cond_reverse_map = {
            "non_vuota": "La cella non è vuota", "vuota": "La cella è vuota",
            "uguale": "Testo è esattamente", "contiene": "Testo contiene",
            "maggiore": "Maggiore di", "minore": "Minore di"
        }
        self.combo_condizione.setCurrentText(cond_reverse_map.get(reg.condizione, "La cella non è vuota"))
        self._aggiorna_anteprima()

    def _applica_intervallo_a_griglia(self):
        testo_pulito = normalizza_intervalli(self.txt_intervallo.text())
        self.txt_intervallo.blockSignals(True)
        self.txt_intervallo.setText(testo_pulito)
        self.txt_intervallo.blockSignals(False)
        seleziona_intervallo_grafico(self.sidebar.grid, testo_pulito)

    def _gestisci_visibilita_valore(self):
        txt = self.combo_condizione.currentText()
        self.stack_input_valore.setCurrentIndex(1 if txt in ("La cella non è vuota", "La cella è vuota") else 0)

    def _toggle_bold(self):
        self.cur_bold = self.btn_bold.isChecked()
        self._aggiorna_anteprima()

    def _toggle_italic(self):
        self.cur_italic = self.btn_italic.isChecked()
        self._aggiorna_anteprima()

    def _toggle_strike(self):
        self.cur_strike = self.btn_strike.isChecked()
        self._aggiorna_anteprima()

    def _scegli_colore_testo(self):
        col = QColorDialog.getColor(QColor(self.cur_fg), self)
        if col.isValid():
            self.cur_fg = col.name()
            self._aggiorna_anteprima()

    def _scegli_colore_sfondo(self):
        col = QColorDialog.getColor(QColor(self.cur_bg), self)
        if col.isValid():
            self.cur_bg = col.name()
            self._aggiorna_anteprima()

    def _aggiorna_anteprima(self):
        style = f"background-color: {self.cur_bg}; color: {self.cur_fg}; border: 1px solid #cbd5e1; border-radius: 4px;"
        if self.cur_bold: style += " font-weight: bold;"
        if self.cur_italic: style += " font-style: italic;"
        if self.cur_strike: style += " text-decoration: line-through;"
        self.lbl_anteprima.setStyleSheet(style)

    def _applica_e_salva_regola(self):
        cond_map = {
            "La cella non è vuota": "non_vuota", "La cella è vuota": "vuota",
            "Testo è esattamente": "uguale", "Testo contiene": "contiene",
            "Maggiore di": "maggiore", "Minore di": "minore"
        }
        regola = RegolaCondizionale(
            intervallo_str=self.txt_intervallo.text(),
            condizione=cond_map.get(self.combo_condizione.currentText(), "non_vuota"),
            valore=self.txt_valore.text(),
            bg_hex=self.cur_bg, fg_hex=self.cur_fg,
            bold=self.cur_bold, italic=self.cur_italic, strike=self.cur_strike
        )
        vecchie = list(getattr(self.sidebar.grid, "lista_regole_condizionali", []))
        nuove = list(vecchie)
        idx = self.sidebar.index_regola_in_modifica

        if idx is not None and idx < len(nuove):
            nuove[idx] = regola
        else:
            nuove.append(regola)

        cmd = CambiaRegoleCondizionaliCommand(self.sidebar.grid, vecchie, nuove)
        self.sidebar.grid.undo_stack.push(cmd)
        self.sidebar._mostra_vista_lista()

