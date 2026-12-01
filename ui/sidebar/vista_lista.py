from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QScrollArea, QFrame
)
from PyQt6.QtCore import Qt
from applicazioni.tabelle.ui.comandi.condizionale import CambiaRegoleCondizionaliCommand
from .selection_helpers import seleziona_intervallo_grafico


class VistaListaRegole(QWidget):
    """Componente visivo che mostra l'elenco delle regole condizionali attive."""
    def __init__(self, sidebar, parent=None):
        super().__init__(parent)
        self.sidebar = sidebar
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        btn_add = QPushButton("➕ Aggiungi un'altra regola")
        btn_add.setStyleSheet("""
            QPushButton {
                color: #0284c7; 
                text-align: left; 
                font-weight: bold; 
                border: 1px solid #e2e8f0; 
                border-radius: 4px;
                padding: 5px 8px;
                background-color: #ffffff;
            }
            QPushButton:hover {
                background-color: #f0f9ff;
                border-color: #bae6fd;
            }
        """)
        btn_add.clicked.connect(self.sidebar._apri_editor_nuova_regola)
        layout.addWidget(btn_add)

        self.scroll_regole = QScrollArea()
        self.scroll_regole.setWidgetResizable(True)
        self.scroll_regole.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        self.container_schede = QWidget()
        self.layout_schede = QVBoxLayout(self.container_schede)
        self.layout_schede.setContentsMargins(0, 0, 0, 0)
        self.layout_schede.setSpacing(4)
        self.layout_schede.addStretch()

        self.scroll_regole.setWidget(self.container_schede)
        layout.addWidget(self.scroll_regole)

    def aggiorna_lista_schede_visiva(self):
        """Ricarica e ridisegna tutte le card delle regole."""
        while self.layout_schede.count() > 1:
            child = self.layout_schede.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        regole = getattr(self.sidebar.grid, "lista_regole_condizionali", [])

        for idx, reg in enumerate(regole):
            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background-color: #f8fafc;
                    border: 1px solid #e2e8f0;
                    border-radius: 5px;
                }
                QFrame:hover {
                    background-color: #f1f5f9;
                    border-color: #cbd5e1;
                }
            """)
            card_layout = QHBoxLayout(card)
            card_layout.setContentsMargins(5, 5, 5, 5)
            card_layout.setSpacing(6)

            lbl_badge = QLabel("123")
            lbl_badge.setFixedSize(32, 32)
            lbl_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            style_badge = f"background-color: {reg.bg_hex or '#ffffff'}; color: {reg.fg_hex or '#000000'}; border-radius: 4px; border: 1px solid #cbd5e1;"
            if reg.bold: style_badge += " font-weight: bold;"
            if reg.italic: style_badge += " font-style: italic;"
            if reg.strike: style_badge += " text-decoration: line-through;"
            lbl_badge.setStyleSheet(style_badge)

            vbox_info = QVBoxLayout()
            vbox_info.setSpacing(0)

            cond_labels = {
                "non_vuota": "La cella non è vuota",
                "vuota": "La cella è vuota",
                "uguale": f'Il testo è "{reg.valore}"',
                "contiene": f'Il testo contiene "{reg.valore}"',
                "maggiore": f'Valore > {reg.valore}',
                "minore": f'Valore < {reg.valore}'
            }
            lbl_cond = QLabel(f"<b>{cond_labels.get(reg.condizione, 'Regola')}</b>")
            lbl_cond.setStyleSheet("font-size: 11px; color: #1e293b; border: none; background: transparent;")
            
            lbl_range = QLabel(reg.intervallo_str)
            lbl_range.setStyleSheet("font-size: 10px; color: #64748b; border: none; background: transparent;")

            vbox_info.addWidget(lbl_cond)
            vbox_info.addWidget(lbl_range)

            btn_del = QPushButton("🗑️")
            btn_del.setFixedSize(26, 26)
            btn_del.setStyleSheet("""
                QPushButton {
                    border: none; 
                    background: transparent; 
                    font-size: 13px;
                }
                QPushButton:hover {
                    background-color: #fee2e2;
                    border-radius: 4px;
                }
            """)
            btn_del.setToolTip("Elimina regola")
            btn_del.clicked.connect(lambda ch, i=idx: self._elimina_regola(i))

            card_layout.addWidget(lbl_badge)
            card_layout.addLayout(vbox_info)
            card_layout.addStretch()
            card_layout.addWidget(btn_del)

            card.mousePressEvent = lambda ev, i=idx: self.sidebar._apri_editor_modifica_regola(i)

            def _hover_enter(ev, r_str=reg.intervallo_str):
                seleziona_intervallo_grafico(self.sidebar.grid, r_str)

            def _hover_leave(ev):
                self.sidebar.grid.clearSelection()

            card.enterEvent = _hover_enter
            card.leaveEvent = _hover_leave

            self.layout_schede.insertWidget(self.layout_schede.count() - 1, card)

    def _elimina_regola(self, idx):
        vecchie = list(getattr(self.sidebar.grid, "lista_regole_condizionali", []))
        if idx < len(vecchie):
            nuove = list(vecchie)
            nuove.pop(idx)
            cmd = CambiaRegoleCondizionaliCommand(self.sidebar.grid, vecchie, nuove)
            self.sidebar.grid.undo_stack.push(cmd)

