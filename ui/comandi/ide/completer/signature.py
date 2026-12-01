import re
from PyQt6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QToolButton, QWidget
from PyQt6.QtGui import QFont, QColor, QPalette
from PyQt6.QtCore import Qt

from applicazioni.tabelle.ui.comandi.ide.completer.data import REGISTRO_FUNZIONI


class CardGuidaArgomento(QFrame):
    """Card visiva per la Guida Argomento posizionata nel pannello Analisi Formula (100% Python, No CSS)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.Panel)
        self.setFrameShadow(QFrame.Shadow.Raised)

        # Palette Sfondo Card (Verde Pastello Tenue)
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor(240, 253, 244))
        self.setAutoFillBackground(True)
        self.setPalette(palette)

        # Layout principale orizzontale (per fascia d'accento a sinistra)
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Striscia d'accento sinistra (Verde Smeraldo)
        self.accent_strip = QFrame()
        self.accent_strip.setFixedWidth(4)
        pal_accent = self.accent_strip.palette()
        pal_accent.setColor(QPalette.ColorRole.Window, QColor(34, 197, 94))
        self.accent_strip.setAutoFillBackground(True)
        self.accent_strip.setPalette(pal_accent)
        main_layout.addWidget(self.accent_strip)

        # Contenitore interno dei testi
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        # --- 1. HEADER DELLA CARD (Titolo + Bottone Chiudi) ---
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)

        self.lbl_titolo = QLabel("GUIDA ARGOMENTO")
        font_titolo = QFont("Segoe UI", 9)
        font_titolo.setBold(True)
        self.lbl_titolo.setFont(font_titolo)

        pal_titolo = self.lbl_titolo.palette()
        pal_titolo.setColor(QPalette.ColorRole.WindowText, QColor(22, 101, 52))
        self.lbl_titolo.setPalette(pal_titolo)

        self.btn_chiudi = QToolButton()
        self.btn_chiudi.setText("✕")
        self.btn_chiudi.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_chiudi.setAutoRaise(True)
        self.btn_chiudi.clicked.connect(self.hide)

        header_layout.addWidget(self.lbl_titolo)
        header_layout.addStretch()
        header_layout.addWidget(self.btn_chiudi)
        layout.addLayout(header_layout)

        # --- 2. FIRMA DELLA FUNZIONE CON ARGOMENTO ATTIVO ---
        self.lbl_firma = QLabel()
        self.lbl_firma.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        font_firma = QFont("Consolas", 9)
        font_firma.setBold(False)
        self.lbl_firma.setFont(font_firma)
        self.lbl_firma.setWordWrap(True)
        layout.addWidget(self.lbl_firma)

        # --- 3. DETTAGLI PARAMETRO CORRENTE ---
        self.lbl_parametro = QLabel()
        self.lbl_parametro.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        font_param = QFont("Segoe UI", 9)
        font_param.setBold(False)
        self.lbl_parametro.setFont(font_param)
        self.lbl_parametro.setWordWrap(True)
        layout.addWidget(self.lbl_parametro)

        # --- 4. TIPO DI DATO ATTESO DAL CONTESTO ---
        self.lbl_tipo = QLabel()
        self.lbl_tipo.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        font_tipo = QFont("Segoe UI", 9)
        font_tipo.setBold(False)
        self.lbl_tipo.setFont(font_tipo)
        layout.addWidget(self.lbl_tipo)

        # --- 5. DESCRITTIVA DEL PARAMETRO ---
        self.lbl_desc = QLabel()
        self.lbl_desc.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        font_desc = QFont("Segoe UI", 9)
        font_desc.setBold(False)
        self.lbl_desc.setFont(font_desc)
        self.lbl_desc.setWordWrap(True)
        layout.addWidget(self.lbl_desc)

        main_layout.addWidget(content_widget)

    def aggiorna_guida(self, testo_formula: str, pos_cursore: int):
        """Analizza il testo fino al cursore e aggiorna la card rispettando la chiusura dell'utente."""
        # Se l'utente ha chiuso la card, evita di riaprirla durante la scrittura
        if hasattr(self, "controller") and self.controller:
            grid = getattr(self.controller, "grid_widget", None)
            if grid and hasattr(grid, "_ide_cards_visibilita"):
                if not grid._ide_cards_visibilita.get("guida", True):
                    self.hide()
                    return

        text_before = testo_formula[:pos_cursore]
        stack = []
        i = 0
        n = len(text_before)
        in_string = False
        string_char = None

        while i < n:
            char = text_before[i]
            if char in ('"', "'"):
                if not in_string:
                    in_string = True
                    string_char = char
                elif char == string_char:
                    in_string = False
                    string_char = None
                i += 1
                continue

            if in_string:
                i += 1
                continue

            if char == '(':
                sub_str = text_before[:i]
                match = re.search(r'([A-Za-zÀ-ÿ0-9_\.]+)\s*$', sub_str)
                func_name = match.group(1).upper() if match else ""
                stack.append({"func": func_name, "arg_idx": 0})
            elif char == ')' and stack:
                stack.pop()
            elif char == ';' and stack:
                stack[-1]["arg_idx"] += 1

            i += 1

        if not stack or not stack[-1]["func"]:
            self.hide()
            return

        current_func = stack[-1]["func"]
        arg_idx = stack[-1]["arg_idx"]

        info_funzione = None
        nome_canonical = current_func

        for k, v in REGISTRO_FUNZIONI.items():
            if k == current_func or v["en"] == current_func:
                info_funzione = v
                nome_canonical = k
                break

        if not info_funzione or "params_info" not in info_funzione:
            self.hide()
            return

        params = info_funzione["params"]
        params_formatted = []
        for idx, p in enumerate(params):
            if idx == min(arg_idx, len(params) - 1):
                params_formatted.append(f"<b><u>{p}</u></b>")
            else:
                params_formatted.append(f"<span style='color: #64748b;'>{p}</span>")

        testo_firma_html = f"<b>{nome_canonical}</b>(" + "; ".join(params_formatted) + ")"
        self.lbl_firma.setText(testo_firma_html)

        params_info = info_funzione["params_info"]
        idx_effettivo = min(arg_idx, len(params_info) - 1)
        p_data = params_info[idx_effettivo]

        self.lbl_parametro.setText(f"<b>Parametro:</b> {p_data['nome']}")
        self.lbl_tipo.setText(f"<b>Tipo Atteso:</b> {p_data['tipo']}")
        self.lbl_desc.setText(f"<b>Descrizione:</b> {p_data['desc']}")

        self.show()


class FunctionSignatureHint(QFrame):
    """Stub di compatibilità che eredita da QFrame per supportare l'API completa dei widget rimanendo nascosto."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.hide()

    def mostra_helper(self, nome_funzione: str, indice_parametro: int = 0):
        self.hide()

    def show(self):
        self.hide()


