"""
Modulo per la gestione del menu principale, barra strumenti, dialogs e
operazioni di I/O (salvataggio, caricamento e gestione stato).
"""

from .barra_menu import crea_barra_menu
from .dialogs import DialogComandiRapidi, mostra_comandi_rapidi
from .stato import estrai_stato_attuale, nuovo_documento
from .salvataggio import salva_file
from .caricamento import apri_file

__all__ = [
    # UI e Barra Menu
    "crea_barra_menu",
    # Dialogs e Helpers UI
    "DialogComandiRapidi",
    "mostra_comandi_rapidi",
    # Stato della Griglia
    "estrai_stato_attuale",
    "nuovo_documento",
    # Operazioni I/O
    "salva_file",
    "apri_file",
]

