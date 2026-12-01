from .undo_stack import ModificaCellaCommand


def cancella_celle_selezionate(grid):
    """Svuota tutte le celle selezionate registrando l'azione nell'UndoStack."""
    indexes = grid.selectedIndexes()
    if not indexes:
        return

    model = grid.model()
    grid.undo_stack.beginMacro("Cancella Celle")
    for idx in indexes:
        r, c = idx.row(), idx.column()
        vec_val = model.data(idx) or ""
        if vec_val != "":
            cmd = ModificaCellaCommand(grid, r, c, vec_val, "")
            grid.undo_stack.push(cmd)
    grid.undo_stack.endMacro()