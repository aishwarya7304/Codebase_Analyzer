import os

DEFAULT_BLACKLIST = {
    ".git", "node_modules", "__pycache__", "venv", ".venv", "dist", "build", ".DS_Store"
}

def scan_files(project_root=".", allowed_extensions=None, blacklist=None):
    root_path = os.path.abspath(project_root)
    blocked = set(blacklist or []) | DEFAULT_BLACKLIST
    exts = {e if e.startswith(".") else f".{e}" for e in allowed_extensions} if allowed_extensions else None
    
    matches = []
    for root, dirs, files in os.walk(root_path):
        dirs[:] = [d for d in dirs if d not in blocked]
        for fname in files:
            if fname in blocked: continue
            if exts is None or os.path.splitext(fname)[1] in exts:
                matches.append(os.path.relpath(os.path.join(root, fname), start=root_path))
    return matches
