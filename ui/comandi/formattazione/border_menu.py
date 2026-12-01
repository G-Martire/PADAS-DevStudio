from PyQt6.QtWidgets import (
    QMenu, QWidgetAction, QWidget, QVBoxLayout, QGridLayout, 
    QPushButton, QFrame, QHBoxLayout, QLabel, QComboBox
)
from PyQt6.QtCore import Qt
from .color_picker import SelettoreColoreSheets
from . import constants


class SelettoreBordiMenu(QMenu):
    """Menu a tendina per l'applicazione dei bordi con memoria dello stato e selettore colore."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.tipo_bordo = None
        self.colore = constants.ULTIMO_COLORE_BORDO
        self.stile_linea = Qt.PenStyle.SolidLine
        self.spessore = 1

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        grid_layout = QGridLayout()
        grid_layout.setSpacing(4)

        pulsanti_bordi = [
            ("田", "Tutti i bordi", "all"),
            ("🔲", "Bordo Esterno", "outer"),
            ("➕", "Bordi Interni", "inner"),
            ("▔", "Bordo Sopra", "top"),
            (" ", "Bordo Sotto", "bottom"),
            ("▏", "Bordo Sinistro", "left"),
            ("▕", "Bordo Destro", "right"),
            ("🚫", "Rimuovi Bordi", "none"),
        ]

        row, col = 0, 0
        for icona, tooltip, tipo in pulsanti_bordi:
            btn = QPushButton(icona)
            btn.setToolTip(tooltip)
            btn.setFixedSize(28, 28)
            btn.setStyleSheet("""
                QPushButton {
                    font-size: 13px; 
                    font-weight: bold;
                    border: 1px solid #cbd5e1;
                    border-radius: 3px;
                    background-color: #f8fafc;
                }
                QPushButton:hover {
                    background-color: #e2e8f0;
                }
            """)
            btn.clicked.connect(lambda ch, t=tipo: self._conferma_tipo(t))
            grid_layout.addWidget(btn, row, col)
            col += 1
            if col > 3:
                col = 0
                row += 1

        layout.addLayout(grid_layout)

        linea = QFrame()
        linea.setFrameShape(QFrame.Shape.HLine)
        linea.setStyleSheet("color: #cbd5e1;")
        layout.addWidget(linea)

        layout_opzioni = QHBoxLayout()

        self.btn_colore_bordo = QPushButton("🎨")
        self.btn_colore_bordo.setToolTip("Colore Bordo")
        self.btn_colore_bordo.setFixedSize(26, 26)
        self.btn_colore_bordo.setStyleSheet(f"background-color: {self.colore.name()}; border: 1px solid #94a3b8; border-radius: 3px;")
        self.btn_colore_bordo.clicked.connect(self._scegli_colore_bordo)

        lbl_stile = QLabel("Stile:")
        lbl_stile.setStyleSheet("font-size: 12px; color: #334155;")

        self.combo_stile = QComboBox()
        self.combo_stile.addItems(["Sottile", "Medio", "Spesso", "Tratteggiato"])
        self.combo_stile.setCurrentText(constants.ULTIMO_STILE_BORDO)
        self.combo_stile.setStyleSheet("font-size: 11px; padding: 2px;")

        layout_opzioni.addWidget(self.btn_colore_bordo)
        layout_opzioni.addWidget(lbl_stile)
        layout_opzioni.addWidget(self.combo_stile)

        layout.addLayout(layout_opzioni)

        action_widget = QWidgetAction(self)
        action_widget.setDefaultWidget(container)
        self.addAction(action_widget)

    def _scegli_colore_bordo(self):
        dialog = SelettoreColoreSheets(self)
        if dialog.exec() and dialog.colore_selezionato:
            self.colore = dialog.colore_selezionato
            constants.ULTIMO_COLORE_BORDO = self.colore
            self.btn_colore_bordo.setStyleSheet(f"background-color: {self.colore.name()}; border: 1px solid #94a3b8; border-radius: 3px;")

    def _conferma_tipo(self, tipo):
        self.tipo_bordo = tipo
        scelta = self.combo_stile.currentText()
        constants.ULTIMO_STILE_BORDO = scelta

        if scelta == "Sottile":
            self.spessore = 1
            self.stile_linea = Qt.PenStyle.SolidLine
        elif scelta == "Medio":
            self.spessore = 2
            self.stile_linea = Qt.PenStyle.SolidLine
        elif scelta == "Spesso":
            self.spessore = 3
            self.stile_linea = Qt.PenStyle.SolidLine
        elif scelta == "Tratteggiato":
            self.spessore = 1
            self.stile_linea = Qt.PenStyle.DashLine

        self.close()

