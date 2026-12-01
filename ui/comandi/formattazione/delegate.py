from PyQt6.QtWidgets import QStyledItemDelegate, QAbstractItemDelegate, QTableWidgetItem, QLineEdit
from PyQt6.QtCore import Qt, QTimer
from .delegate_painter import disegna_cella


class DelegateBordi(QStyledItemDelegate):
    """Delegate avanzato per la resa grafica e l'intercettazione dell'editor nativo."""

    def paint(self, painter, option, index):
        """Richiama la funzione di disegno estrapolata."""
        disegna_cella(self, painter, option, index)

    def createEditor(self, parent, option, index):
        """Crea l'editor nativo per la cella e aggancia l'intercettazione del '=' in prima posizione."""
        editor = super().createEditor(parent, option, index)

        if isinstance(editor, QLineEdit):
            table = self.parent()

            def _on_text_changed(text):
                if text.startswith("="):
                    try:
                        editor.textChanged.disconnect(_on_text_changed)
                    except Exception:
                        pass

                    formula_testo = text
                    editor.blockSignals(True)
                    table.closeEditor(editor, QAbstractItemDelegate.EndEditHint.NoHint)

                    item = table.item(index.row(), index.column())
                    if not item:
                        item = QTableWidgetItem()
                        table.setItem(index.row(), index.column(), item)

                    item.setText(formula_testo)
                    table._apri_popup_ide(item)

            editor.textChanged.connect(_on_text_changed)

        return editor

    def setEditorData(self, editor, index):
        """Carica il testo sorgente (o la formula) nell'editor nativo."""
        item = self.parent().item(index.row(), index.column())
        formula_sorgente = item.data(112) if item else None
        testo = formula_sorgente if formula_sorgente else (index.data(Qt.ItemDataRole.DisplayRole) or "")

        if isinstance(editor, QLineEdit):
            editor.setText(testo)
        elif hasattr(editor, "setPlainText"):
            editor.setPlainText(testo)

    def setModelData(self, editor, model, index):
        """Salva il testo dall'editor al modello in modo sicuro e sposta la selezione alla cella sottostante."""
        if hasattr(editor, "text"):
            nuovo_testo = editor.text()
        elif hasattr(editor, "toPlainText"):
            nuovo_testo = editor.toPlainText()
        else:
            nuovo_testo = ""

        model.setData(index, nuovo_testo, Qt.ItemDataRole.EditRole)

        table = self.parent()
        if table and hasattr(table, "setCurrentCell"):
            r_attuale = index.row()
            c_attuale = index.column()
            r_sotto = r_attuale + 1 if r_attuale < table.rowCount() - 1 else r_attuale

            QTimer.singleShot(0, lambda: table.setCurrentCell(r_sotto, c_attuale))

