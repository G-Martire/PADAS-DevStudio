from PyQt6.QtWidgets import QTableView, QAbstractItemView, QTableWidgetItem
from PyQt6.QtGui import QKeySequence, QUndoStack, QShortcut
from PyQt6.QtCore import Qt

from applicazioni.tabelle.ui.comandi.ridimensiona import GestoreRidimensionamento
from applicazioni.tabelle.ui.comandi.formattazione import DelegateBordi
from applicazioni.tabelle.ui.comandi.blocca import GestoreBlocchi

from applicazioni.tabelle.ui.grid.undo_commands import ModificaCellaCommand
from applicazioni.tabelle.ui.grid.events import GridEventsMixin
from applicazioni.tabelle.ui.grid.toolbar import crea_bottone_merge, crea_gruppo_allineamenti

from .model import PadasTableModel
from .headers_events import HeaderMultilivelloEditabile
from .overlay_events import PadasStickyOverlay
from .grid_bridges import GridBridgesMixin
from .grid_events_header import GridEventsHeaderMixin


class PadasGridNativa(GridBridgesMixin, GridEventsHeaderMixin, GridEventsMixin, QTableView):
    """Griglia Desktop Nativa basata su QTableView e PadasTableModel."""

    def __init__(self, rows=1000, cols=26, parent=None):
        super().__init__(parent)

        self.model_dati = PadasTableModel(rows, cols, self)
        self.setModel(self.model_dati)

        self.cella_inizio_drag = None
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectItems)

        self.horizontalHeader().sectionClicked.connect(self._on_horizontal_header_clicked)
        self.verticalHeader().sectionClicked.connect(self._on_vertical_header_clicked)

        self.horizontalHeader().setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.verticalHeader().setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

        self.horizontalHeader().customContextMenuRequested.connect(self._menu_header_orizzontale)
        self.verticalHeader().customContextMenuRequested.connect(self._menu_header_verticale)

        self.horizontalScrollBar().valueChanged.connect(lambda *args: (
            self.overlay_corner.update(),
            self.horizontalHeader().viewport().update()
        ))
        self.verticalScrollBar().valueChanged.connect(lambda *args: (
            self.overlay_corner.update(),
            self.verticalHeader().viewport().update()
        ))

        self.undo_stack = QUndoStack(self)
        self.setShowGrid(False)
        self.setItemDelegate(DelegateBordi(self))

        self.setHorizontalHeader(HeaderMultilivelloEditabile(Qt.Orientation.Horizontal, self))
        self.setVerticalHeader(HeaderMultilivelloEditabile(Qt.Orientation.Vertical, self))

        self.verticalHeader().setDefaultSectionSize(22)
        self.horizontalHeader().setDefaultSectionSize(100)

        self.horizontalHeader().show()
        self.verticalHeader().show()

        self.overlay_corner = PadasStickyOverlay(self)
        self.overlay_corner.hide()

        self._ide_drag_start = None
        self.gestore_resize = GestoreRidimensionamento(self)
        self.gestore_blocchi = GestoreBlocchi(self)

        self._valore_precedente = ""
        self._ultimo_invio_tempo = 0
        self.lingua_utente = "it"

        self._interazione_mouse = False
        self.celle_evidenziate_ide = []

        self.setMouseTracking(True)
        self.popup_nota_attivo = None
        self.popup_ide_attivo = None
        self.last_hover_cell = None

        # Scorciatoie
        self.shortcut_undo = QShortcut(QKeySequence("Ctrl+Z"), self)
        self.shortcut_undo.activated.connect(self.undo_stack.undo)

        self.shortcut_redo = QShortcut(QKeySequence("Ctrl+Y"), self)
        self.shortcut_redo.activated.connect(self.undo_stack.redo)

        self.shortcut_redo_alt = QShortcut(QKeySequence("Ctrl+Shift+Z"), self)
        self.shortcut_redo_alt.activated.connect(self.undo_stack.redo)

        self.shortcut_salva = QShortcut(QKeySequence("Ctrl+S"), self)
        self.shortcut_salva.activated.connect(self._invia_segnale_salva)

        self.shortcut_seq_nota = QShortcut(QKeySequence("Alt+I, N"), self)
        self.shortcut_seq_nota.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_seq_nota.activated.connect(self._apri_editor_nota)

        self.shortcut_dir_nota = QShortcut(QKeySequence("Alt+N"), self)
        self.shortcut_dir_nota.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self.shortcut_dir_nota.activated.connect(self._apri_editor_nota)

    def selectionChanged(self, selected, deselected):
        super().selectionChanged(selected, deselected)
        self.viewport().update()

    def _crea_bottone_merge(self):
        return crea_bottone_merge(self)

    def _crea_gruppo_allineamenti(self):
        return crea_gruppo_allineamenti(self)

    def _invia_segnale_salva(self):
        from applicazioni.tabelle.ui.menu import salva_file
        lettere_colonne = [chr(i) for i in range(ord('A'), ord('Z') + 1)]
        salva_file(self, lettere_colonne)

    def _apri_popup_ide(self, item):
        if hasattr(self, "popup_ide_attivo") and self.popup_ide_attivo:
            try:
                self.popup_ide_attivo.hide()
                self.popup_ide_attivo.close()
            except Exception:
                pass
            self.popup_ide_attivo = None

        from applicazioni.tabelle.ui.comandi.ide.controller import PopupFormuleIDEWidget
        self.popup_ide_attivo = PopupFormuleIDEWidget(item, self)
        self.popup_ide_attivo.show()
        self.popup_ide_attivo.editor.setFocus()

    def _on_cell_changed(self, row, col):
        if self.signalsBlocked():
            return

        item = self.item(row, col)
        valore_testo = item.text() if item else ""

        if valore_testo != self._valore_precedente:
            cmd = ModificaCellaCommand(self, row, col, self._valore_precedente, valore_testo)
            self.blockSignals(True)
            try:
                self.undo_stack.push(cmd)
            finally:
                self.blockSignals(False)

            self._valore_precedente = valore_testo
            self._aggiorna_ricalcolo_globale()

    def _apri_editor_nota(self, item=None):
        if not item:
            r, c = self.currentRow(), self.currentColumn()
            if r < 0 or c < 0:
                return
            item = self.item(r, c)
            if not item:
                item = QTableWidgetItem()
                self.setItem(r, c, item)

        if self.popup_nota_attivo:
            self.popup_nota_attivo.close()

        from applicazioni.tabelle.ui.comandi.note import PopupNotaWidget
        self.popup_nota_attivo = PopupNotaWidget(item, self, modalita_lettura=False)
        rect_cell = self.visualItemRect(item)
        pos_global = self.viewport().mapToGlobal(rect_cell.topRight())
        self.popup_nota_attivo.move(pos_global.x() + 5, pos_global.y())

        def _al_chiusura(ev):
            if self.popup_nota_attivo:
                self.popup_nota_attivo.salva_nota_su_item()
            self.viewport().update()

        self.popup_nota_attivo.closeEvent = _al_chiusura
        self.popup_nota_attivo.show()
        self.popup_nota_attivo.editor.setFocus()

    def _elimina_nota(self, item):
        if item and item.data(106):
            from applicazioni.tabelle.ui.comandi.note import CambiaNotaCommand
            self.undo_stack.push(CambiaNotaCommand(self, item, item.data(106), None))
            self.viewport().update()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "overlay_corner") and self.overlay_corner:
            self.overlay_corner.sync_with_grid()
        if hasattr(self, "gestore_blocchi") and self.gestore_blocchi:
            self.gestore_blocchi._on_scroll(self.verticalScrollBar().value())

    def updateGeometries(self):
        super().updateGeometries()
        if hasattr(self, "overlay_corner") and self.overlay_corner:
            self.overlay_corner.sync_with_grid()

    def mousePressEvent(self, event):
        pos = event.pos()
        r = self.rowAt(pos.y())
        c = self.columnAt(pos.x())
        if r >= 0 and c >= 0:
            self.cella_inizio_drag = (r, c)
        super().mousePressEvent(event)

