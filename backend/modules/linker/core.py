import sqlite3
from pathlib import Path
from .engine import UniversalEngine
from .resolvers import python, node_common
from backend.modules.storage.manager import StorageManager
from backend.modules.hashing.engine import get_logic_hash

class LinkerCore:
    def __init__(self, db_path="codebase_graph.db", project_root="."):
        self.db = StorageManager(db_path)
        self.engine = UniversalEngine()
        self.root = Path(project_root).resolve()
        self.resolvers = {".py": python, ".js": node_common, ".ts": node_common, ".tsx": node_common, ".jsx": node_common}
        self.SAFE_EXT = {'.py', '.js', '.ts', '.jsx', '.tsx'}

    def _qpath(self, ext, kind):
        base = "python" if ext == ".py" else ("typescript" if ext in [".ts", ".tsx"] else "javascript")
        suffix = {"entities": "_entities.scm", "calls": "_calls.scm", "imports": ".scm", "inheritance": "_inheritance.scm"}.get(kind, ".scm")
        return Path(__file__).parent / "queries" / f"{base}{suffix}"

    def run(self):
        pending = self.db.get_files_by_status("discovered")
        known = {f['file_id'] for f in self.db.get_files_by_status("discovered") + self.db.get_files_by_status("mapped")}
        links = 0

        for f in pending:
            fid, ext = f['file_id'], f['extension']
            if ext not in self.SAFE_EXT:
                self.db.update_status(fid, "mapped")
                continue

            path = self.root / fid
            if not path.exists(): continue
            raw = path.read_text(errors='ignore')
            code = raw.encode()
            
            # Reset
            with sqlite3.connect(self.db.db_path) as c:
                c.execute("DELETE FROM entity_registry WHERE file_id = ?", (fid,))
                c.execute("DELETE FROM arrow_registry WHERE source_id = ?", (fid,))

            # 1. Entities
            ents = self.engine.get_entities(ext, code, self._qpath(ext, "entities"))
            lines = raw.splitlines()
            for e in ents:
                lh = get_logic_hash("\n".join(lines[e['start']-1:e['end']]), ext)
                self.db.upsert_entity(f"{fid}::{e['name']}", fid, e['name'], e['type'], e['start'], e['end'], lh)

            # 2. Imports
            res = self.resolvers.get(ext)
            imap = {}
            for mod, remote, local in self.engine.get_imports(ext, code, self._qpath(ext, "imports")):
                t_fid = res.resolve(fid, mod, known) if res else None
                if t_fid:
                    t_eid = None
                    if remote:
                        if remote == "*":
                             # Wildcard/Namespace expansion: Read ALL entities from target
                             t_ents = self.db.get_entities_by_file(t_fid)
                             for te in t_ents:
                                 # Link directly for now
                                 # If "from x import *", local name matches remote name
                                 if local == "*": 
                                     imap[te['name']] = {"eid": te['entity_id'], "fid": t_fid}
                                 else:
                                     pass # "import * as A" not fully handled yet
                        else:
                            t_ents = self.db.get_entities_by_file(t_fid)
                            t_eid = next((x['entity_id'] for x in t_ents if x['name'] == remote), None)
                            if local:
                                imap[local] = {"eid": t_eid, "fid": t_fid}
                                
                    self.db.create_link(fid, t_fid, target_ent=t_eid)
                    links += 1

            # 3. Inheritance
            local_ents = self.db.get_entities_by_file(fid)
            deps = [l['target_id'] for l in self.db.get_all_links() if l['source_id'] == fid]

            for inh in self.engine.get_inheritance(ext, code, self._qpath(ext, "inheritance")):
                child = next((e for e in local_ents if e['name'] == inh['child']), None)
                if not child: continue
                
                # Resolve Parent
                p_eid = next((e['entity_id'] for e in local_ents if e['name'] == inh['parent']), None) # Local
                p_fid = None

                if not p_eid: 
                    found = imap.get(inh['parent'])
                    if found:
                        p_eid = found['eid']
                        p_fid = found['fid']

                if not p_eid: # Dep fallback
                    for d in deps:
                        m = next((e for e in self.db.get_entities_by_file(d) if e['name'] == inh['parent']), None)
                        if m: 
                            p_eid = m['entity_id']
                            p_fid = d
                            break
                
                if p_eid:
                    self.db.create_link(fid, p_eid.split("::")[0], source_ent=child['entity_id'], target_ent=p_eid, link_type="inheritance")
                    links += 1
                elif p_fid:
                    self.db.create_link(fid, p_fid, source_ent=child['entity_id'], target_ent=None, link_type="inheritance")
                    links += 1

            # 4. Calls
            var_types = {} # Local variable type map: var_name -> class_name
            
            # Sort items by line to process assignments before calls (usually)
            items = sorted(self.engine.get_calls(ext, code, self._qpath(ext, "calls")), key=lambda x: x['line'])
            
            for item in items:
                if item.get("type") == "assignment":
                    var_types[item['var']] = item['class']
                    continue
                
                # It's a call
                call = item
                caller = next((e for e in local_ents if e['start_line'] <= call['line'] <= e['end_line']), None)
                if not caller: continue

                t_eid = next((e['entity_id'] for e in local_ents if e['name'] == call['name']), None) # Local
                t_fid = None

                # Type Tracking Check
                if not t_eid and "." in call['name']:
                    obj, method = call['name'].rsplit(".", 1)
                    # Check if obj is a known variable
                    if obj in var_types:
                        cls_name = var_types[obj]
                        # Look for Class.method
                        # 1. Local Class
                        target_name = f"{cls_name}.{method}"
                        t_eid = next((e['entity_id'] for e in local_ents if e['name'] == target_name), None)
                        
                        # 2. Imported Class
                        if not t_eid:
                            # If Class is imported, we need to find where Class is defined
                            # imap has "UniversalEngine" -> (engine.py, UniversalEngine)
                            if cls_name in imap:
                                c_info = imap[cls_name]
                                cfid = c_info['fid']
                                ceid_root = c_info['eid'] # This is just the class ID
                                # We need Class.method in that file.
                                # The DB entities for that file are named "ClassName" and "ClassName.method"?
                                # Yes, python entities include methods.
                                # So we look for "UniversalEngine.get_entities" in engine.py
                                
                                c_ents = self.db.get_entities_by_file(cfid)
                                target_full_name = f"{cls_name}.{method}" # "UniversalEngine.get_entities"
                                found_method = next((x for x in c_ents if x['name'] == target_full_name), None)
                                if found_method:
                                    t_eid = found_method['entity_id']
                                    t_fid = cfid
                    else:
                         pass # obj not in var_types

                if not t_eid: 
                    found = imap.get(call['name'])
                    if found:
                        t_eid = found['eid']
                        t_fid = found['fid']

                if not t_eid: # Dep fallback
                     for d in deps:
                        m = next((e for e in self.db.get_entities_by_file(d) if e['name'] == call['name']), None)
                        if m: 
                            t_eid = m['entity_id']
                            t_fid = d
                            break
                
                if t_eid and t_eid != caller['entity_id']:
                    self.db.create_link(fid, t_eid.split("::")[0], source_ent=caller['entity_id'], target_ent=t_eid, link_type="entity_to_entity")
                    links += 1
                elif t_fid:
                    self.db.create_link(fid, t_fid, source_ent=caller['entity_id'], target_ent=None, link_type="entity_to_file")
                    links += 1

            self.db.update_status(fid, "mapped")

        return {"processed": len(pending), "links": links}