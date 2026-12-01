import re
from applicazioni.tabelle.engine.parser import prepara_formula_per_esecuzione, coord_in_indici


class IDEEvaluationMixin:
    """Mixin per la valutazione della formula in memoria, evidenziazione delle celle e aggiornamento dell'Ispettore Formula."""

    def _pulisci_evidenziazioni_precedenti(self):
        """Svuota la lista delle celle evidenziate e aggiorna la grafica senza toccare i dati reali."""
        self.grid_widget.celle_evidenziate_ide = []
        self.grid_widget.viewport().update()

    def _evidenzia_e_scorri_celle(self, testo_formula):
        """Aggiorna le coordinate nella griglia espandendo gli intervalli completi (es. A2:B5)."""
        nuove_coordinate = []
        ultimo_item_valido = None

        # 1. Trova ed espande gli intervalli con il due punti (es. A2:B5)
        matches_range = re.findall(r'\b([A-Za-z]+\d+):([A-Za-z]+\d+)\b', testo_formula)
        percorso_range_celle = set()

        for start_coord, end_coord in matches_range:
            r1, c1 = coord_in_indici(start_coord)
            r2, c2 = coord_in_indici(end_coord)
            
            min_r, max_r = min(r1, r2), max(r1, r2)
            min_c, max_c = min(c1, c2), max(c1, c2)

            for r in range(min_r, max_r + 1):
                for c in range(min_c, max_c + 1):
                    if 0 <= r < self.grid_widget.rowCount() and 0 <= c < self.grid_widget.columnCount():
                        nuove_coordinate.append((r, c))
                        percorso_range_celle.add((r, c))
                        item = self.grid_widget.item(r, c)
                        if item:
                            ultimo_item_valido = item

        # 2. Trova le celle singole escludendo quelle già catturate dagli intervalli
        matches_singole = re.findall(r'\b([A-Za-z]+)(\d+)\b', testo_formula)
        for col_str, row_str in matches_singole:
            coord_full = f"{col_str}{row_str}"
            r, c = coord_in_indici(coord_full)
            if (r, c) not in percorso_range_celle:
                if 0 <= r < self.grid_widget.rowCount() and 0 <= c < self.grid_widget.columnCount():
                    nuove_coordinate.append((r, c))
                    item = self.grid_widget.item(r, c)
                    if item:
                        ultimo_item_valido = item

        self.grid_widget.celle_evidenziate_ide = nuove_coordinate
        self.grid_widget.viewport().update()

        if self.grid_widget._ide_auto_scroll_globale and ultimo_item_valido:
            self.grid_widget.scrollToItem(ultimo_item_valido, self.grid_widget.ScrollHint.EnsureVisible)

    def toggle_espansione_verticale_calcoli(self):
        """Alterna l'espansione in altezza al 100% nascondendo le altre card."""
        if not hasattr(self, "card_risultato"):
            return
        
        espansa = getattr(self, "_calcoli_espansa_v", False)
        self._calcoli_espansa_v = not espansa

        for key, widget in self.dizionario_cards.items():
            if key != "risultato":
                widget.setVisible(not self._calcoli_espansa_v and self.grid_widget._ide_cards_visibilita.get(key, True))

    def toggle_espansione_orizzontale_calcoli(self):
        """Apre il terzo pannello a 3 colonne, ripristinando le card centrali ed ancorando il testo in alto a sinistra."""
        from PyQt6.QtCore import Qt

        espansa = getattr(self, "_calcoli_espansa_h", False)
        self._calcoli_espansa_h = not espansa

        if self._calcoli_espansa_h:
            # 1. Resetta lo stato di espansione verticale
            self._calcoli_espansa_v = False
            
            # 2. Ripristina la visibilità delle 3 card centrali (Canonica, Guida, Commenti)
            if hasattr(self, "dizionario_cards"):
                for key, widget in self.dizionario_cards.items():
                    if key != "risultato":
                        widget.setVisible(self.grid_widget._ide_cards_visibilita.get(key, True))

            # 3. Nasconde la card dei calcoli centrale e mostra la card estesa nel terzo pannello
            self.card_risultato.hide()
            if hasattr(self, "card_risultato_estesa"):
                if self.splitter.indexOf(self.card_risultato_estesa) == -1:
                    self.splitter.addWidget(self.card_risultato_estesa)
                self.card_risultato_estesa.show()

                # 4. Anpora l'allineamento del testo in ALTO A SINISTRA
                if hasattr(self.card_risultato_estesa, "lbl_contenuto"):
                    self.card_risultato_estesa.lbl_contenuto.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

                # Collega il pulsante di chiusura per ripristinare la vista standard
                if hasattr(self.card_risultato_estesa, "btn_chiudi"):
                    try:
                        self.card_risultato_estesa.btn_chiudi.clicked.disconnect()
                    except Exception:
                        pass
                    self.card_risultato_estesa.btn_chiudi.clicked.connect(self.toggle_espansione_orizzontale_calcoli)

            self.splitter.setSizes([300, 220, 260])
            self.resize(max(self.width(), 820), self.height())
        else:
            # Ripristina la vista standard a 2 colonne
            if hasattr(self, "card_risultato_estesa"):
                self.card_risultato_estesa.hide()
            self.card_risultato.show()
            
            # Garantisce la visibilità delle card centrali
            if hasattr(self, "dizionario_cards"):
                for key, widget in self.dizionario_cards.items():
                    if key != "risultato":
                        widget.setVisible(self.grid_widget._ide_cards_visibilita.get(key, True))

            self.splitter.setSizes([320, 240])

        self._on_testo_modificato()

    def _evidenzia_sintassi_html(self, testo: str) -> str:
        """Applica la formattazione cromaticamente equivalente a VS Code Light per il testo visivo delle card."""
        if not testo:
            return ""

        prefisso_uguale = ""
        if testo.startswith("<b>=</b> "):
            prefisso_uguale = "<b>=</b> "
            testo = testo[len("<b>=</b> "):]

        # Escape dei caratteri special HTML per evitare conflitti con i confronti (<, >)
        testo_escaped = testo.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

        # Tokenizzatore per sintassi (Stringhe, Funzioni, Celle, Numeri, Commenti)
        pattern = r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')|(\b[A-Za-z_][A-Za-z0-9_]*(?=\s*\())|(\b[A-Za-z]+\d+(?::[A-Za-z]+\d+)?\b)|(\b\d+(?:\.\d+)?\b)|(#.*)'

        def _sostituisci(match):
            stringa, funzione, cella, numero, commento = match.groups()

            if stringa:
                return f'<span style="color: #A31515;">{stringa}</span>'
            elif funzione:
                return f'<span style="color: #795E26; font-weight: bold;">{funzione}</span>'
            elif cella:
                return f'<span style="color: #00108E; font-weight: bold;">{cella}</span>'
            elif numero:
                return f'<span style="color: #098658;">{numero}</span>'
            elif commento:
                return f'<span style="color: #008000; font-style: italic;">{commento}</span>'
            return match.group(0)

        risultato = re.sub(pattern, _sostituisci, testo_escaped)
        return prefisso_uguale + risultato

    def _on_testo_modificato(self):
        """Valuta la formula IN MEMORIA e applica l'evidenziazione di sintassi cromaticamente uniforme alle card."""
        testo = self.editor.toPlainText()
        
        if not testo.startswith("="):
            self.chiudi_senza_salvare()
            return

        self._adatta_dimensioni_dinamiche()

        # 0. Pulizia degli artefatti grafici (dirty pixels)
        if hasattr(self, "splitter") and self.splitter:
            if self.splitter.layout():
                self.splitter.layout().invalidate()
            self.splitter.update()

        if hasattr(self, "dizionario_cards"):
            for card_widget in self.dizionario_cards.values():
                card_widget.update()

        self._evidenzia_e_scorri_celle(testo)

        pos_cursore = self.editor.textCursor().position()

        # 1. Esecuzione del motore di calcolo AL 100% PURO in Inglese Canonico
        testo_puro = testo.replace("|", "")
        info = prepara_formula_per_esecuzione(
            testo_puro, 
            lingua_utente=self.grid_widget.lingua_utente, 
            grid_widget=self.grid_widget
        )

        # Traduzione speculare riga per riga per la card Canonica EN
        righe_orig = testo.split("\n")
        righe_canoniche = []

        for riga in righe_orig:
            if not riga.strip():
                righe_canoniche.append(riga)
                continue

            riga_trimmed = riga.lstrip()
            indentazione = riga[:len(riga) - len(riga_trimmed)]

            riga_da_tradurre = riga_trimmed if riga_trimmed.startswith("=") else f"={riga_trimmed}"
            info_riga = prepara_formula_per_esecuzione(
                riga_da_tradurre.replace("|", ""),
                lingua_utente=self.grid_widget.lingua_utente,
                grid_widget=self.grid_widget
            )

            tradotta = info_riga.get("formula_canonica_en", "")
            if not riga_trimmed.startswith("=") and tradotta.startswith("="):
                tradotta = tradotta[1:]

            righe_canoniche.append(f"{indentazione}{tradotta}")

        formula_canonica_speculare = "\n".join(righe_canoniche)
        
        # Stile HTML e Marker temporaneo per il cursore IDE
        CURSOR_HTML = '<span style="color: #1d4ed8; background-color: #93c5fd; font-weight: bold; font-size: 11pt;">|</span>'
        MARKER = "\uE000"

        # Indice relativo del cursore rispetto alla formula canonica
        idx_cursore = max(0, pos_cursore - 1)

        # Inserisce il marker del cursore nella Canonica EN prima della formattazione
        if idx_cursore <= len(formula_canonica_speculare):
            canonica_con_marker = formula_canonica_speculare[:idx_cursore] + MARKER + formula_canonica_speculare[idx_cursore:]
        else:
            canonica_con_marker = formula_canonica_speculare + MARKER

        # Evidenzia la sintassi e converte il marker in HTML
        canonica_html = self._evidenzia_sintassi_html(canonica_con_marker)
        canonica_html = canonica_html.replace(MARKER, CURSOR_HTML).replace("\n", "<br>")

        # 1A. Coordinata Cella (Calcolata e ridimensionata solo all'apertura o al cambio cella)
        if hasattr(self, "badge_cella") and getattr(self, "item", None):
            r = self.item.row()
            c = self.item.column()
            col_str = ""
            temp_c = c
            while temp_c >= 0:
                col_str = chr(65 + (temp_c % 26)) + col_str
                temp_c = (temp_c // 26) - 1
            coord_str = f"{col_str}{r + 1}"

            if self.badge_cella.text() != coord_str:
                self.badge_cella.setText(coord_str)

        # 1B. Banner Risultato Calcolo
        val_calc = info.get('valore_calcolato', '—')
        self.badge_risultato.setText(f"= {val_calc}")
        
        # 2. Card Canonica EN con evidenziazione sintattica
        if hasattr(self, "card_canonica"):
            self.card_canonica.lbl_contenuto.setText(canonica_html)

        # 3. Card Commenti
        if hasattr(self, "card_commenti"):
            self.card_commenti.set_testo(info['commenti'] or "Nessuno")

        # 4. Card Calcoli con evidenziazione sintattica e posizionamento del cursore
        if hasattr(self, "card_risultato"):
            if not hasattr(self.card_risultato, "_espansioni_collegate"):
                if hasattr(self.card_risultato, "btn_expand_v"):
                    self.card_risultato.btn_expand_v.clicked.connect(self.toggle_espansione_verticale_calcoli)
                if hasattr(self.card_risultato, "btn_expand_h"):
                    self.card_risultato.btn_expand_h.clicked.connect(self.toggle_espansione_orizzontale_calcoli)
                self.card_risultato._espansioni_collegate = True

            passaggi = info.get("passaggi_calcolo", [])
            snippet_prima_cursore = formula_canonica_speculare[max(0, idx_cursore - 6):idx_cursore].lstrip()
            
            passaggi_html = []
            for p in passaggi:
                if p.startswith("<b>=</b> "):
                    prefisso = "<b>=</b> "
                    corpo = p[len("<b>=</b> "):]
                else:
                    prefisso = ""
                    corpo = p

                target_idx = -1
                if snippet_prima_cursore:
                    idx_trovato = corpo.find(snippet_prima_cursore)
                    if idx_trovato != -1:
                        target_idx = idx_trovato + len(snippet_prima_cursore)

                if target_idx == -1:
                    ratio = idx_cursore / max(1, len(formula_canonica_speculare))
                    target_idx = int(ratio * len(corpo))
                    target_idx = max(0, min(len(corpo), target_idx))

                # Inserzione del marker e formattazione con sintassi colorata
                corpo_con_marker = corpo[:target_idx] + MARKER + corpo[target_idx:]
                p_html = self._evidenzia_sintassi_html(prefisso + corpo_con_marker)
                p_html = p_html.replace(MARKER, CURSOR_HTML).replace("\n", "<br>")

                if "\n" in corpo:
                    p_html += "<br>"

                passaggi_html.append(p_html)

            str_calcoli = "<br>".join(passaggi_html) if passaggi_html else str(info['valore_calcolato'])

            if getattr(self, "_calcoli_espansa_h", False) and hasattr(self, "card_risultato_estesa"):
                self.card_risultato_estesa.set_testo(str_calcoli)
            else:
                self.card_risultato.set_testo(str_calcoli)

        # 5. Card Guida Argomento
        if hasattr(self, "card_guida"):
            self.card_guida.aggiorna_guida(testo_puro, min(pos_cursore, len(testo_puro)))

        self._aggiorna_posizioni_popup_suggerimenti()



