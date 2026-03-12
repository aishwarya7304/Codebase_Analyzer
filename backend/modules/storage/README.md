
---

# Storage Tool: Technical Reference
**One-line pitch:** A central Data Access Layer (DAL) for managing the codebase graph's nodes and edges via SQLite.

### Why this tool exists
To decouple code analysis logic from data persistence. By centralizing all SQL operations, we ensure schema consistency and prevent database locking issues across different modules (Scanner, Linker, UI).

---

## API Reference

### 1. `upsert_file()`
Registers or updates a file node in the graph.
*   **Input:** 
    *   `file_id` (String): Relative path/unique ID.
    *   `content_hash` (String): SHA-1 fingerprint.
    *   `loc` (Integer): Lines of code.
    *   `extension` (String): e.g., `.py`.
*   **Output:** `None`
*   **Example:**
```python
db.upsert_file("core/logic.py", "a1b2c3d4", 150, ".py")
```

### 2. `create_link()`
Draws a directed arrow (edge) between two nodes.
*   **Input:** 
    *   `source_id` (String): The file that imports.
    *   `target_id` (String): The file being imported.
    *   `link_type` (String): Optional. Defaults to `"file_to_file"`.
*   **Output:** `None`
*   **Example:**
```python
db.create_link("main.py", "utils.py", "file_to_file")
```

### 3. `get_files_by_status()`
Retrieves a batch of nodes based on their current processing state.
*   **Input:** 
    *   `status` (String): The state to filter by (e.g., `'discovered'`, `'mapped'`, `'analyzed'`).
*   **Output:** `List[Dict]` — A list of dictionaries representing file rows.
*   **Example:**
```python
pending_files = db.get_files_by_status("discovered")
# Returns: [{"file_id": "main.py", "content_hash": "...", ...}]
```

### 4. `update_status()`
Moves a node from one pipeline stage to the next.
*   **Input:** 
    *   `file_id` (String): The file to update.
    *   `new_status` (String): The target state.
*   **Output:** `None`
*   **Example:**
```python
db.update_status("main.py", "mapped")
```

### 5. `get_summary()`
Provides a high-level health check of the current graph.
*   **Input:** `None`
*   **Output:** `Dict` containing `total_nodes` and `total_edges`.
*   **Example:**
```python
stats = db.get_summary()
print(f"Graph has {stats['total_nodes']} nodes.")
```

---

## Database Schema
The tool manages two primary tables defined in `schema.py`:

| Table | Purpose | Primary Key |
| :--- | :--- | :--- |
| `file_registry` | Stores file metadata and status. | `file_id` |
| `arrow_registry` | Stores directional relationships (edges). | `(source_id, target_id, link_type)` |

---

## Installation & Setup
1. Place the `STORAGE_TOOL` directory in your project root.
2. Ensure `__init__.py` exists to allow package imports.
3. Initialize in your code:
```python
from STORAGE_TOOL.manager import StorageManager
db = StorageManager("codebase_graph.db")
```

## Architecture Notes
*   **Thread Safety:** Uses a fresh connection/context manager for every method to prevent SQLite "Database is locked" errors.
*   **Consistency:** All paths are normalized to ensure cross-platform compatibility.
*   **Extensibility:** New tables or columns can be added to `schema.py` without rewriting the `StorageManager` API methods.

---

**Next Step:** With the data layer documented, we are ready to build the **Linker**. We will use `get_files_by_status("discovered")` to pull files and `create_link()` to save the discovered imports. Should we start with the **Python Regex** patterns?