import json
import zipfile
from PyQt6.QtWidgets import QFileDialog, QMessageBox
from applicazioni.tabelle.ui.comandi.condizionale import RegolaCondizionale
from .stato import estrai_stato_attuale


def salva_file(grid, lettere_colonne):
    file_path, _ = QFileDialog.getSaveFileName(
        None, "Salva Progetto PADAS", "", "Progetto PADAS (*.padas);;JSON Files (*.json)"
    )
    if not file_path:
        return

    if not file_path.endswith('.padas') and not file_path.endswith('.json'):
        file_path += '.padas'

    dati_griglia, dict_note = estrai_stato_attuale(grid, lettere_colonne)
    
    for idx, riga in enumerate(dati_griglia):
        riga['_row_id'] = str(idx + 1)

    # Estrazione Regole Formattazione Condizionale da lista_regole_condizionali
    regole_grezze = getattr(grid, 'lista_regole_condizionali', [])
    regole_serializzate = []

    for r in regole_grezze:
        if isinstance(r, RegolaCondizionale):
            regole_serializzate.append({
                "intervallo_str": r.intervallo_str,
                "condizione": r.condizione,
                "valore": r.valore,
                "bg_hex": r.bg_hex,
                "fg_hex": r.fg_hex,
                "bold": r.bold,
                "italic": r.italic,
                "strike": r.strike
            })
        elif isinstance(r, dict):
            regole_serializzate.append(r)

    try:
        if file_path.endswith('.padas'):
            with zipfile.ZipFile(file_path, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                # 1. Salva la tabella principale
                json_tabella = json.dumps(dati_griglia, ensure_ascii=False, indent=2)
                zip_file.writestr('tabelle/tabella.json', json_tabella)

                # 2. Salva le note
                if dict_note:
                    json_note = json.dumps(dict_note, ensure_ascii=False, indent=2)
                    zip_file.writestr('tabelle/note/note.json', json_note)

                # 3. Salva la formattazione condizionale
                json_condizionale = json.dumps(regole_serializzate, ensure_ascii=False, indent=2)
                zip_file.writestr('tabelle/formattazione_condizionale.json', json_condizionale)

                # 4. Salva le regole dei blocchi e dello sticky scroll
                if hasattr(grid, "gestore_blocchi") and grid.gestore_blocchi.regole:
                    json_blocchi = json.dumps(grid.gestore_blocchi.regole, ensure_ascii=False, indent=2)
                    zip_file.writestr('tabelle/regole_blocchi.json', json_blocchi)

        else:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(dati_griglia, f, ensure_ascii=False, indent=2)

        QMessageBox.information(None, "Salvataggio", "Progetto PADAS salvato con successo!")
    except Exception as e:
        QMessageBox.critical(None, "Errore Salvataggio", f"Impossibile salvare il file: {e}")

