from applicazioni.tabelle.ui.comandi.undo_stack import ModificaCellaCommand, CaricaStatoGrigliaCommand
from applicazioni.tabelle.ui.comandi.ridimensiona import GestoreRidimensionamento
from applicazioni.tabelle.ui.comandi.copia_incolla import copia_negli_appunti, copia_riferimenti_negli_appunti, incolla_da_appunti
from applicazioni.tabelle.ui.comandi.cancella import cancella_celle_selezionate
from applicazioni.tabelle.ui.comandi.formattazione import (
    applica_colore_sfondo,
    applica_colore_testo,
    toggle_grassetto,
    applica_dimensione_font,
    calcola_prossima_dimensione,
    applica_bordi
)


