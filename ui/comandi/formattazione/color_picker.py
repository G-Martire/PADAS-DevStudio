from PyQt6.QtWidgets import QDialog, QVBoxLayout, QPushButton, QGridLayout
from PyQt6.QtGui import QColor
from PyQt6.QtCore import Qt
from .constants import PALETTE_SHEETS


class SelettoreColoreSheets(QDialog):
    """Dialog popup per la selezione cromatica del testo e dello sfondo."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Colore Sfondo")
        self.setWindowFlags(Qt.WindowType.Popup)
        self.colore_selezionato = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        btn_reset = QPushButton("🚫 Reimposta")
        btn_reset.setStyleSheet("padding: 4px; text-align: left;")
        btn_reset.clicked.connect(lambda: self._conferma_colore(QColor("transparent")))
        layout.addWidget(btn_reset)

        grid_layout = QGridLayout()
        grid_layout.setSpacing(3)

        for r_idx, riga in enumerate(PALETTE_SHEETS):
            for c_idx, hex_code in enumerate(riga):
                btn = QPushButton()
                btn.setFixedSize(18, 18)
                btn.setStyleSheet(f"background-color: {hex_code}; border: 1px solid #ccc; border-radius: 2px;")
                btn.clicked.connect(lambda ch, color=hex_code: self._conferma_colore(QColor(color)))
                grid_layout.addWidget(btn, r_idx, c_idx)

        layout.addLayout(grid_layout)

    def _conferma_colore(self, color):
        self.colore_selezionato = color
        self.accept()

