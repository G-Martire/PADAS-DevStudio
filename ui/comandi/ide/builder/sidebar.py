from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QToolButton, QWidget, QScrollArea
)
from PyQt6.QtGui import QColor, QFont, QPalette
from PyQt6.QtCore import Qt

from applicazioni.tabelle.ui.comandi.ide.completer.signature import CardGuidaArgomento
from applicazioni.tabelle.ui.comandi.ide.builder.cards import CardBase, CardsContainerWidget


def costruisci_sidebar(controller) -> QWidget:
    """Costruisce e configura la Sidebar Analisi Formula con le card visive."""
    sidebar_widget = QWidget()
    sidebar_widget.setAutoFillBackground(True)
    sidebar_layout = QVBoxLayout(sidebar_widget)
    sidebar_layout.setContentsMargins(4, 0, 0, 0)
    sidebar_layout.setSpacing(4)

    # Header Sidebar
    header_sidebar = QHBoxLayout()
    header_sidebar.setContentsMargins(2, 2, 2, 2)

    lbl_analisi = QLabel("ANALISI FORMULA")
    font_ana = QFont("Segoe UI", 9)
    font_ana.setBold(True)
    lbl_analisi.setFont(font_ana)

    btn_reset_cards = QToolButton()
    btn_reset_cards.setText("↺")
    btn_reset_cards.setToolTip("Ripristina posizione e visibilità delle card")
    btn_reset_cards.setCursor(Qt.CursorShape.PointingHandCursor)
    btn_reset_cards.setAutoRaise(True)

    btn_chiudi_sidebar = QToolButton()
    btn_chiudi_sidebar.setText("✕")
    btn_chiudi_sidebar.setToolTip("Chiudi Analisi Formula")
    btn_chiudi_sidebar.setCursor(Qt.CursorShape.PointingHandCursor)
    btn_chiudi_sidebar.setAutoRaise(True)
    btn_chiudi_sidebar.clicked.connect(controller.toggle_sidebar)

    header_sidebar.addWidget(lbl_analisi)
    header_sidebar.addStretch()
    header_sidebar.addWidget(btn_reset_cards)
    header_sidebar.addWidget(btn_chiudi_sidebar)
    sidebar_layout.addLayout(header_sidebar)

    # ScrollArea con contenitore Drag & Drop
    scroll_area = QScrollArea()
    scroll_area.setWidgetResizable(True)
    scroll_area.setFrameShape(scroll_area.Shape.NoFrame)
    scroll_area.setAutoFillBackground(True)

    container_cards = CardsContainerWidget(controller)
    pal_cont = container_cards.palette()
    pal_cont.setColor(QPalette.ColorRole.Window, QColor(203, 213, 225))
    container_cards.setAutoFillBackground(True)
    container_cards.setPalette(pal_cont)

    controller.layout_cards = QVBoxLayout(container_cards)
    controller.layout_cards.setContentsMargins(6, 6, 6, 6)
    controller.layout_cards.setSpacing(8)

    # Inizializzazione delle Card Visive
    controller.card_canonica = CardBase("canonica", "Canonica EN", QColor(239, 246, 255), QColor(59, 130, 246), controller)
    controller.card_guida = CardGuidaArgomento(controller)
    controller.card_guida.card_key = "guida"
    controller.card_guida.controller = controller

    def _chiudi_guida():
        controller.card_guida.hide()
        controller.salva_visibilita_card("guida", False)

    controller.card_guida.btn_chiudi.clicked.disconnect()
    controller.card_guida.btn_chiudi.clicked.connect(_chiudi_guida)

    controller.card_commenti = CardBase("commenti", "Commenti", QColor(254, 252, 232), QColor(234, 179, 8), controller)
    controller.card_risultato = CardBase("risultato", "Calcoli", QColor(250, 245, 255), QColor(168, 85, 247), controller)
    controller.card_risultato_estesa = CardBase("risultato_esteso", "Calcoli Dettagliati", QColor(250, 245, 255), QColor(168, 85, 247), controller)
    controller.card_risultato_estesa.hide()

    controller.dizionario_cards = {
        "canonica": controller.card_canonica,
        "guida": controller.card_guida,
        "commenti": controller.card_commenti,
        "risultato": controller.card_risultato
    }

    controller._applicare_layout_cards()

    scroll_area.setWidget(container_cards)
    sidebar_layout.addWidget(scroll_area)

    def _ripristina_layout_cards():
        controller.grid_widget._ide_cards_ordine = ["canonica", "guida", "commenti", "risultato"]
        controller.grid_widget._ide_cards_visibilita = {"canonica": True, "guida": True, "commenti": True, "risultato": True}
        controller._applicare_layout_cards()

    btn_reset_cards.clicked.connect(_ripristina_layout_cards)

    return sidebar_widget


