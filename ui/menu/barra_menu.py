from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton, QSpinBox, QFrame
from applicazioni.tabelle.ui.comandi import (
    applica_colore_sfondo,     
    applica_colore_testo,    
    toggle_grassetto,
    applica_dimensione_font,    
    calcola_prossima_dimensione,    
    applica_bordi
)
from .dialogs import mostra_comandi_rapidi


def crea_barra_menu(grid, lettere_colonne):
    barra = QWidget()
    grid.barra_menu = barra  # Salva il riferimento per disattivazione/riattivazione da IDE
    
    layout = QHBoxLayout(barra)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(4)

    lbl_titolo = QLabel("Foglio Tabellare")
    lbl_titolo.setStyleSheet("font-weight: bold; color: #1e293b; margin-right: 8px;")
    layout.addWidget(lbl_titolo)

    btn_undo = QPushButton("↶")
    btn_undo.setToolTip("Annulla (Ctrl+Z)")
    btn_undo.clicked.connect(grid.undo_stack.undo)

    btn_redo = QPushButton("↷")
    btn_redo.setToolTip("Ripristina (Ctrl+Y)")
    btn_redo.clicked.connect(grid.undo_stack.redo)

    frame_font = QFrame()
    frame_font.setStyleSheet("""
        QFrame {
            border: 1px solid #cbd5e1;
            border-radius: 4px;
            background-color: #ffffff;
        }
        QPushButton {
            border: none;
            background: transparent;
            padding: 2px 6px;
            font-weight: bold;
            font-size: 12px;
        }
        QPushButton:hover {
            background-color: #f1f5f9;
        }
    """)
    layout_font = QHBoxLayout(frame_font)
    layout_font.setContentsMargins(2, 2, 2, 2)
    layout_font.setSpacing(0)

    btn_font_minus = QPushButton("-")
    btn_font_minus.setToolTip("Riduci Dimensione Font")

    spin_font_size = QSpinBox()
    spin_font_size.setRange(1, 144)
    spin_font_size.setValue(10)
    spin_font_size.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
    spin_font_size.setFixedWidth(32)
    spin_font_size.setStyleSheet("""
        QSpinBox {
            border: none;
            background: transparent;
            font-size: 12px;
            padding: 0px;
        }
    """)
    spin_font_size.setToolTip("Dimensione Font (Digita o usa + / -)")

    btn_font_plus = QPushButton("+")
    btn_font_plus.setToolTip("Aumenta Dimensione Font")

    def _cambia_e_aggiorna(direzione):
        val_attuale = spin_font_size.value()
        nuo_val = calcola_prossima_dimensione(val_attuale, direzione)
        spin_font_size.blockSignals(True)
        spin_font_size.setValue(nuo_val)
        spin_font_size.blockSignals(False)
        applica_dimensione_font(grid, nuo_val)

    btn_font_minus.clicked.connect(lambda: _cambia_e_aggiorna(-1))
    btn_font_plus.clicked.connect(lambda: _cambia_e_aggiorna(1))

    spin_font_size.editingFinished.connect(
        lambda: applica_dimensione_font(grid, spin_font_size.value())
    )

    layout_font.addWidget(btn_font_minus)
    layout_font.addWidget(spin_font_size)
    layout_font.addWidget(btn_font_plus)

    btn_bg_color = QPushButton("🎨")
    btn_bg_color.setToolTip("Colore di Sfondo")
    btn_bg_color.clicked.connect(lambda: applica_colore_sfondo(grid))

    btn_text_color = QPushButton("A")
    btn_text_color.setStyleSheet("font-weight: bold;")
    btn_text_color.setToolTip("Colore del Testo")
    btn_text_color.clicked.connect(lambda: applica_colore_testo(grid))

    btn_bold = QPushButton("B")
    btn_bold.setStyleSheet("font-weight: bold;")
    btn_bold.setToolTip("Grassetto (Bold)")
    btn_bold.clicked.connect(lambda: toggle_grassetto(grid))

    btn_borders = QPushButton("🔲")
    btn_borders.setToolTip("Bordi Celle")
    btn_borders.clicked.connect(lambda: applica_bordi(grid, btn_borders))

    btn_merge = grid._crea_bottone_merge()
    frame_align = grid._crea_gruppo_allineamenti()

    btn_help_shortcuts = QPushButton("⌨️ Comandi Rapidi")
    btn_help_shortcuts.clicked.connect(lambda: mostra_comandi_rapidi(grid))

    for btn in (btn_undo, btn_redo, btn_bg_color, btn_text_color, btn_bold, btn_borders, btn_merge, btn_help_shortcuts):
        btn.setStyleSheet("padding: 3px 8px; font-size: 12px;")

    layout.addWidget(btn_undo)
    layout.addWidget(btn_redo)
    layout.addWidget(frame_font)
    layout.addWidget(btn_bg_color)
    layout.addWidget(btn_text_color)
    layout.addWidget(btn_bold)
    layout.addWidget(btn_borders)
    layout.addWidget(btn_merge)
    layout.addWidget(frame_align)
    layout.addWidget(btn_help_shortcuts)
    
    layout.addStretch()

    def _aggiorna_spinbox_selezione():
        curr_item = grid.currentItem()
        if curr_item:
            size = curr_item.font().pointSize()
            if size > 0:
                spin_font_size.blockSignals(True)
                spin_font_size.setValue(size)
                spin_font_size.blockSignals(False)

    grid.itemSelectionChanged.connect(_aggiorna_spinbox_selezione)

    return barra

