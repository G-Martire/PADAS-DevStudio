from PyQt6.QtCore import Qt
from PyQt6.QtGui import QUndoCommand


class ModificaCellaCommand(QUndoCommand):
    """Comando atomicamente registrato nell'UndoStack.
    Scrive direttamente nel PadasTableModel senza allocare QTableWidgetItem.
    """
    def __init__(self, grid, row, col, vecchio_testo, nuovo_testo):
        super().__init__(f"Modifica cella ({row}, {col})")
        self.grid = grid
        self.row = row
        self.col = col
        self.vecchio_testo = vecchio_testo
        self.nuovo_testo = nuovo_testo

    def _applica_testo_e_pulisci_metadati(self, testo):
        model = self.grid.model()
        idx = model.index(self.row, self.col)

        self.grid.blockSignals(True)
        try:
            # Scrive il testo nel modello dati virtuale
            model.setData(idx, testo, Qt.ItemDataRole.EditRole)

            # Se il testo non è una formula, resetta i metadati associati
            if not testo or not testo.startswith("="):
                model.setData(idx, None, 105)  # Pulisce il risultato calcolato
                model.setData(idx, None, 112)  # Pulisce la sorgente formula
        finally:
            self.grid.blockSignals(False)

        self.grid._aggiorna_ricalcolo_globale()

    def undo(self):
        self._applica_testo_e_pulisci_metadati(self.vecchio_testo)

    def redo(self):
        self._applica_testo_e_pulisci_metadati(self.nuovo_testo)

