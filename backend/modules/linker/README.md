# LINKER: Universal Dependency Engine

**One-line pitch:** A multi-language mapping engine that converts raw source code into a persistent, high-fidelity dependency graph.

---

### Why this tool exists
Simple text-matching (Regex) fails on multi-line imports, dynamic calls, and language-specific path logic. **LINKER** solves this by using **Tree-sitter** to mathematically parse code into Abstract Syntax Trees (AST), ensuring your graph skeleton is 100% accurate regardless of coding style.

---

### System Architecture

The tool is built on a "Plug-and-Play" architecture:
*   **Queries (`/queries/*.scm`):** Language-specific search filters. These tell the engine exactly where to look for imports in the code tree.
*   **Resolvers (`/resolvers/*.py`):** The "Map makers." They handle the logic for turning a string like `../utils` into a real database `file_id`.
*   **Engine (`engine.py`):** The universal driver that loads Tree-sitter grammars and executes the search queries.
*   **Core (`core.py`):** The orchestrator. It manages the database "Work Queue," transitioning files from `discovered` to `mapped`.

---

### Data Format & Interfaces

#### **Input (Database State)**
The tool queries the `file_registry` table for all records where:
*   `status = 'discovered'`
*   `extension` matches a supported language (`.py`, `.js`, `.ts`, etc.)

#### **Output (Graph Updates)**
1.  **New Edges:** Populates `arrow_registry` with source/target pairs.
2.  **Status Transitions:** Updates `file_registry.status` to `'mapped'` upon successful parsing.

---

### Scenario Handling

| Situation | Resolver Logic | Resulting Link |
| :--- | :--- | :--- |
| **Python Standard** | `import core.auth` | `core/auth.py` |
| **Python Relative** | `from . import config` | `[current_dir]/config.py` |
| **Node.js Relative** | `import { x } from './utils'` | `utils.js` or `utils.ts` |
| **Node.js Directory**| `require('./models')` | `models/index.js` or `models/index.ts` |
| **TypeScript Type** | `import type { User } from './types'` | `types.ts` |
| **External Library**| `import os` | *Ignored (not in database registry)* |

---

### Technical Requirements
*   **Engine:** Python 3.8+
*   **Libraries:** `tree-sitter`, `tree-sitter-python`, `tree-sitter-javascript`, `tree-sitter-typescript`.
*   **Storage:** Direct integration with the `STORAGE_TOOL` SQLite database.

---

### How to Run

1.  **Sync your files** using the `Scanner` and `Middleware`.
2.  **Execute the Linker:**
```python
from LINKER.core import LinkerCore

# Automatically targets 'discovered' files in your DB
linker = LinkerCore(project_root="./my_codebase")
report = linker.run()

print(f"Processed {report['processed']} files and found {report['links_created']} edges.")
```

### Future Upgradability
The modular design allows for "Function-to-Function" mapping in Phase 2. To upgrade, simply add a `functions.scm` query and a new method in `core.py` to handle entity-level links.

---
