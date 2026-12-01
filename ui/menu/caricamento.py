import json
import zipfile
from PyQt6.QtWidgets import QFileDialog, QMessageBox, QTableWidgetItem
from PyQt6.QtCore import QSize
from applicazioni.tabelle.ui.comandi import CaricaStatoGrigliaCommand
from applicazioni.tabelle.ui.comandi.condizionale import RegolaCondizionale
from .stato import estrai_stato_attuale


def apri_file(grid, lettere_colonne):
    file_path, _ = QFileDialog.getOpenFileName(
        None, "Apri Progetto PADAS", "", "Progetto PADAS (*.padas);;JSON Files (*.json)"
    )
    if not file_path:
        return

    try:
        nuo_dati = []
        dict_note = {}
        regole_condizionali_json = []

        if file_path.endswith('.padas'):
            with zipfile.ZipFile(file_path, 'r') as zip_file:
                if 'tabelle/tabella.json' in zip_file.namelist():
                    with zip_file.open('tabelle/tabella.json') as f:
                        nuo_dati = json.load(f)
                
                if 'tabelle/note/note.json' in zip_file.namelist():
                    with zip_file.open('tabelle/note/note.json') as f:
                        dict_note = json.load(f)

                if 'tabelle/formattazione_condizionale.json' in zip_file.namelist():
                    with zip_file.open('tabelle/formattazione_condizionale.json') as f:
                        regole_condizionali_json = json.load(f)
        else:
            with open(file_path, 'r', encoding='utf-8') as f:
                nuo_dati = json.load(f)

        vec_dati, _ = estrai_stato_attuale(grid, lettere_colonne)
        vec_rows = grid.rowCount()
        nuo_rows = max(1000, len(nuo_dati))

        cmd = CaricaStatoGrigliaCommand(grid, vec_dati, nuo_dati, vec_rows, nuo_rows)
        grid.undo_stack.push(cmd)

        # 1. Ripristina Note
        if dict_note:
            col_to_idx = {col: idx for idx, col in enumerate(lettere_colonne)}
            
            for cell_key, data_nota in dict_note.items():
                col_str = ''.join([ch for ch in cell_key if ch.isalpha()])
                row_str = ''.join([ch for ch in cell_key if ch.isdigit()])
                
                if col_str in col_to_idx and row_str.isdigit():
                    c = col_to_idx[col_str]
                    r = int(row_str) - 1
                    
                    item = grid.item(r, c)
                    if not item:
                        item = QTableWidgetItem()
                        grid.setItem(r, c, item)
                    
                    val_nota = {
                        "html": data_nota.get("html", ""),
                        "size": QSize(data_nota.get("w", 260), data_nota.get("h", 160))
                    }
                    item.setData(106, val_nota)

        # 2. Ripristina le Regole e Valuta il Role 105 per ogni Cella
        grid.lista_regole_condizionali = []
        if regole_condizionali_json:
            istanze_regole = []
            for r_dict in regole_condizionali_json:
                regola = RegolaCondizionale(
                    intervallo_str=r_dict.get("intervallo_str", "A1"),
                    condizione=r_dict.get("condizione", "non_vuota"),
                    valore=r_dict.get("valore", ""),
                    bg_hex=r_dict.get("bg_hex"),
                    fg_hex=r_dict.get("fg_hex"),
                    bold=r_dict.get("bold", False),
                    italic=r_dict.get("italic", False),
                    strike=r_dict.get("strike", False)
                )
                istanze_regole.append(regola)

            grid.lista_regole_condizionali = istanze_regole

            # Applica lo stile nel Role 105
            for r in range(grid.rowCount()):
                for c in range(grid.columnCount()):
                    item = grid.item(r, c)
                    if item:
                        item.setData(105, None)

            for regola in istanze_regole:
                for r in range(grid.rowCount()):
                    for c in range(grid.columnCount()):
                        if regola.appartiene_all_intervallo(r, c):
                            item = grid.item(r, c)
                            testo = item.text() if item else ""
                            if regola.valuta(testo):
                                if not item:
                                    item = QTableWidgetItem()
                                    grid.setItem(r, c, item)
                                
                                stile = {}
                                if regola.bg_hex: stile["bg"] = regola.bg_hex
                                if regola.fg_hex: stile["fg"] = regola.fg_hex
                                if regola.bold: stile["bold"] = True
                                if regola.italic: stile["italic"] = True
                                if regola.strike: stile["strike"] = True
                                item.setData(105, stile)

        # 3. Ripristina le Regole dei Blocchi e Sticky Scroll
        if file_path.endswith('.padas'):
            with zipfile.ZipFile(file_path, 'r') as zip_file:
                if 'tabelle/regole_blocchi.json' in zip_file.namelist():
                    with zip_file.open('tabelle/regole_blocchi.json') as f:
                        regole_blocchi = json.load(f)
                        if hasattr(grid, "gestore_blocchi"):
                            grid.gestore_blocchi.svuota_regole()
                            for r_item in regole_blocchi:
                                grid.gestore_blocchi.aggiungi_regola(r_item)

        # Aggiorna la Sidebar visiva
        if hasattr(grid, "sidebar_ref") and grid.sidebar_ref:
            grid.sidebar_ref.aggiorna_lista_schede_visiva()

        # Refresh della Viewport
        grid.viewport().update()
        QMessageBox.information(None, "Apertura", "Progetto PADAS caricato con successo!")
    except Exception as e:
        QMessageBox.critical(None, "Errore Apertura", f"Impossibile aprire il file: {e}")

