from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QTableWidget, 
    QTableWidgetItem, QHeaderView, QPushButton
)


class DialogComandiRapidi(QDialog):
    """Popup elegante che mostra la lista delle scorciatoie da tastiera."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Comandi Rapidi (Shortcuts)")
        self.resize(450, 300)

        layout = QVBoxLayout(self)

        lbl_info = QLabel("<b>Lista delle scorciatoie da tastiera disponibili:</b>")
        layout.addWidget(lbl_info)

        tabella_comandi = QTableWidget(6, 2)
        tabella_comandi.setHorizontalHeaderLabels(["Scorciatoia", "Azione"])
        tabella_comandi.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        tabella_comandi.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        tabella_comandi.setSelectionMode(QTableWidget.SelectionMode.NoSelection)

        lista_shortcuts = [
            ("Ctrl + C", "Copia celle selezionate"),
            ("Ctrl + V", "Incolla dati dagli appunti"),
            ("Canc / Backspace", "Cancella contenuto celle selezionate"),
            ("Ctrl + Z", "Annulla ultima azione (Undo)"),
            ("Ctrl + Y / Ctrl+Shift+Z", "Ripristina azione (Redo)"),
            ("Ctrl + S", "Salva progetto PADAS"),
        ]

        for r, (sc, desc) in enumerate(lista_shortcuts):
            item_sc = QTableWidgetItem(sc)
            item_desc = QTableWidgetItem(desc)
            tabella_comandi.setItem(r, 0, item_sc)
            tabella_comandi.setItem(r, 1, item_desc)

        layout.addWidget(tabella_comandi)

        btn_chiudi = QPushButton("Chiudi")
        btn_chiudi.clicked.connect(self.accept)
        layout.addWidget(btn_chiudi)


def mostra_comandi_rapidi(parent):
    dlg = DialogComandiRapidi(parent)
    dlg.exec()

