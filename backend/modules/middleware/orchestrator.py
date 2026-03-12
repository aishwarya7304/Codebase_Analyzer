from pathlib import Path
from backend.modules.storage.manager import StorageManager
from backend.modules.hashing.engine import get_logic_hash

class SyncOrchestrator:
    def __init__(self, project_root, db_path="codebase_graph.db"):
        self.project_root = Path(project_root).resolve()
        self.db = StorageManager(db_path)

    def sync_file_list(self, file_list):
        results = {"processed": 0, "errors": []}
        
        for rel_path in file_list:
            abs_path = self.project_root / rel_path
            
            try:
                if not abs_path.exists():
                    results["errors"].append(f"Not found: {rel_path}")
                    continue

                content = abs_path.read_text(encoding='utf-8', errors='ignore')
                extension = abs_path.suffix.lower()

                # Logic Hash
                file_hash = get_logic_hash(content, extension)
                
                # LOC
                loc = len(content.splitlines())

                self.db.upsert_file(rel_path, file_hash, loc, extension)
                results["processed"] += 1

            except Exception as e:
                results["errors"].append(f"Failed {rel_path}: {str(e)}")

        self.db.prune_stale_files(file_list)
        return results