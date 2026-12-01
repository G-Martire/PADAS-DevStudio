from PyQt6.QtWidgets import QTextEdit
from PyQt6.QtGui import QTextCursor
from PyQt6.QtCore import Qt


class EditorFormuleIDE(QTextEdit):
    """Editor di cella avanzato in stile IDE con supporto ad Alt+Invio, TAB e Shift+TAB."""

    def keyPressEvent(self, event):
        key = event.key()
        modifiers = event.modifiers()

        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and (modifiers & (Qt.KeyboardModifier.AltModifier | Qt.KeyboardModifier.ControlModifier)):
            self.insertPlainText("\n")
            return

        elif key == Qt.Key.Key_Tab and not (modifiers & Qt.KeyboardModifier.ShiftModifier):
            cursor = self.textCursor()
            if cursor.hasSelection():
                start = cursor.selectionStart()
                end = cursor.selectionEnd()
                cursor.setPosition(start)
                cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)

                while cursor.position() <= end:
                    cursor.insertText("    ")
                    end += 4
                    if not cursor.movePosition(QTextCursor.MoveOperation.Down):
                        break
            else:
                self.insertPlainText("    ")
            return

        elif key == Qt.Key.Key_Backtab or (key == Qt.Key.Key_Tab and (modifiers & Qt.KeyboardModifier.ShiftModifier)):
            cursor = self.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
            line_text = cursor.block().text()

            spaces_to_remove = 0
            for char in line_text[:4]:
                if char == ' ':
                    spaces_to_remove += 1
                else:
                    break

            for _ in range(spaces_to_remove):
                cursor.deleteChar()
            return

        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not modifiers:
            self.clearFocus()
            return

        super().keyPressEvent(event)

