import os
from pathlib import Path

# ONE-LINE COMMENT: A robust Python resolver that prioritizes local directory lookups to accurately map 'from . import' style dependencies.

def resolve(current_file_id, import_string, known_files):
    # ONE-LINE COMMENT: Checks for .py modules and __init__.py packages relative to the current file and the project root.
    
    # 1. Handle Dot Counting for relative imports
    dots = 0
    for char in import_string:
        if char == '.': dots += 1
        else: break
    
    clean_import = import_string.lstrip('.')
    import_path_part = clean_import.replace('.', '/') if clean_import else ""
    
    current_path = Path(current_file_id)
    current_dir = current_path.parent
    
    # 2. Define search priority
    search_dirs = []
    if dots > 0:
        # If dots exist, Python is strictly relative
        try:
            search_dirs.append(current_path.parents[dots - 1])
        except IndexError: pass
    else:
        # If no dots, check current folder first (for 'from . import schema' style), then root
        search_dirs.append(current_dir)
        search_dirs.append(Path(""))

    # 3. Build and check candidates
    candidates = []
    for s_dir in search_dirs:
        if import_path_part:
            candidates.append(s_dir / f"{import_path_part}.py")
        candidates.append(s_dir / import_path_part / "__init__.py")

    for pot in candidates:
        # Normalize path string for database matching
        pot_str = str(pot).replace('\\', '/').strip("./")
        if pot_str in known_files:
            return pot_str
            
    return None