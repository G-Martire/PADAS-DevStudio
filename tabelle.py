from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QSpinBox, QPushButton
)
from applicazioni.tabelle.ui.grid.core import PadasGridNativa
from applicazioni.tabelle.ui.menu import crea_barra_menu


def crea_modulo_tabella():
    """Crea e restituisce il widget desktop completo della tabella Single-Canvas."""
    container = QWidget()
    layout = QVBoxLayout(container)
    layout.setContentsMargins(10, 10, 10, 10)
    layout.setSpacing(8)

    # 1. Definizione Colonne (A-Z)
    lettere_colonne = [chr(i) for i in range(ord('A'), ord('Z') + 1)]

    # 2. Creazione della Griglia Nativa Single-Canvas
    grid = PadasGridNativa(1000, len(lettere_colonne))
    grid.setHorizontalHeaderLabels(lettere_colonne)

    # 3. Barra dei Menu (Apri / Salva)
    barra_menu = crea_barra_menu(grid, lettere_colonne)
    layout.addWidget(barra_menu)

    # Aggiunta della Griglia Single-Canvas al layout principale
    layout.addWidget(grid)

    # 4. Barra inferiore per Aggiungere Righe
    bottom_bar = QWidget()
    bottom_layout = QHBoxLayout(bottom_bar)
    bottom_layout.setContentsMargins(0, 0, 0, 0)

    bottom_layout.addWidget(QLabel("Aggiungi altre"))
    spin_righe = QSpinBox()
    spin_righe.setRange(1, 500000)
    spin_righe.setValue(100)
    bottom_layout.addWidget(spin_righe)

    btn_aggiungi = QPushButton("righe in fondo")
    
    def aggiungi_righe():
        quante = spin_righe.value()
        row_count = grid.rowCount()
        nuovo_totale = row_count + quante
        grid.setRowCount(nuovo_totale)

    btn_aggiungi.clicked.connect(aggiungi_righe)
    bottom_layout.addWidget(btn_aggiungi)
    bottom_layout.addStretch()

    layout.addWidget(bottom_bar)

    return container

