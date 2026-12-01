from PyQt6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QWidget, QLabel, QToolButton
from PyQt6.QtGui import QColor, QFont, QPalette, QDrag
from PyQt6.QtCore import Qt, QPoint, QMimeData


class CardBase(QFrame):
    """Card visiva trascinabile (Drag & Drop) per l'Analisi Formula (100% Python Nativo)."""

    def __init__(self, key: str, titolo: str, bg_color: QColor, accent_color: QColor, controller=None, parent=None):
        super().__init__(parent)
        self.card_key = key
        self.controller = controller
        self._drag_start_pos = QPoint()

        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setFrameShadow(QFrame.Shadow.Raised)
        self.setCursor(Qt.CursorShape.OpenHandCursor)

        # Sfondo Card via QPalette
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, bg_color)
        self.setAutoFillBackground(True)
        self.setPalette(palette)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Striscia d'accento sinistra
        self.accent_strip = QFrame()
        self.accent_strip.setFixedWidth(4)
        pal_accent = self.accent_strip.palette()
        pal_accent.setColor(QPalette.ColorRole.Window, accent_color)
        self.accent_strip.setAutoFillBackground(True)
        self.accent_strip.setPalette(pal_accent)
        main_layout.addWidget(self.accent_strip)

        content_widget = QWidget()
        layout_principale = QVBoxLayout(content_widget)
        layout_principale.setContentsMargins(10, 8, 10, 8)
        layout_principale.setSpacing(4)

        # Header Card con controlli di espansione
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(2)

        self.lbl_titolo = QLabel(titolo.upper())
        font_titolo = QFont("Segoe UI", 9)
        font_titolo.setBold(True)
        self.lbl_titolo.setFont(font_titolo)

        pal_t = self.lbl_titolo.palette()
        pal_t.setColor(QPalette.ColorRole.WindowText, accent_color.darker(140))
        self.lbl_titolo.setPalette(pal_t)

        header_layout.addWidget(self.lbl_titolo)
        header_layout.addStretch()

        # Pulsanti di Espansione (attivi principalmente per la card Calcoli)
        if self.card_key == "risultato":
            self.btn_expand_v = QToolButton()
            self.btn_expand_v.setText("⇕")
            self.btn_expand_v.setToolTip("Espandi in altezza (Focus Verticale)")
            self.btn_expand_v.setCursor(Qt.CursorShape.PointingHandCursor)
            self.btn_expand_v.setAutoRaise(True)

            self.btn_expand_h = QToolButton()
            self.btn_expand_h.setText("⧉")
            self.btn_expand_h.setToolTip("Espandi a fianco (Pannello 3 Colonne)")
            self.btn_expand_h.setCursor(Qt.CursorShape.PointingHandCursor)
            self.btn_expand_h.setAutoRaise(True)

            header_layout.addWidget(self.btn_expand_v)
            header_layout.addWidget(self.btn_expand_h)

        self.btn_chiudi = QToolButton()
        self.btn_chiudi.setText("✕")
        self.btn_chiudi.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_chiudi.setAutoRaise(True)
        self.btn_chiudi.clicked.connect(self.chiudi_card)

        header_layout.addWidget(self.btn_chiudi)
        layout_principale.addLayout(header_layout)

        # Contenuto testo
        self.lbl_contenuto = QLabel()
        self.lbl_contenuto.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        font_content = QFont("Consolas", 9)
        self.lbl_contenuto.setFont(font_content)
        self.lbl_contenuto.setWordWrap(True)
        layout_principale.addWidget(self.lbl_contenuto)

        main_layout.addWidget(content_widget)

    def set_testo(self, testo: str):
        self.lbl_contenuto.setText(testo)

    def chiudi_card(self):
        """Nasconde la card e ne salva lo stato persistente."""
        self.hide()
        if self.controller and hasattr(self.controller, "salva_visibilita_card"):
            self.controller.salva_visibilita_card(self.card_key, False)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_start_pos = event.pos()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        super().mouseReleaseEvent(event)

    def mouseMoveEvent(self, event):
        if not (event.buttons() & Qt.MouseButton.LeftButton):
            return
        if (event.pos() - self._drag_start_pos).manhattanLength() < 10:
            return

        drag = QDrag(self)
        mime = QMimeData()
        mime.setText(self.card_key)
        drag.setMimeData(mime)
        drag.exec(Qt.DropAction.MoveAction)


class CardsContainerWidget(QWidget):
    """Contenitore per le Card con supporto Drag & Drop nativo."""

    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()

    def dragMoveEvent(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()

    def dropEvent(self, event):
        key_trascinata = event.mimeData().text()
        pos_y = event.position().y()

        cards_attive = []
        for key in self.controller.ottieni_ordine_cards():
            card_widget = self.controller.dizionario_cards.get(key)
            if card_widget and card_widget.isVisible():
                cards_attive.append((key, card_widget))

        if not cards_attive:
            return

        nuovo_ordine = [k for k in self.controller.ottieni_ordine_cards() if k != key_trascinata]
        idx_inserimento = len(nuovo_ordine)

        for i, (k, widget) in enumerate(cards_attive):
            if k == key_trascinata:
                continue
            centro_y = widget.geometry().y() + widget.geometry().height() / 2
            if pos_y < centro_y:
                idx_inserimento = nuovo_ordine.index(k)
                break

        nuovo_ordine.insert(idx_inserimento, key_trascinata)
        self.controller.aggiorna_ordine_cards(nuovo_ordine)
        event.acceptProposedAction()


