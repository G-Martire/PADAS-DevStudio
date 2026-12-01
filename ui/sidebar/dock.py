from PyQt6.QtWidgets import (
    QDockWidget, QWidget, QVBoxLayout, QLabel, 
    QComboBox, QStackedWidget, QFrame
)
from PyQt6.QtCore import Qt
from .vista_lista import VistaListaRegole
from .vista_editor import VistaEditorRegola
from .selection_helpers import estrai_intervallo_da_selezione


class SidebarFormato(QDockWidget):
    """Dock widget principale per il pannello formato e la formattazione condizionale."""
    def __init__(self, grid, parent=None):
        super().__init__("Pannello Formato", parent)
        self.grid = grid
        self.grid.sidebar_ref = self
        
        if not hasattr(self.grid, "lista_regole_condizionali"):
            self.grid.lista_regole_condizionali = []

        self.index_regola_in_modifica = None
        self._setup_ui()

        self.grid.itemSelectionChanged.connect(self.aggiorna_intervallo_da_selezione)

    def _setup_ui(self):
        self.setAllowedAreas(Qt.DockWidgetArea.RightDockWidgetArea)
        self.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetClosable)
        self.setMaximumWidth(290)
        self.setMinimumWidth(270)

        container = QWidget()
        layout_main = QVBoxLayout(container)
        layout_main.setContentsMargins(8, 8, 8, 8)
        layout_main.setSpacing(6)

        lbl_tipo = QLabel("<b>Tipo di Formattazione:</b>")
        self.combo_tipo_formato = QComboBox()
        self.combo_tipo_formato.addItems([
            "Formattazione Condizionale",
            "Formato Numero / Dati (In arrivo)"
        ])
        self.combo_tipo_formato.currentIndexChanged.connect(self._cambia_vista_principale)

        layout_main.addWidget(lbl_tipo)
        layout_main.addWidget(self.combo_tipo_formato)

        linea = QFrame()
        linea.setFrameShape(QFrame.Shape.HLine)
        linea.setStyleSheet("color: #cbd5e1;")
        layout_main.addWidget(linea)

        self.stack_principale = QStackedWidget()
        self.stack_condizionale = QStackedWidget()

        self.vista_lista_regole = VistaListaRegole(sidebar=self)
        self.vista_editor_regola = VistaEditorRegola(sidebar=self)

        self.stack_condizionale.addWidget(self.vista_lista_regole)   # Index 0
        self.stack_condizionale.addWidget(self.vista_editor_regola) # Index 1

        self.stack_principale.addWidget(self.stack_condizionale)

        lbl_num = QLabel("<i>Formato Numero in arrivo...</i>")
        lbl_num.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.stack_principale.addWidget(lbl_num)

        layout_main.addWidget(self.stack_principale)
        self.setWidget(container)

    def _cambia_vista_principale(self, index):
        self.stack_principale.setCurrentIndex(index)

    def _mostra_vista_lista(self):
        self.aggiorna_lista_schede_visiva()
        self.stack_condizionale.setCurrentIndex(0)

    def _apri_editor_nuova_regola(self):
        self.index_regola_in_modifica = None
        self.vista_editor_regola.carica_nuova_regola()
        self.stack_condizionale.setCurrentIndex(1)

    def _apri_editor_modifica_regola(self, idx):
        regoles = getattr(self.grid, "lista_regole_condizionali", [])
        if idx >= len(regoles): 
            return
        
        self.index_regola_in_modifica = idx
        self.vista_editor_regola.carica_regola_esistente(regoles[idx])
        self.stack_condizionale.setCurrentIndex(1)

    def aggiorna_lista_schede_visiva(self):
        self.vista_lista_regole.aggiorna_lista_schede_visiva()

    def aggiorna_intervallo_da_selezione(self):
        txt_intervallo = estrai_intervallo_da_selezione(self.grid)
        if txt_intervallo:
            self.vista_editor_regola.txt_intervallo.blockSignals(True)
            self.vista_editor_regola.txt_intervallo.setText(txt_intervallo)
            self.vista_editor_regola.txt_intervallo.blockSignals(False)

