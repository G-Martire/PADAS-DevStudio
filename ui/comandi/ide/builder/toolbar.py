from PyQt6.QtWidgets import QHBoxLayout, QLabel, QToolButton
from PyQt6.QtGui import QFont, QKeySequence, QShortcut, QPalette, QColor
from PyQt6.QtCore import Qt, QPoint

from applicazioni.tabelle.ui.comandi.ide.builder.popup_legenda import PopupLegendaColori


def costruisci_toolbar(controller) -> QHBoxLayout:
    """Costruisce e configura la toolbar superiore dell'IDE con pulsanti e scorciatoie."""
    toolbar = QHBoxLayout()
    lbl_titolo = QLabel("FORMULA STUDIO (IDE)")
    lbl_titolo.setCursor(Qt.CursorShape.SizeAllCursor)
    font_main = QFont("Segoe UI", 10)
    font_main.setBold(True)
    lbl_titolo.setFont(font_main)

    # Gestione evento drag mouse sull'IDE
    def _mouse_press_drag(event):
        if event.button() == Qt.MouseButton.LeftButton:
            controller._drag_pos = event.globalPosition().toPoint() - controller.frameGeometry().topLeft()

    def _mouse_move_drag(event):
        if event.buttons() == Qt.MouseButton.LeftButton and hasattr(controller, "_drag_pos"):
            controller.move(event.globalPosition().toPoint() - controller._drag_pos)

    controller.container.mousePressEvent = _mouse_press_drag
    controller.container.mouseMoveEvent = _mouse_move_drag

    controller.mostra_overlay = controller.grid_widget._ide_mostra_badge_globale

    def _prepara_btn_toolbar(text: str, tooltip: str) -> QToolButton:
        btn = QToolButton()
        btn.setText(text)
        btn.setToolTip(tooltip)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        font_btn = QFont("Segoe UI", 9)
        font_btn.setBold(True)
        btn.setFont(font_btn)
        return btn

    controller.btn_overlay = _prepara_btn_toolbar("👁️", "Mostra/Nascondi evidenziazione celle (Alt+V)")
    controller.btn_overlay.setCheckable(True)
    controller.btn_overlay.setChecked(controller.mostra_overlay)
    controller.btn_overlay.clicked.connect(controller.toggle_overlay)

    controller.shortcut_overlay = QShortcut(QKeySequence("Alt+V"), controller)
    controller.shortcut_overlay.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
    controller.shortcut_overlay.activated.connect(controller.toggle_overlay)

    controller.btn_autoscroll = _prepara_btn_toolbar("🎯", "Auto-scroll celle menzionate (Ctrl+K)")
    controller.btn_autoscroll.setCheckable(True)
    controller.btn_autoscroll.setChecked(controller.grid_widget._ide_auto_scroll_globale)
    controller.btn_autoscroll.clicked.connect(controller.toggle_auto_scroll)

    stato_multisel = controller.grid_widget._ide_multisel_globale
    controller.btn_multisel = _prepara_btn_toolbar("🔗", "Attiva/Disattiva Multiselezione e Menu Separatori (Alt+M)")
    controller.btn_multisel.setCheckable(True)
    controller.btn_multisel.setChecked(stato_multisel)
    controller.btn_multisel.clicked.connect(controller.toggle_multiselezione)

    controller.shortcut_multisel = QShortcut(QKeySequence("Alt+M"), controller)
    controller.shortcut_multisel.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
    controller.shortcut_multisel.activated.connect(controller._inverta_multisel_shortcut)

    controller.btn_autoclose = _prepara_btn_toolbar("()", "Attiva/Disattiva Auto-Chiusura Sintassi (Alt+A)")
    controller.btn_autoclose.setCheckable(True)
    controller.btn_autoclose.setChecked(controller.auto_close_attivo)
    controller.btn_autoclose.clicked.connect(controller.toggle_auto_close)

    controller.shortcut_autoclose = QShortcut(QKeySequence("Alt+A"), controller)
    controller.shortcut_autoclose.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
    controller.shortcut_autoclose.activated.connect(controller._inverta_autoclose_shortcut)

    if not hasattr(controller, "modalita_dev_attiva"):
        controller.modalita_dev_attiva = False

    controller.btn_mode_dev = _prepara_btn_toolbar("↵", "Inverti Invio tra Foglio e Dev (Alt+E)")
    controller.btn_mode_dev.setCheckable(True)
    controller.btn_mode_dev.setChecked(controller.modalita_dev_attiva)
    controller.btn_mode_dev.clicked.connect(controller.toggle_modalita_dev)

    controller.shortcut_mode_dev = QShortcut(QKeySequence("Alt+E"), controller)
    controller.shortcut_mode_dev.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
    controller.shortcut_mode_dev.activated.connect(controller.toggle_modalita_dev)

    controller.btn_reset = _prepara_btn_toolbar("⟲", "Ridimensiona a standard (Ctrl+R)")
    controller.btn_reset.clicked.connect(controller.ripristina_dimensioni_standard)

    controller.btn_legenda = _prepara_btn_toolbar("🎨", "Legenda Colori e Tipi Dati (Alt+L)")
    controller.popup_legenda = PopupLegendaColori(controller)

    def _toggle_legenda():
        if controller.popup_legenda.isVisible():
            controller.popup_legenda.hide()
        else:
            pos = controller.btn_legenda.mapToGlobal(QPoint(0, controller.btn_legenda.height() + 4))
            controller.popup_legenda.move(pos)
            controller.popup_legenda.show()

    controller.btn_legenda.clicked.connect(_toggle_legenda)

    controller.shortcut_legenda = QShortcut(QKeySequence("Alt+L"), controller)
    controller.shortcut_legenda.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
    controller.shortcut_legenda.activated.connect(_toggle_legenda)

    controller.btn_toggle_sidebar = _prepara_btn_toolbar("[||]", "Mostra/Nascondi Analisi Formula (Alt+P)")
    if not hasattr(controller, "toggle_sidebar"):
        def _toggle_sidebar():
            visibile = controller.sidebar_widget.isVisible()
            controller.sidebar_widget.setVisible(not visibile)
        controller.toggle_sidebar = _toggle_sidebar

    controller.btn_toggle_sidebar.clicked.connect(controller.toggle_sidebar)

    controller.shortcut_sidebar = QShortcut(QKeySequence("Alt+P"), controller)
    controller.shortcut_sidebar.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
    controller.shortcut_sidebar.activated.connect(controller.toggle_sidebar)

    btn_chiudi = QToolButton()
    btn_chiudi.setText("✕")
    btn_chiudi.setCursor(Qt.CursorShape.PointingHandCursor)
    btn_chiudi.setAutoRaise(True)
    pal_c = btn_chiudi.palette()
    pal_c.setColor(QPalette.ColorRole.ButtonText, QColor(239, 68, 68))
    btn_chiudi.setPalette(pal_c)
    btn_chiudi.clicked.connect(controller.chiudi_senza_salvare)

    toolbar.addWidget(lbl_titolo)
    toolbar.addSpacing(10)
    toolbar.addWidget(controller.btn_overlay)
    toolbar.addWidget(controller.btn_autoscroll)
    toolbar.addWidget(controller.btn_multisel)
    toolbar.addWidget(controller.btn_autoclose)
    toolbar.addWidget(controller.btn_mode_dev)
    toolbar.addWidget(controller.btn_reset)
    toolbar.addWidget(controller.btn_legenda)
    toolbar.addWidget(controller.btn_toggle_sidebar)
    toolbar.addStretch()
    toolbar.addWidget(btn_chiudi)

    return toolbar

