from PyQt6.QtWidgets import QPushButton
from PyQt6.QtCore import Qt, pyqtSignal


class CompleterBadgeHelper(QPushButton):
    """Badge blu [?] stile Google Sheets che compare quando il suggeritore è disattivato."""
    clicked_signal = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__("?", parent)
        self.setWindowFlags(Qt.WindowType.ToolTip | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setToolTip("Attiva i suggerimenti (Ctrl + D)")

        self.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: #FFFFFF;
                font-weight: bold;
                font-size: 11px;
                border: 1px solid #1D4ED8;
                border-radius: 3px;
                padding: 1px 5px;
            }
            QPushButton:hover {
                background-color: #1D4ED8;
            }
        """)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked_signal.emit()
        super().mousePressEvent(event)

