# 🚀 PADAS DevStudio

> *Hybrid spreadsheet and formula IDE with cell-based logic and visual relationship graph views.*

**PADAS DevStudio** is a developer workspace combining a spreadsheet grid, a dedicated formula IDE, and cell-based logic to build structured tables, formulas, and visual relationship views.

---

## 📌 Project Overview

- **What it is:** A modular spreadsheet and formula IDE built around a calculation engine (`engine/`), an interactive grid (`grid/`), and a dedicated formula IDE (`ui/comandi/ide/`).
- **General Purpose:** Unifies formula authoring, cell-level logic, grid editing, file persistence, and sidebar/graph inspection in a single application.
- **Core Objective:** Makes structured calculations, formula editing, and inter-cell logic easier to build, inspect, and maintain than standard spreadsheets alone.

---

## ⚡ Key Features

- **Calculation & Formula Engine (`engine/`):** Dedicated modules for `parser`, `logic`, `lookup`, `math_stats`, `text`, `date_time`, and `database` operations.
- **Formula IDE (`ui/comandi/ide/`):** Structured into `builder`, `completer`, `controller`, and `editor` components.
- **Interactive Grid & Commands (`ui/grid/`, `ui/comandi/`):** Grid rendering and undo history alongside copy/paste with reference handling, formatting tools, resizing, freezing, notes, and conditional formatting.
- **Sidebar & File Workflow (`ui/sidebar/`, `ui/menu/`):** Dockable sidebar views plus loading, saving, state management, and dialogs.

---

## 📖 Documentation & Architecture Guide

For a detailed module breakdown, directory structure, and design principles, see the technical guide:

👉 [Read the Full Technical Documentation (DOCS.md)](DOCS.md)

---

## 📦 Quick Start

### Developer Setup

```bash
git clone [https://github.com/G-Martire/PADAS-DevStudio.git](https://github.com/G-Martire/PADAS-DevStudio.git)
cd PADAS-DevStudio
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
# source .venv/bin/activate
pip install -r requirements.txt
python tabelle/tabelle.py

🔮 Roadmap & Future Developments
Formula & Logic Engine: Expand supported functions, error diagnostics, and evaluation ergonomics.

Relationship & Dependency Views: Deepen visual mapping and inspection of cell/formula dependencies.

Workflow & Automation Integrations: Connect spreadsheet/IDE workflows with external data sources and automation pipelines.

📄 License
This project is licensed under the MIT License — see the LICENSE file for details.
