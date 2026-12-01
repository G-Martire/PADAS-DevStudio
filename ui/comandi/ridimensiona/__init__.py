"""
Modulo per la gestione del ridimensionamento, struttura e comandi di riga/colonna.

Fornisce il controller principale GestoreRidimensionamento, i relativi comandi
di Undo/Redo, le finestre di dialogo e le funzioni di utilità.
"""

from .gestore import GestoreRidimensionamento
from .dialogs import DialogRidimensiona
from .struct_commands import (
    InserisciStrutturaCommand,
    EliminaStrutturaCommand,
    NascondiStrutturaCommand,
)
from .cell_commands import (
    CancellaContenutoCommand,
    ResetFormatoCommand,
)
from .menu_actions import mostra_menu_header, mostra_guida_tasti
from .utils import ripristina_intestazioni_colonne, _col_to_letter

__all__ = [
    # Classi principali
    "GestoreRidimensionamento",
    "DialogRidimensiona",
    # Comandi di Struttura (Undo/Redo)
    "InserisciStrutturaCommand",
    "EliminaStrutturaCommand",
    "NascondiStrutturaCommand",
    # Comandi Celle (Undo/Redo)
    "CancellaContenutoCommand",
    "ResetFormatoCommand",
    # Menu e Interfaccia
    "mostra_menu_header",
    "mostra_guida_tasti",
    # Utility
    "ripristina_intestazioni_colonne",
    "_col_to_letter",
]

