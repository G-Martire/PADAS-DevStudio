from PyQt6.QtGui import QUndoCommand, QFont, QColor
from PyQt6.QtWidgets import QTableWidgetItem


class CancellaContenutoCommand(QUndoCommand):
    """Command Undo/Redo per svuotare il testo conservando la formattazione."""
    def __init__(self, grid, rows, cols):
        super().__init__("Cancella Contenuto")
        self.grid = grid
        self.cells = [(r, c) for r in rows for c in cols]
        self.previous_texts = {}

    def redo(self):
        self.previous_texts.clear()
        for r, c in self.cells:
            item = self.grid.item(r, c)
            if item:
                self.previous_texts[(r, c)] = item.text()
                item.setText("")

    def undo(self):
        for (r, c), text in self.previous_texts.items():
            item = self.grid.item(r, c)
            if not item:
                item = QTableWidgetItem()
                self.grid.setItem(r, c, item)
            item.setText(text)


class ResetFormatoCommand(QUndoCommand):
    """Command Undo/Redo per piallare completamente sia il contenuto che gli stili grafici."""
    def __init__(self, grid, rows, cols):
        super().__init__("Reset Formato")
        self.grid = grid
        self.cells = [(r, c) for r in rows for c in cols]
        self.saved_styles = {}

    def redo(self):
        self.saved_styles.clear()
        for r, c in self.cells:
            item = self.grid.item(r, c)
            if item:
                state = {
                    "text": item.text(),
                    "font": QFont(item.font()),
                    "bg": item.background(),
                    "fg": item.foreground(),
                    "roles": {role: item.data(role) for role in range(100, 110)}
                }
                self.saved_styles[(r, c)] = state

                item.setText("")
                item.setFont(QFont())
                item.setBackground(QColor("transparent"))
                item.setForeground(QColor("black"))
                for role in range(100, 110):
                    item.setData(role, None)

    def undo(self):
        for (r, c), state in self.saved_styles.items():
            item = self.grid.item(r, c)
            if not item:
                item = QTableWidgetItem()
                self.grid.setItem(r, c, item)
            item.setText(state["text"])
            item.setFont(state["font"])
            item.setBackground(state["bg"])
            item.setForeground(state["fg"])
            for role, val in state["roles"].items():
                item.setData(role, val)

