# SCANNER

Lightweight Python scanner to list project files with simple blacklist and extension filtering.

Features
- `scan_files(project_root, allowed_extensions=None, blacklist=None) -> List[str]`: convenience function returning absolute file paths.
- `ProjectIndexer`: class with same options and a `scan()` method. Supports a `verbose` flag.
- Default blacklist includes common folders: `.git`, `node_modules`, `__pycache__`, `venv`, `.venv`, `dist`, `build`, `.DS_Store`.

Usage

Import and call the helper:

```python
from SCANNER.indexer import scan_files

files = scan_files(project_root='path/to/project', allowed_extensions=['.py', '.md'], blacklist=['.env'])
for p in files:
    print(p)
```

Or use the class directly:

```python
from SCANNER.indexer import ProjectIndexer

idx = ProjectIndexer(project_root='path/to/project', allowed_extensions=['.py'], blacklist=['.env'], verbose=True)
files = idx.scan()
```

Command-line example (in this repo)

Run the example script that ships with this workspace:

```bash
python test_scanner.py
```

Configuration
- `allowed_extensions`: list of extensions including the leading dot (e.g. `['.py']`). Use `None` to include all files.
- `blacklist`: list of file or directory NAMES (not paths) to exclude in addition to the defaults.

Notes
- The scanner returns paths relative to the provided `project_root`.
- This module is intentionally small and dependency-free; extend it if you need glob patterns, size limits, or symlink handling.
