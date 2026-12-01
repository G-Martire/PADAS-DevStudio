from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QToolButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QWidget, QGraphicsDropShadowEffect
)
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtCore import Qt


class PopupLegendaColori(QFrame):
    """Popup non-modale tabellare ad alto contrasto per la legenda dei colori e tipi dati dell'IDE."""

    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)
        self.setObjectName("PopupLegendaColori")
        self.setFrameShape(QFrame.Shape.Box)
        self.resize(540, 360)

        # Bordo netto ad alto contrasto e sfondo bianco solido
        self.setStyleSheet("QFrame#PopupLegendaColori { border: 2px solid #334155; background-color: #ffffff; border-radius: 6px; }")

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(15, 23, 42, 170))
        shadow.setOffset(0, 6)
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        # Header con pulsante di chiusura
        header = QHBoxLayout()
        lbl_t = QLabel("LEGENDA TIPI DATI & COLORI")
        f_t = QFont("Segoe UI", 9)
        f_t.setBold(True)
        lbl_t.setFont(f_t)

        btn_close = QToolButton()
        btn_close.setText("✕")
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.setAutoRaise(True)
        btn_close.clicked.connect(self.hide)

        header.addWidget(lbl_t)
        header.addStretch()
        header.addWidget(btn_close)
        layout.addLayout(header)

        # Tabella della legenda
        self.table = QTableWidget(10, 4)
        self.table.setHorizontalHeaderLabels(["Colore", "Tipo di Dato", "Descrizione", "Stato"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

        dati_legenda = [
            ("#795E26", "Funzioni Standard", "Funzioni integrate (SUM, IF, ecc.)", "Operativo"),
            ("#00108E", "Riferimenti Celle", "Coordinate e intervalli (A1, B2:C5)", "Operativo"),
            ("#098658", "Numeri e Costanti", "Valori numerici e costanti (100, 3.14)", "Operativo"),
            ("#A31515", "Testo / Stringhe", "Stringhe tra virgolette (\"Totale\")", "Operativo"),
            ("#008000", "Commenti", "Note nel codice precedute da #", "Operativo"),
            ("#267F99", "Classi Standard", "Tipi di dati complessi e oggetti", "Operativo"),
            ("#AF00DB", "Variabili Generali", "Variabili globali dal foglio speciale", "Non ancora presente"),
            ("#581C87", "Funzioni Generali", "Funzioni personalizzate dell'utente", "Non ancora presente"),
            ("#0070C1", "Rif. Fogli / PADAS", "Collegamenti a Foglio2!A1 o file .padas", "Non ancora presente"),
            ("#475569", "File Esterni", "Collegamenti a file .csv, .xlsx esterni", "Non ancora presente"),
        ]

        for row, (colore_hex, tipo, descr, stato) in enumerate(dati_legenda):
            # Badge visuale del colore
            lbl_c = QLabel()
            lbl_c.setFixedSize(18, 14)
            lbl_c.setStyleSheet(f"background-color: {colore_hex}; border-radius: 2px;")
            w_c = QWidget()
            lay_c = QHBoxLayout(w_c)
            lay_c.setContentsMargins(6, 0, 6, 0)
            lay_c.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lay_c.addWidget(lbl_c)
            self.table.setCellWidget(row, 0, w_c)

            item_tipo = QTableWidgetItem(tipo)
            item_descr = QTableWidgetItem(descr)
            item_stato = QTableWidgetItem(stato)

            if stato == "Operativo":
                item_stato.setForeground(QColor("#16A34A"))
            else:
                item_stato.setForeground(QColor("#9CA3AF"))

            for item in (item_tipo, item_descr, item_stato):
                item.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled)

            self.table.setItem(row, 1, item_tipo)
            self.table.setItem(row, 2, item_descr)
            self.table.setItem(row, 3, item_stato)

        layout.addWidget(self.table)


