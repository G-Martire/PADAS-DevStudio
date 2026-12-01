from PyQt6.QtWidgets import QListWidgetItem
from PyQt6.QtCore import Qt, QSize

from applicazioni.tabelle.ui.comandi.ide.completer.data import REGISTRO_FUNZIONI, REGEX_COORDINATE


class CompleterLogic:
    """Isola l'analisi contestuale del testo, le eccezioni e i filtri di ricerca per lingua."""
    
    @staticmethod
    def verifica_eccezioni_e_token(testo: str, pos_cursore: int) -> tuple[str, bool]:
        """Scansiona il testo attorno al cursore e applica le regole di eccezione."""
        if not testo or pos_cursore < 0 or pos_cursore > len(testo):
            return "", False

        # 1. Eccezione Commenti (#, """, ''') e Stringhe ("...", '...')
        testo_prima = testo[:pos_cursore]
        if '#' in testo_prima:
            if '\n' not in testo_prima.split('#')[-1]:
                return "", False

        doppie_virg = testo_prima.count('"') - testo_prima.count('\\"')
        singole_virg = testo_prima.count("'") - testo_prima.count("\\'")
        
        if (doppie_virg % 2 != 0) or (singole_virg % 2 != 0):
            return "", False

        if '"""' in testo_prima and testo_prima.count('"""') % 2 != 0:
            return "", False
        if "'''" in testo_prima and testo_prima.count("'''") % 2 != 0:
            return "", False

        # 2. Regola dello Spazio Bianco e Parentesi
        char_sinistra = testo[pos_cursore - 1] if pos_cursore > 0 else ''
        char_destra = testo[pos_cursore] if pos_cursore < len(testo) else ''

        if char_sinistra in (' ', '(') or char_destra in (' ', '('):
            return "", False

        # 3. Estrazione token/parola toccata dal cursore
        inizio = pos_cursore
        while inizio > 0 and (testo[inizio - 1].isalnum() or testo[inizio - 1] in ['.', '_', '$']):
            inizio -= 1

        fine = pos_cursore
        while fine < len(testo) and (testo[fine].isalnum() or testo[fine] in ['.', '_', '$']):
            fine += 1

        token = testo[inizio:fine].strip()

        if not token:
            return "", False

        token_upper = token.upper()

        # 4. Eccezione Coordinata di Cella (es. A1, B12, $C$5, B3:B4)
        if REGEX_COORDINATE.match(token_upper):
            return "", False

        prefisso_filtraggio = testo[inizio:pos_cursore].upper()
        return prefisso_filtraggio, True

    @classmethod
    def popola_lista_suggerimenti(cls, list_widget, prefisso: str, modalita_lingua: str):
        """Filtra le funzioni e popola il QListWidget rispettando l'impostazione di lingua attiva."""
        list_widget.clear()

        # Modalità SOLO IT
        if modalita_lingua == "it":
            for nome_it, info in REGISTRO_FUNZIONI.items():
                if nome_it.startswith(prefisso):
                    item = QListWidgetItem(nome_it)
                    item.setData(Qt.ItemDataRole.UserRole, nome_it)
                    item.setSizeHint(QSize(0, 20))
                    list_widget.addItem(item)

        # Modalità SOLO EN (nasconde le funzioni italiane)
        elif modalita_lingua == "en":
            for nome_it, info in REGISTRO_FUNZIONI.items():
                nome_en = info["en"]
                if nome_en.startswith(prefisso):
                    item = QListWidgetItem(nome_en)
                    item.setData(Qt.ItemDataRole.UserRole, nome_en)
                    item.setSizeHint(QSize(0, 20))
                    list_widget.addItem(item)

        # Modalità IT+EN (mostra entrambe le chiavi senza duplicati, ordinate con priorità)
        else:
            inseriti = set()

            # 1. Priorità: Corrispondenze dirette in Italiano
            for nome_it, info in REGISTRO_FUNZIONI.items():
                nome_en = info["en"]
                if nome_it.startswith(prefisso):
                    etichetta = f"{nome_it} ({nome_en})" if nome_it != nome_en else nome_it
                    item = QListWidgetItem(etichetta)
                    item.setData(Qt.ItemDataRole.UserRole, nome_it)
                    item.setSizeHint(QSize(0, 20))
                    list_widget.addItem(item)
                    inseriti.add(nome_it)

            # 2. Seconda priorità: Corrispondenze in Inglese non ancora aggiunte
            for nome_it, info in REGISTRO_FUNZIONI.items():
                nome_en = info["en"]
                if nome_en.startswith(prefisso) and nome_it not in inseriti:
                    etichetta = f"{nome_en} ({nome_it})" if nome_it != nome_en else nome_en
                    item = QListWidgetItem(etichetta)
                    item.setData(Qt.ItemDataRole.UserRole, nome_en)
                    item.setSizeHint(QSize(0, 20))
                    list_widget.addItem(item)

