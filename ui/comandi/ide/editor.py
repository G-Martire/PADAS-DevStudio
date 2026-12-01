from PyQt6.QtWidgets import QTextEdit
from PyQt6.QtGui import QTextCursor, QKeyEvent, QSyntaxHighlighter, QTextCharFormat, QColor, QFont
from PyQt6.QtCore import Qt, QRegularExpression


class IDEHighlighter(QSyntaxHighlighter):
    """Highlighter di sintassi per l'IDE basato sullo schema cromatico VS Code Light."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.highlighting_rules = []

        # 1. Funzioni Standard (#795E26 - Marrone/Oro)
        fmt_funzioni = QTextCharFormat()
        fmt_funzioni.setForeground(QColor("#795E26"))
        fmt_funzioni.setFontWeight(QFont.Weight.Bold)
        rule_funzioni = r'\b[A-Za-z_][A-Za-z0-9_]*(?=\s*\()'
        self.highlighting_rules.append((QRegularExpression(rule_funzioni), fmt_funzioni))

        # 2. Riferimenti a Celle e Intervalli (#00108E - Blu Navy)
        fmt_celle = QTextCharFormat()
        fmt_celle.setForeground(QColor("#00108E"))
        fmt_celle.setFontWeight(QFont.Weight.Bold)
        rule_celle = r'\b[A-Za-z]+\d+(?::[A-Za-z]+\d+)?\b'
        self.highlighting_rules.append((QRegularExpression(rule_celle), fmt_celle))

        # 3. Numeri e Costanti (#098658 - Verde Scuro)
        fmt_numeri = QTextCharFormat()
        fmt_numeri.setForeground(QColor("#098658"))
        rule_numeri = r'\b\d+(?:\.\d+)?\b'
        self.highlighting_rules.append((QRegularExpression(rule_numeri), fmt_numeri))

        # 4. Stringhe / Testo (#A31515 - Rosso Terracotta)
        fmt_stringhe = QTextCharFormat()
        fmt_stringhe.setForeground(QColor("#A31515"))
        rule_stringhe = r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
        self.highlighting_rules.append((QRegularExpression(rule_stringhe), fmt_stringhe))

        # 5. Commenti (#008000 - Verde Chiaro / Muted)
        fmt_commenti = QTextCharFormat()
        fmt_commenti.setForeground(QColor("#008000"))
        fmt_commenti.setFontItalic(True)
        rule_commenti = r'#.*'
        self.highlighting_rules.append((QRegularExpression(rule_commenti), fmt_commenti))

    def highlightBlock(self, text: str):
        for pattern, fmt in self.highlighting_rules:
            match_iterator = pattern.globalMatch(text)
            while match_iterator.hasNext():
                match = match_iterator.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), fmt)


class EditorFormuleIDEMultiLine(QTextEdit):
    """Editor di testo multilinea con supporto a Smart TAB, Smart Semicolon, Ctrl+Enter e Evidenziazione Sintassi."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.highlighter = IDEHighlighter(self.document())

    @staticmethod
    def _conta_parentesi_pulite(testo: str):
        """Conta le parentesi '(' e ')' ignorando quelle contenute dentro stringhe tra virgolette."""
        open_c = 0
        close_c = 0
        in_string = False
        string_char = None

        for char in testo:
            if char in ('"', "'"):
                if not in_string:
                    in_string = True
                    string_char = char
                elif char == string_char:
                    in_string = False
                    string_char = None
                continue

            if in_string:
                continue

            if char == '(':
                open_c += 1
            elif char == ')':
                close_c += 1

        return open_c, close_c

    def keyPressEvent(self, event: QKeyEvent):
        key = event.key()
        modifiers = event.modifiers()
        text = event.text()

        if key == Qt.Key.Key_Escape:
            if hasattr(self, "owner_popup"):
                self.owner_popup.chiudi_senza_salvare()
            return

        # Recupero stato modalità DEV (False = Modalità Foglio [Default], True = Modalità Dev)
        modalita_dev = False
        if hasattr(self, "owner_popup") and getattr(self.owner_popup, "modalita_dev_attiva", False):
            modalita_dev = True

        is_enter = key in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
        has_shift = bool(modifiers & Qt.KeyboardModifier.ShiftModifier)
        has_ctrl = bool(modifiers & Qt.KeyboardModifier.ControlModifier)

        # --- 1. GESTIONE CTRL + INVIO (Conferma Funzione / Jump vs Insert) ---
        if is_enter and has_ctrl:
            cursor = self.textCursor()
            doc_text = self.toPlainText()
            pos = cursor.position()
            text_before = doc_text[:pos]
            text_after = doc_text[pos:]

            # 1. Calcolo del BISOGNO A SINISTRA (Aperte - Chiuse)
            open_l, close_l = self._conta_parentesi_pulite(text_before)
            need_left = max(0, open_l - close_l)

            if need_left > 0:
                # 2. Calcolo dell'OFFERTA A DESTRA (Chiuse - Aperte)
                open_r, close_r = self._conta_parentesi_pulite(text_after)
                available_right = max(0, close_r - open_r)

                # 3. REGOLA ALGEBRICA: Se le parentesi a destra coprono il bisogno a sinistra -> SOLO JUMP
                if available_right >= need_left:
                    target_offset = -1
                    sub_depth = 0
                    in_string = False
                    string_char = None

                    # Scansione a destra per trovare la ')' dell'ambito corrente
                    for i, char in enumerate(text_after):
                        if char in ('"', "'"):
                            if not in_string:
                                in_string = True
                                string_char = char
                            elif char == string_char:
                                in_string = False
                                string_char = None
                            continue

                        if in_string:
                            continue

                        if char == '(':
                            sub_depth += 1
                        elif char == ')':
                            if sub_depth == 0:
                                target_offset = i + 1
                                break
                            else:
                                sub_depth -= 1

                    if target_offset != -1:
                        cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.MoveAnchor, target_offset)
                        self.setTextCursor(cursor)
                    else:
                        cursor.beginEditBlock()
                        cursor.insertText(")")
                        cursor.endEditBlock()
                else:
                    # Mancano parentesi a destra -> INSERISCE ')'
                    cursor.beginEditBlock()
                    cursor.insertText(")")
                    cursor.endEditBlock()
            return

        # --- 2. GESTIONE VAI A CAPO / SALVATAGGIO (Invio vs Shift+Invio) ---
        if is_enter and not has_ctrl:
            azione_a_capo = (not modalita_dev and has_shift) or (modalita_dev and not has_shift)

            if azione_a_capo:
                cursor = self.textCursor()
                cursor.beginEditBlock()

                doc_text = self.toPlainText()
                pos = cursor.position()
                text_before_cursor = doc_text[:pos]

                open_parens, close_parens = self._conta_parentesi_pulite(text_before_cursor)
                depth = max(0, open_parens - close_parens)

                current_block_text = cursor.block().text()
                pos_in_block = cursor.positionInBlock()
                line_up_to_cursor = current_block_text[:pos_in_block]
                line_trimmed = line_up_to_cursor.strip()

                inside_function = depth > 0
                non_semicolon_ends = ('(', '[', '{', ';', ',', '+', '-', '*', '/', '&', '=', '>', '<')

                if inside_function and line_trimmed and not line_trimmed.endswith(non_semicolon_ends):
                    cursor.insertText(";")
                    line_trimmed += ";"

                indent_spaces = depth * 4
                indent_str = " " * indent_spaces

                cursor.insertText("\n" + indent_str)
                cursor.endEditBlock()
                return
            else:
                if hasattr(self, "owner_popup"):
                    self.owner_popup.salva_e_chiudi()
                return

        # --- 3. GESTIONE SMART TAB ---
        if key == Qt.Key.Key_Tab and not (modifiers & Qt.KeyboardModifier.ShiftModifier):
            cursor = self.textCursor()
            doc_text = self.toPlainText()
            pos = cursor.position()
            current_block_text = cursor.block().text()
            pos_in_block = cursor.positionInBlock()
            line_before_cursor = current_block_text[:pos_in_block]

            at_start_of_line = len(line_before_cursor.strip()) == 0

            if cursor.hasSelection() or at_start_of_line:
                if cursor.hasSelection():
                    start_pos = cursor.selectionStart()
                    end_pos = cursor.selectionEnd()

                    cursor.setPosition(start_pos)
                    cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
                    block = cursor.block()

                    cursor.beginEditBlock()
                    while block.isValid() and block.position() < end_pos:
                        c = QTextCursor(block)
                        c.movePosition(QTextCursor.MoveOperation.StartOfLine)
                        c.insertText("    ")
                        end_pos += 4
                        block = block.next()
                    cursor.endEditBlock()
                else:
                    self.insertPlainText("    ")
            else:
                text_before = doc_text[:pos]
                open_p, close_p = self._conta_parentesi_pulite(text_before)

                if open_p > close_p:
                    next_chars = doc_text[pos:pos + 2]
                    if next_chars.startswith(";"):
                        offset = 2 if next_chars == "; " else 1
                        cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.MoveAnchor, offset)
                        self.setTextCursor(cursor)
                    else:
                        cursor.insertText("; ")
                else:
                    self.insertPlainText("    ")
            return

        # --- 4. GESTIONE SHIFT + TAB (De-indentazione 4 Spazi) ---
        elif key == Qt.Key.Key_Backtab or (key == Qt.Key.Key_Tab and (modifiers & Qt.KeyboardModifier.ShiftModifier)):
            cursor = self.textCursor()
            cursor.beginEditBlock()
            if cursor.hasSelection():
                start_pos = cursor.selectionStart()
                end_pos = cursor.selectionEnd()

                cursor.setPosition(start_pos)
                cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
                block = cursor.block()

                while block.isValid() and block.position() < end_pos:
                    line_text = block.text()
                    spaces_to_remove = len(line_text[:4]) - len(line_text[:4].lstrip(' '))
                    if spaces_to_remove > 0:
                        c = QTextCursor(block)
                        c.movePosition(QTextCursor.MoveOperation.StartOfLine)
                        for _ in range(spaces_to_remove):
                            c.deleteChar()
                        end_pos -= spaces_to_remove
                    block = block.next()
            else:
                cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
                line_text = cursor.block().text()
                spaces_to_remove = len(line_text[:4]) - len(line_text[:4].lstrip(' '))
                for _ in range(spaces_to_remove):
                    cursor.deleteChar()
            cursor.endEditBlock()
            return

        # --- RECUPERO STATO AUTO-CHIUSURA ---
        auto_close_attivo = True
        if hasattr(self, "owner_popup") and hasattr(self.owner_popup, "auto_close_attivo"):
            auto_close_attivo = self.owner_popup.auto_close_attivo

        # --- SMART BACKSPACE (Cancellamento a Coppia) ---
        if key == Qt.Key.Key_Backspace and auto_close_attivo:
            cursor = self.textCursor()
            if not cursor.hasSelection():
                pos = cursor.position()
                doc_text = self.toPlainText()
                if 0 < pos < len(doc_text):
                    left_char = doc_text[pos - 1]
                    right_char = doc_text[pos]
                    coppie = {'(': ')', '[': ']', '{': '}', '"': '"', "'": "'"}
                    if coppie.get(left_char) == right_char:
                        cursor.deleteChar()
                        cursor.deletePreviousChar()
                        return

        # --- GESTIONE AUTO-CHIUSURA E SMART OVERTYPE ---
        coppie = {'(': ')', '[': ']', '{': '}', '"': '"', "'": "'"}
        chiusure = {')', ']', '}', '"', "'"}

        if auto_close_attivo and text and (text in coppie or text in chiusure):
            cursor = self.textCursor()
            doc_text = self.toPlainText()
            pos = cursor.position()

            next_char = doc_text[pos:pos + 1] if pos < len(doc_text) else ""
            text_before = doc_text[:pos]

            if text in ('"', "'") and text_before.endswith(text * 2):
                cursor.insertText(text + (text * 3))
                cursor.movePosition(QTextCursor.MoveOperation.Left, QTextCursor.MoveMode.MoveAnchor, 3)
                self.setTextCursor(cursor)
                return

            if text in chiusure and next_char == text and not cursor.hasSelection():
                cursor.movePosition(QTextCursor.MoveOperation.Right)
                self.setTextCursor(cursor)
                return

            if text in coppie and not cursor.hasSelection():
                chiusura = coppie[text]
                cursor.insertText(text + chiusura)
                cursor.movePosition(QTextCursor.MoveOperation.Left)
                self.setTextCursor(cursor)
                return

        super().keyPressEvent(event)

