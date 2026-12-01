from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QDialogButtonBox
)


class DialogRidimensiona(QDialog):
    """Dialog personalizzato per impostare la dimensione esatta con supporto a selezioni miste."""

    def __init__(self, parent, titolo, messaggio, valori, default_val=100, unita="px"):
        super().__init__(parent)
        self.setWindowTitle(titolo)
        self.setFixedWidth(310)
        self.valore_finale = None

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(14, 14, 14, 14)

        lbl_msg = QLabel(messaggio)
        lbl_msg.setStyleSheet("font-size: 12px; font-weight: bold; color: #1e293b;")
        layout.addWidget(lbl_msg)

        layout_input = QHBoxLayout()
        self.input_field = QLineEdit()
        self.input_field.setStyleSheet("QLineEdit { padding: 5px; border: 1px solid #cbd5e1; border-radius: 4px; font-size: 13px; } QLineEdit:focus { border: 1px solid #0284c7; }")

        valori_unici = set(valori)
        min_v, max_v = min(valori), max(valori)

        if len(valori_unici) == 1:
            self.input_field.setText(str(min_v))
            self.input_field.selectAll()
        else:
            self.input_field.setPlaceholderText(f"{default_val} {unita} (Standard)")

        layout_input.addWidget(self.input_field)

        lbl_info = QLabel(" ❓ ")
        lbl_info.setCursor(Qt.CursorShape.PointingHandCursor)
        info_txt = f"Valore attuale: {min_v} {unita}\nValore standard: {default_val} {unita}" if len(valori_unici) == 1 else f"Valori selezionati: min {min_v} {unita}, max {max_v} {unita}\nValore standard: {default_val} {unita}"
        lbl_info.setToolTip(info_txt)
        lbl_info.setStyleSheet("font-size: 13px; color: #64748b;")
        layout_input.addWidget(lbl_info)
        layout.addLayout(layout_input)

        sub_txt = f"Standard: {default_val} {unita}" + (f" | Attuale: {min_v}-{max_v} {unita}" if len(valori_unici) > 1 else "")
        lbl_sub = QLabel(sub_txt)
        lbl_sub.setStyleSheet("font-size: 11px; color: #64748b;")
        layout.addWidget(lbl_sub)

        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btn_box.accepted.connect(self._conferma)
        btn_box.rejected.connect(self.reject)
        layout.addWidget(btn_box)

    def _conferma(self):
        txt = self.input_field.text().strip()
        if txt.isdigit() and int(txt) > 0:
            self.valore_finale = int(txt)
            self.accept()

