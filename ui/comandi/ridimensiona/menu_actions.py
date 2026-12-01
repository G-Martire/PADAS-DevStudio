from PyQt6.QtWidgets import QMenu, QMessageBox, QApplication
from .utils import _col_to_letter
from .struct_commands import EliminaStrutturaCommand, NascondiStrutturaCommand
from .cell_commands import CancellaContenutoCommand, ResetFormatoCommand
from .dialogs import DialogRidimensiona
from ..undo_stack import RidimensionaColonnaCommand, RidimensionaRigaCommand


def mostra_guida_tasti(parent):
    """Mostra la finestra di dialogo con le scorciatoie e la guida comandi."""
    msg = QMessageBox(parent)
    msg.setWindowTitle("Tasti Rapidi & Guida Comandi")
    msg.setIcon(QMessageBox.Icon.Information)
    msg.setText("<b>Scorciatoie e Guida Comandi Griglia:</b><br>")

    html_table = """
    <table border='1' cellspacing='0' cellpadding='6' style='border-collapse: collapse; border: 1px solid #cbd5e1; font-size: 11px;'>
      <tr style='background-color: #f1f5f9; color: #0f172a;'>
        <th align='left'><b>Comando / Azione</b></th>
        <th align='left'><b>Tasto Rapido</b></th>
        <th align='left'><b>Descrizione / Comportamento</b></th>
      </tr>
      <tr>
        <td><b>Doppio click bordo</b></td>
        <td>-</td>
        <td>Auto-fit della dimensione sul contenuto visibile.</td>
      </tr>
      <tr>
        <td><b>Trascina bordo</b></td>
        <td>-</td>
        <td>Imposta la <b>stessa dimensione</b> a tutta la selezione.</td>
      </tr>
      <tr>
        <td><b>Shift + Trascina bordo</b></td>
        <td><code>Shift</code> + Drag</td>
        <td>Ridimensionamento <b>proporzionale</b> (±Δ) su tutti gli elementi.</td>
      </tr>
      <tr>
        <td><b>Inserisci Riga/Colonna</b></td>
        <td><code>Ctrl</code> + <code>Alt</code> + <code>+</code></td>
        <td>Aggiunge N elementi sopra/a sinistra della selezione.</td>
      </tr>
      <tr>
        <td><b>Elimina Struttura</b></td>
        <td><code>Ctrl</code> + <code>-</code></td>
        <td>Rimuove fisicamente la struttura e trasla la griglia.</td>
      </tr>
      <tr>
        <td><b>Cancella Contenuto</b></td>
        <td><code>Canc</code> (Delete)</td>
        <td>Svuota i dati visibili mantenendo la formattazione grafica.</td>
      </tr>
      <tr>
        <td><b>Reset Formato & Dati</b></td>
        <td><code>Backspace</code></td>
        <td>Piallata totale: cancella testo, stili, font e colori.</td>
      </tr>
      <tr>
        <td><b>Nascondi Riga/Colonna</b></td>
        <td><code>Ctrl</code> + <code>Alt</code> + <code>0</code></td>
        <td>Nasconde alla vista le righe o colonne selezionate.</td>
      </tr>
    </table>
    """
    msg.setInformativeText(html_table)
    msg.exec()


