# 📚 PADAS DevStudio - Technical Guide and Architecture

This document provides a detailed overview of the core modules, file organization, and design principles for **PADAS DevStudio**.

---

## ⚡ Main Features and Operations Table

Overview of the main workflows and modules across the engine, grid, formula IDE, and UI layers:

| Feature / Module | Action / Description |
| :--- | :--- |
| Formula & Calculation Engine (`engine/`) | Parses and evaluates formulas across `parser`, `logic`, `lookup`, `math_stats`, `text`, `date_time`, and `database`. |
| Formula IDE (`ui/comandi/ide/`) | Provides formula editing, UI building (`builder`), auto-completion (`completer`), and execution/event control (`controller`). |
| Interactive Grid (`ui/grid/`) | Manages the grid model, headers, overlays, virtual items, events, toolbar, and grid undo commands. |
| Editing & Formatting Commands (`ui/comandi/`) | Handles copy/paste with reference updates, formatting delegates/pickers, row/column resizing, freezing, notes, conditional formatting, and undo stack. |
| File & State Menu (`ui/menu/`) | Manages menu bar actions, file loading/saving, dialogs, and application state. |
| Sidebar (`ui/sidebar/`) | Provides dockable sidebar views, list/editor views, and selection helpers. |

---

## 🗂️ Application File Structure

```text
tabelle/
├── engine/
│   ├── database.py
│   ├── date_time.py
│   ├── logic.py
│   ├── lookup.py
│   ├── math_stats.py
│   ├── parser.py
│   └── text.py
├── ui/
│   ├── comandi/
│   │   ├── copia_incolla/
│   │   │   ├── copia.py
│   │   │   ├── incolla.py
│   │   │   └── riferimenti.py
│   │   ├── formattazione/
│   │   │   ├── actions.py
│   │   │   ├── border_menu.py
│   │   │   ├── color_picker.py
│   │   │   ├── constants.py
│   │   │   ├── delegate.py
│   │   │   ├── delegate_painter.py
│   │   │   └── editor.py
│   │   ├── ide/
│   │   │   ├── builder/
│   │   │   │   ├── cards.py
│   │   │   │   ├── popup_legenda.py
│   │   │   │   ├── sidebar.py
│   │   │   │   ├── toolbar.py
│   │   │   │   └── ui_builder.py
│   │   │   ├── completer/
│   │   │   │   ├── badge.py
│   │   │   │   ├── data.py
│   │   │   │   ├── popup.py
│   │   │   │   ├── popup_logic.py
│   │   │   │   ├── popup_view.py
│   │   │   │   └── signature.py
│   │   │   ├── controller/
│   │   │   │   ├── evaluation.py
│   │   │   │   ├── events.py
│   │   │   │   ├── main_widget.py
│   │   │   │   └── positioning.py
│   │   │   └── editor.py
│   │   ├── ridimensiona/
│   │   │   ├── cell_commands.py
│   │   │   ├── dialogs.py
│   │   │   ├── gestore.py
│   │   │   ├── menu_actions.py
│   │   │   ├── struct_commands.py
│   │   │   └── utils.py
│   │   ├── blocca.py
│   │   ├── cancella.py
│   │   ├── condizionale.py
│   │   ├── layout.py
│   │   ├── note.py
│   │   └── undo_stack.py
│   ├── grid/
│   │   ├── core/
│   │   │   ├── grid_bridges.py
│   │   │   ├── grid_events_header.py
│   │   │   ├── headers_events.py
│   │   │   ├── headers_paint.py
│   │   │   ├── main_grid.py
│   │   │   ├── model.py
│   │   │   ├── overlay_events.py
│   │   │   ├── overlay_paint.py
│   │   │   └── virtual_item.py
│   │   ├── events.py
│   │   ├── toolbar.py
│   │   └── undo_commands.py
│   ├── menu/
│   │   ├── barra_menu.py
│   │   ├── caricamento.py
│   │   ├── dialogs.py
│   │   ├── salvataggio.py
│   │   └── stato.py
│   └── sidebar/
│       ├── dock.py
│       ├── selection_helpers.py
│       ├── vista_editor.py
│       └── vista_lista.py
└── tabelle.py
```

## 🏛️ Architectural Philosophy and Design Principles

### Anti-Monolithic Modular Design

The project intentionally avoids single-file monolithic scripts. As features grow, responsibilities are organized into focused domain subpackages (`engine`, `ui/comandi/ide`, `ui/grid`, `ui/menu`, `ui/sidebar`), separating calculation logic, UI views, controllers, and commands.

### Key Benefits

- **Maintainability and Clean Architecture:** Isolating responsibilities into dedicated folders (`engine/`, `ui/comandi/`, `ui/grid/`, `ui/menu/`, `ui/sidebar/`) keeps the codebase easier to read and navigate.
- **Resource Efficiency:** Splitting features into targeted modules supports selective loading and avoids bloating a single file.
- **AI-Assisted Workflow Optimization:** Smaller, focused files keep context clear and reduce token overhead when iterating on specific features with LLMs.
- **Team Collaboration:** Clear module boundaries reduce merge conflicts and make it easier to work on isolated features without touching core files unnecessarily.
