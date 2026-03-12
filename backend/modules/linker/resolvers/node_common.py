import os
from pathlib import Path

# ONE-LINE COMMENT: A multi-extension resolver that maps import strings to code, data, and asset files.

def resolve(current_file_id, import_string, known_files):
    # ONE-LINE COMMENT: Logic to match imports against a broad list of extensions including JSON, CSS, and assets.
    if import_string.startswith(('http', 'https')):
        return None
        
    current_path = Path(current_file_id)
    current_dir = current_path.parent
    clean_import = import_string.replace('\\', '/')
    
    # Handle Path Aliases (@/ -> src/ relative to project root?)
    # Heuristic: If starts with @/, try resolving from 'frontend/src' or 'src'
    if clean_import.startswith("@/"):
        # Assume project structure: frontend/src is the root for @/
        # Check if we are in frontend
        if current_file_id.startswith("frontend/"):
             # Try mapping @/ -> frontend/src/
             clean_import = "frontend/src/" + clean_import[2:]
             current_dir = Path(".") # Resolve relative to root
        else:
             # Just try removing @/ and see if it helps? Or assume src/
             clean_import = "src/" + clean_import[2:]
             current_dir = Path(".")

    # Expanded list of extensions to check
    exts_to_try = ['', '.js', '.ts', '.jsx', '.tsx', '.json', '.css', '.svg', '.html', '.png']
    
    for ext in exts_to_try:
        # Try direct file match (e.g., './config' -> 'config.json')
        # If clean_import was absolute (from alias), os.path.join ignores current_dir
        pot = os.path.normpath(os.path.join(current_dir, clean_import + ext)).replace('\\', '/').strip("./")
        if pot in known_files:
            return pot
            
        # Try directory index match (e.g., './components/Button' -> 'components/Button/index.js')
        # Only try index for code extensions
        if ext in ['', '.js', '.ts', '.jsx', '.tsx']:
            index_pot = os.path.normpath(os.path.join(current_dir, clean_import, f"index{ext}")).replace('\\', '/').strip("./")
            if index_pot in known_files:
                return index_pot
            
    return None