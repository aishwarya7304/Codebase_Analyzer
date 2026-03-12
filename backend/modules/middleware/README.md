
---

# Middleware Orchestrator: Technical Reference
**One-line pitch:** The central sync engine that fingerprints source files and coordinates data flow between the scanner and the storage layer.

### Why this tool exists
A file scanner only provides raw names, and a database only provides storage. This Middleware acts as the **Data Processor**. It handles the heavy lifting of reading file contents, generating SHA-1 signatures for change detection, and calculating code metrics (LOC).

---

## API Reference

### 1. `__init__()`
Initializes the orchestrator and links it to the storage layer.
*   **Input:** 
    *   `project_root` (String): Absolute or relative path to the codebase being scanned.
    *   `db_path` (String): Optional. Defaults to `"codebase_graph.db"`.
*   **Action:** 
    *   Normalizes the project path using `pathlib`.
    *   Instantiates the `StorageManager`.
*   **Example:**
```python
orchestrator = SyncOrchestrator(project_root="./my_actual_project")
```

### 2. `sync_file_list()`
The primary execution method. It takes a raw list of paths and performs the sync.
*   **Input:** 
    *   `file_list` (List[String]): A list of relative file paths (e.g., `['main.py', 'utils/db.py']`).
*   **Output:** `Dict` (The Sync Report)
    *   `processed` (Integer): Count of successfully hashed and stored files.
    *   `errors` (List[String]): List of specific error messages for failed files.
*   **Example:**
```python
report = orchestrator.sync_file_list(["main.py", "testing.py"])
print(report)
# Output: {'processed': 2, 'errors': []}
```

---

## Processing Logic
When `sync_file_list` is called, the Middleware performs the following steps for **each** file:

1.  **Path Resolution:** Joins the `project_root` with the `rel_path` to find the file on disk.
2.  **Safety Check:** Verifies the file exists and is readable.
3.  **Fingerprinting:** Reads the raw bytes and generates a **SHA-1 Hash**.
4.  **Metric Collection:** Splits the content into lines to calculate **LOC** (Lines of Code).
5.  **Extension Extraction:** Identifies the file type (e.g., `.py`, `.js`) for future language-specific parsing.
6.  **Database Handshake:** Calls `db.upsert_file()` to save the rich metadata.

---

## Installation & Integration
1. Ensure the `MIDDLEWARE` directory and `STORAGE_TOOL` directory are in your root project folder.
2. Create an empty `__init__.py` in the `MIDDLEWARE` folder to enable package imports.
3. **Usage Pattern:**
```python
from MIDDLEWARE.orchestrator import SyncOrchestrator

# Initialize
engine = SyncOrchestrator(".")

# Sync data
results = engine.sync_file_list(["script.py", "config.json"])
```

## Error Handling
The Middleware is designed to be **fault-tolerant**. 
*   If one file is unreadable (due to permissions) or missing, it will **not** stop the entire process. 
*   It catches the exception, logs it into the `errors` list in the return report, and continues to the next file.

---

**Next Step:** With the Middleware and Storage components fully documented and working, we move to the **Linker**. This tool will use `db.get_files_by_status("discovered")` to find files that need to be parsed for imports. 

**Should we start with the Regex logic for finding Python imports?** (e.g., `import x`, `from x import y`).