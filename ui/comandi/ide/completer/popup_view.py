from PyQt6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QListWidget, QPushButton, QToolButton
from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtCore import Qt, QSettings

from applicazioni.tabelle.ui.comandi.ide.completer.badge import CompleterBadgeHelper


class CompleterViewUI(QFrame):
    """Gestisce la costruzione visuale, il layout e i widget nativi del Completer."""
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowFlags(Qt.WindowType.ToolTip | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        self.settings = QSettings("PADAS", "FormulaStudio")
        self.modalita_layout = self.settings.value("completer_mode", "in_mezzo", type=str)
        self.modalita_lingua = self.settings.value("completer_language", "it", type=str)
        self.abilitato = self.settings.value("completer_enabled", True, type=bool)

        # Configurazione Stile Google Sheets (#F3F4F6)
        self.setFrameShape(QFrame.Shape.Box)
        self.setFrameShadow(QFrame.Shadow.Plain)
        self.setLineWidth(1)
        self.setAutoFillBackground(True)

        pal = self.palette()
        colore_sfondo = QColor(243, 244, 246)
        colore_bordo = QColor(209, 213, 219)
        
        pal.setColor(QPalette.ColorRole.Window, colore_sfondo)
        pal.setColor(QPalette.ColorRole.Base, colore_sfondo)
        pal.setColor(QPalette.ColorRole.Text, QColor(30, 41, 59))
        pal.setColor(QPalette.ColorRole.WindowText, QColor(30, 41, 59))
        pal.setColor(QPalette.ColorRole.Dark, colore_bordo)
        self.setPalette(pal)

        self._costruisci_layout_principale(colore_sfondo, parent)
        self.setFixedWidth(360)

    def _costruisci_layout_principale(self, colore_sfondo, parent):
        layout_principale = QVBoxLayout(self)
        layout_principale.setContentsMargins(2, 2, 2, 2)
        layout_principale.setSpacing(0)

        # Blocco 1: Lista + Tasto X
        blocco_superiore = QFrame()
        layout_sup = QHBoxLayout(blocco_superiore)
        layout_sup.setContentsMargins(0, 0, 0, 0)
        layout_sup.setSpacing(0)

        self.list_widget = QListWidget()
        self.list_widget.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        
        pal_list = self.list_widget.palette()
        pal_list.setColor(QPalette.ColorRole.Base, colore_sfondo)
        pal_list.setColor(QPalette.ColorRole.Highlight, QColor(229, 231, 235))
        pal_list.setColor(QPalette.ColorRole.HighlightedText, QColor(15, 23, 42))
        self.list_widget.setPalette(pal_list)

        layout_sup.addWidget(self.list_widget, stretch=1)

        self.btn_close = QToolButton()
        self.btn_close.setText("✕")
        self.btn_close.setAutoRaise(True)
        self.btn_close.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_close.setToolTip("Disattiva suggeritore permanentemente (Ctrl + D)")
        
        pal_btn = self.btn_close.palette()
        pal_btn.setColor(QPalette.ColorRole.ButtonText, QColor(148, 163, 184))
        self.btn_close.setPalette(pal_btn)
        layout_sup.addWidget(self.btn_close, alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight)

        layout_principale.addWidget(blocco_superiore)

        # Blocco 2: Descrizione
        self.desc_block = QFrame()
        desc_layout = QVBoxLayout(self.desc_block)
        desc_layout.setContentsMargins(8, 6, 8, 6)
        
        self.lbl_desc = QLabel()
        self.lbl_desc.setWordWrap(True)
        desc_layout.addWidget(self.lbl_desc)
        
        layout_principale.addWidget(self.desc_block)

        # Blocco 3: Footer Menu (Pulsanti stretti e compatti)
        self.menu_block = QFrame()
        menu_layout = QHBoxLayout(self.menu_block)
        menu_layout.setContentsMargins(6, 3, 6, 3)
        menu_layout.setSpacing(6)

        self.btn_toggle = QPushButton()
        self.btn_toggle.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_toggle.setFixedWidth(36)
        menu_layout.addWidget(self.btn_toggle, alignment=Qt.AlignmentFlag.AlignLeft)

        self.btn_lingua = QPushButton()
        self.btn_lingua.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_lingua.setFixedWidth(54)
        menu_layout.addWidget(self.btn_lingua, alignment=Qt.AlignmentFlag.AlignLeft)

        menu_layout.addStretch()
        layout_principale.addWidget(self.menu_block)

        self.badge = CompleterBadgeHelper(parent)
        self.badge.hide()