def mostra_menu_header(gestore, pos, is_col=True):
    """Costruisce e mostra il menu contestuale per l'intestazione di riga o colonna."""
    grid = gestore.grid
    header = grid.horizontalHeader() if is_col else grid.verticalHeader()
    cliccato = header.logicalIndexAt(pos)
    if cliccato < 0:
        return

    sel_items = gestore._get_selected_columns() if is_col else gestore._get_selected_rows()
    
    # Se clicchi fuori dalla selezione attuale, seleziona solo questo elemento;
    # se clicchi dentro una selezione multipla esistente, mantieni intatta la selezione.
    if cliccato not in sel_items:
        if is_col:
            grid._on_horizontal_header_clicked(cliccato)
        else:
            grid._on_vertical_header_clicked(cliccato)
        items = [cliccato]
    else:
        items = sel_items

    count = len(items)
    min_idx, max_idx = items[0], items[-1]

    unit_sing = "colonna" if is_col else "riga"
    unit_plur = "colonne" if is_col else "righe"
    unit_lbl = unit_sing if count == 1 else unit_plur

    if count == 1:
        lbl_range_ext = ""
    else:
        if is_col:
            lbl_range_ext = f" {_col_to_letter(min_idx)} - {_col_to_letter(max_idx)}"
        else:
            lbl_range_ext = f" {min_idx + 1} - {max_idx + 1}"

    dir_1 = "a sinistra" if is_col else "sopra"
    dir_2 = "a destra" if is_col else "sotto"

    menu = QMenu(grid)

    # --- GESTIONE RIFERIMENTI ---
    from applicazioni.tabelle.ui.comandi import copia_riferimenti_negli_appunti, incolla_da_appunti
    from applicazioni.tabelle.ui.comandi.copia_incolla.riferimenti import estrai_riferimenti_da_testo

    menu.addAction("🔗 Copia Riferimenti Selezione\tCtrl+Shift+C", lambda: copia_riferimenti_negli_appunti(grid))
    
    clipboard_text = QApplication.clipboard().text() or ""
    if estrai_riferimenti_da_testo(clipboard_text):
        label_incolla = "📋 Incolla Riferimento" if count == 1 else f"📋 Incolla Riferimenti ({count} {unit_plur})"
        menu.addAction(label_incolla, lambda: (incolla_da_appunti(grid), grid._aggiorna_ricalcolo_globale()))
    
    menu.addSeparator()

    # --- INSERIMENTO ---
    lbl_ins1 = f"➕ Inserisci {count} {unit_lbl} {dir_1}" if count > 1 else f"➕ Inserisci 1 {unit_sing} {dir_1}"
    lbl_ins2 = f"➕ Inserisci {count} {unit_lbl} {dir_2}" if count > 1 else f"➕ Inserisci 1 {unit_sing} {dir_2}"
    menu.addAction(lbl_ins1, lambda: gestore._esegui_inserimento(min_idx, count, is_col, above_or_left=True))
    menu.addAction(lbl_ins2, lambda: gestore._esegui_inserimento(max_idx, count, is_col, above_or_left=False))
    menu.addSeparator()

    # --- ELIMINAZIONE, CANCELLAZIONE, RESET ---
    act_elimina = menu.addAction(f"🗑️ Elimina {unit_lbl}{lbl_range_ext}")
    act_cancella = menu.addAction(f"✕ Cancella {unit_lbl}{lbl_range_ext}")
    act_reset = menu.addAction(f"🧹 Reset formato {unit_lbl}{lbl_range_ext}")
    menu.addSeparator()

    # --- VISUALIZZAZIONE & DIMENSIONI ---
    act_nascondi = menu.addAction(f"👁️ Nascondi {unit_lbl}{lbl_range_ext}")
    act_autofit = menu.addAction("📐 Adatta al contenuto")
    act_resize = menu.addAction(f"📏 Ridimensiona {unit_lbl}{lbl_range_ext}...")
    act_blocca = menu.addAction(f"📌 Blocca / Sticky Scroll {unit_lbl}...")
    menu.addSeparator()

    # --- GUIDA ---
    act_help = menu.addAction("⌨️ Tasti Rapidi & Guida...")

    pos_global = header.mapToGlobal(pos)
    scelta = menu.exec(pos_global)

    all_rows = list(range(grid.rowCount()))
    all_cols = list(range(grid.columnCount()))
    target_rows = all_rows if is_col else items
    target_cols = items if is_col else all_cols

    if scelta == act_elimina:
        cmd = EliminaStrutturaCommand(grid, items, is_col)
        grid.undo_stack.push(cmd)
    elif scelta == act_cancella:
        cmd = CancellaContenutoCommand(grid, target_rows, target_cols)
        grid.undo_stack.push(cmd)
    elif scelta == act_reset:
        cmd = ResetFormatoCommand(grid, target_rows, target_cols)
        grid.undo_stack.push(cmd)
    elif scelta == act_nascondi:
        cmd = NascondiStrutturaCommand(grid, items, is_col, nascondi=True)
        grid.undo_stack.push(cmd)
    elif scelta == act_autofit:
        gestore._auto_fit_selezione(cliccato, is_col)
    elif scelta == act_resize:
        valori = [grid.columnWidth(c) if is_col else grid.rowHeight(c) for c in items]
        dlg = DialogRidimensiona(
            grid, f"Ridimensiona {'Colonne' if is_col else 'Righe'}", 
            f"Dimensione in pixel per {count} {unit_lbl}:", 
            valori, default_val=100 if is_col else 21
        )
        if dlg.exec() and dlg.valore_finale:
            cmd_cls = RidimensionaColonnaCommand if is_col else RidimensionaRigaCommand
            grid.undo_stack.beginMacro(f"Ridimensiona {'Colonne' if is_col else 'Righe'}")
            for item in items:
                vec_s = grid.columnWidth(item) if is_col else grid.rowHeight(item)
                if vec_s != dlg.valore_finale:
                    grid.undo_stack.push(cmd_cls(grid, item, vec_s, dlg.valore_finale))
            grid.undo_stack.endMacro()
    elif scelta == act_blocca:
        from ..blocca import DialogAggiungiBlocco
        dlg = DialogAggiungiBlocco(grid, riga_selezionata=cliccato, max_righe=grid.rowCount())
        if dlg.exec():
            dati = dlg.get_dati()
            grid.gestore_blocchi.aggiungi_regola(dati)
    elif scelta == act_help:
        mostra_guida_tasti(grid)

