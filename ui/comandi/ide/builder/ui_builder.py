from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLineEdit, QLabel, QFrame,
    QToolButton, QSplitter, QSizeGrip, QButtonGroup, QGridLayout,
    QGraphicsDropShadowEffect, QWidget
)
from PyQt6.QtGui import QFont, QPalette, QColor
from PyQt6.QtCore import Qt

from applicazioni.tabelle.ui.comandi.ide.editor import EditorFormuleIDEMultiLine
from applicazioni.tabelle.ui.comandi.ide.builder.toolbar import costruisci_toolbar
from applicazioni.tabelle.ui.comandi.ide.builder.sidebar import costruisci_sidebar


class IDEUIBuilder:
    """Costruzione grafica dell'IDE (100% Python Nativo - No CSS)."""

    @staticmethod
    def costruisci_interfaccia(controller):
        layout_principale = QVBoxLayout(controller)
        layout_principale.setContentsMargins(10, 10, 10, 10)

        # Inizializzazione dati persistenti su grid_widget
        grid = controller.grid_widget
        if not hasattr(grid, "_ide_cards_ordine"):
            grid._ide_cards_ordine = ["canonica", "guida", "commenti", "risultato"]
        if not hasattr(grid, "_ide_cards_visibilita"):
            grid._ide_cards_visibilita = {"canonica": True, "guida": True, "commenti": True, "risultato": True}

        def _ottieni_ordine_cards():
            return controller.grid_widget._ide_cards_ordine

        def _salva_visibilita_card(key: str, visibile: bool):
            controller.grid_widget._ide_cards_visibilita[key] = visibile

        def _applicare_layout_cards():
            while controller.layout_cards.count():
                item = controller.layout_cards.takeAt(0)
                if item.widget():
                    item.widget().setParent(None)

            for key in controller.grid_widget._ide_cards_ordine:
                widget = controller.dizionario_cards.get(key)
                if widget:
                    controller.layout_cards.addWidget(widget)
                    widget.setVisible(controller.grid_widget._ide_cards_visibilita.get(key, True))

            controller.layout_cards.addStretch()

        def _aggiorna_ordine_cards(nuovo_ordine: list):
            controller.grid_widget._ide_cards_ordine = nuovo_ordine
            _applicare_layout_cards()

        controller.ottieni_ordine_cards = _ottieni_ordine_cards
        controller.salva_visibilita_card = _salva_visibilita_card
        controller.aggiorna_ordine_cards = _aggiorna_ordine_cards
        controller._applicare_layout_cards = _applicare_layout_cards

        # --- CONTENITORE PRINCIPALE ---
        controller.container = QFrame(controller)
        controller.container.setFrameShape(QFrame.Shape.Box)
        controller.container.setFrameShadow(QFrame.Shadow.Plain)

        pal_container = controller.container.palette()
        pal_container.setColor(QPalette.ColorRole.Window, QColor(241, 245, 249))
        pal_container.setColor(QPalette.ColorRole.WindowText, QColor(71, 85, 105))
        controller.container.setAutoFillBackground(True)
        controller.container.setPalette(pal_container)

        shadow = QGraphicsDropShadowEffect(controller)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(15, 23, 42, 110))
        shadow.setOffset(0, 6)
        controller.container.setGraphicsEffect(shadow)

        layout_container = QVBoxLayout(controller.container)
        layout_container.setContentsMargins(8, 8, 8, 8)
        layout_container.setSpacing(6)

        # Toolbar
        toolbar = costruisci_toolbar(controller)
        layout_container.addLayout(toolbar)

        # Menu Popup Separatori
        controller.popup_menu_separatori = QFrame(controller, Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        controller.popup_menu_separatori.setFrameShape(QFrame.Shape.StyledPanel)

        layout_popup = QHBoxLayout(controller.popup_menu_separatori)
        layout_popup.setContentsMargins(6, 6, 6, 6)
        layout_popup.setSpacing(8)

        grid_simboli = QGridLayout()
        grid_simboli.setSpacing(2)

        matrice_simboli = [
            ["+", ">", ","],
            ["-", "<", ";"],
            ["*", "<>", "."],
            ["/", "=", ":"],
            ["^", ">=", "enter"],
            ["&", "<=", ""]
        ]

        controller._separatore_corrente = "+"
        controller._group_separatori = QButtonGroup(controller)
        controller._group_separatori.setExclusive(True)

        for row_idx, riga in enumerate(matrice_simboli):
            for col_idx, sim in enumerate(riga):
                if sim:
                    btn = QToolButton()
                    btn.setText(sim)
                    btn.setCheckable(True)
                    grid_simboli.addWidget(btn, row_idx, col_idx)
                    controller._group_separatori.addButton(btn)

                    if sim == "+":
                        btn.setChecked(True)

                    btn.clicked.connect(lambda checked, s=sim: controller._imposta_separatore_bottone(s))

        layout_popup.addLayout(grid_simboli)

        controller.input_sep_custom = QLineEdit()
        controller.input_sep_custom.setPlaceholderText("Altro...")
        controller.input_sep_custom.setFixedWidth(100)
        controller.input_sep_custom.textChanged.connect(controller._imposta_separatore_custom)
        layout_popup.addWidget(controller.input_sep_custom, alignment=Qt.AlignmentFlag.AlignTop)

        # Splitter Editor e Sidebar
        controller.splitter = QSplitter(Qt.Orientation.Horizontal)

        # Contenitore Area di Sinistra (Header Badge + Editor Text)
        panel_editor = QWidget()
        layout_panel = QVBoxLayout(panel_editor)
        layout_panel.setContentsMargins(0, 0, 0, 0)
        layout_panel.setSpacing(6)

        # Header con 2 Badge Affiancati
        layout_header_editor = QHBoxLayout()
        layout_header_editor.setContentsMargins(0, 0, 0, 0)
        layout_header_editor.setSpacing(6)

        # 1. Badge Coordinata Cella (Azzurro soft, larghezza estesa e altezza allineata)
        controller.badge_cella = QLabel("A1")
        controller.badge_cella.setFrameShape(QFrame.Shape.StyledPanel)
        controller.badge_cella.setFrameShadow(QFrame.Shadow.Sunken)
        pal_cella = controller.badge_cella.palette()
        pal_cella.setColor(QPalette.ColorRole.Window, QColor(239, 246, 255))  # #eff6ff
        pal_cella.setColor(QPalette.ColorRole.WindowText, QColor(29, 78, 216))  # #1d4ed8
        controller.badge_cella.setAutoFillBackground(True)
        controller.badge_cella.setPalette(pal_cella)
        font_cella = QFont("Segoe UI", 10)
        font_cella.setBold(True)
        controller.badge_cella.setFont(font_cella)
        controller.badge_cella.setContentsMargins(16, 6, 16, 6)  # Più respiro laterale
        controller.badge_cella.setMinimumWidth(54)              # Larghezza minima armoniosa
        controller.badge_cella.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 2. Badge Risultato Calcolo (Fisso ed esteso)
        controller.badge_risultato = QLabel("= —")
        controller.badge_risultato.setFrameShape(QFrame.Shape.StyledPanel)
        controller.badge_risultato.setFrameShadow(QFrame.Shadow.Sunken)
        pal_badge = controller.badge_risultato.palette()
        pal_badge.setColor(QPalette.ColorRole.Window, QColor(255, 255, 255))
        pal_badge.setColor(QPalette.ColorRole.WindowText, QColor(15, 23, 42))
        controller.badge_risultato.setAutoFillBackground(True)
        controller.badge_risultato.setPalette(pal_badge)
        font_badge = QFont("Segoe UI", 10)
        font_badge.setBold(True)
        controller.badge_risultato.setFont(font_badge)
        controller.badge_risultato.setContentsMargins(14, 6, 14, 6)

        layout_header_editor.addWidget(controller.badge_cella)
        layout_header_editor.addWidget(controller.badge_risultato, 1)

        layout_panel.addLayout(layout_header_editor)

        controller.editor = EditorFormuleIDEMultiLine()
        controller.editor.owner_popup = controller
        controller.editor.setFrameShape(QFrame.Shape.StyledPanel)
        controller.editor.setFrameShadow(QFrame.Shadow.Sunken)
        controller.editor.textChanged.connect(controller._on_testo_modificato)
        font_ed = QFont("Consolas", 10)
        controller.editor.setFont(font_ed)
        layout_panel.addWidget(controller.editor)

        controller.splitter.addWidget(panel_editor)

        # Sidebar Analisi Formula
        controller.sidebar_widget = costruisci_sidebar(controller)
        controller.splitter.addWidget(controller.sidebar_widget)
        controller.splitter.setSizes([320, 240])
        layout_container.addWidget(controller.splitter)

        footer = QHBoxLayout()
        footer.setContentsMargins(0, 0, 0, 0)
        footer.addStretch()

        size_grip = QSizeGrip(controller)
        footer.addWidget(size_grip)

        layout_container.addLayout(footer)
        layout_principale.addWidget(controller.container)


