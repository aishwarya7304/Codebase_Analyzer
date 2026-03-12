import sqlite3
from . import schema

class StorageManager:
    def __init__(self, db_path="codebase_graph.db"):
        self.db_path = db_path
        with sqlite3.connect(self.db_path) as conn:
            for s in [schema.CREATE_FILES_TABLE, schema.CREATE_ENTITIES_TABLE, schema.CREATE_LINKS_TABLE, schema.CREATE_META_TABLE]:
                conn.execute(s)

    def _query(self, sql, params=(), one=False, commit=False):
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.execute(sql, params)
            if commit: conn.commit()
            return cur.fetchone() if one else (cur.fetchall() if not commit else None)

    def _exec(self, sql, params=()):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(sql, params)

    def get_active_project_path(self):
        row = self._query("SELECT value FROM system_meta WHERE key='project_root'", one=True)
        return row[0] if row else None

    def set_active_project_path(self, path):
        self._exec("INSERT OR REPLACE INTO system_meta (key, value) VALUES ('project_root', ?)", (path,))

    def clear_database(self):
        with sqlite3.connect(self.db_path) as conn:
            for t in ["arrow_registry", "entity_registry", "file_registry"]: conn.execute(f"DELETE FROM {t}")
        with sqlite3.connect(self.db_path, isolation_level=None) as conn: conn.execute("VACUUM")

    def upsert_file(self, file_id, logic_hash, loc, extension):
        exist = self._query("SELECT content_hash FROM file_registry WHERE file_id = ?", (file_id,), one=True)
        if not exist or exist['content_hash'] != logic_hash:
            self._exec("INSERT OR REPLACE INTO file_registry (file_id, content_hash, loc, extension) VALUES (?, ?, ?, ?)", (file_id, logic_hash, loc, extension))
            self._exec("UPDATE arrow_registry SET description = NULL WHERE (source_id = ? OR target_id = ?) AND source_entity_id IS NULL", (file_id, file_id))
        else:
            self._exec("UPDATE file_registry SET last_updated = CURRENT_TIMESTAMP WHERE file_id = ?", (file_id,))

    def upsert_entity(self, entity_id, file_id, name, ent_type, start, end, logic_hash):
        exist = self._query("SELECT content_hash FROM entity_registry WHERE entity_id = ?", (entity_id,), one=True)
        if not exist or exist['content_hash'] != logic_hash:
            self._exec("INSERT OR REPLACE INTO entity_registry (entity_id, file_id, name, type, start_line, end_line, content_hash) VALUES (?, ?, ?, ?, ?, ?, ?)", (entity_id, file_id, name, ent_type, start, end, logic_hash))
            self._exec("UPDATE arrow_registry SET description = NULL WHERE source_entity_id = ? OR target_entity_id = ?", (entity_id, entity_id))
        else:
            self._exec("UPDATE entity_registry SET start_line = ?, end_line = ? WHERE entity_id = ?", (start, end, entity_id))

    def create_link(self, source_id, target_id, source_ent=None, target_ent=None, link_type="file_to_file"):
        self._exec("INSERT OR IGNORE INTO arrow_registry (source_id, target_id, source_entity_id, target_entity_id, link_type) VALUES (?, ?, ?, ?, ?)", (source_id, target_id, source_ent, target_ent, link_type))

    def prune_stale_files(self, active_file_ids):
        if not active_file_ids: return self.clear_database()
        placeholders = ','.join(['?'] * len(active_file_ids))
        stale = self._query(f"SELECT file_id FROM file_registry WHERE file_id NOT IN ({placeholders})", active_file_ids)
        for (fid,) in stale:
            self._exec("DELETE FROM arrow_registry WHERE source_id = ? OR target_id = ?", (fid, fid))
            self._exec("DELETE FROM entity_registry WHERE file_id = ?", (fid,))
            self._exec("DELETE FROM file_registry WHERE file_id = ?", (fid,))

    def update_description(self, target_id, description, is_entity=False):
        table, pk = ("entity_registry", "entity_id") if is_entity else ("file_registry", "file_id")
        self._exec(f"UPDATE {table} SET description = ? WHERE {pk} = ?", (description, target_id))

    def update_link_description(self, source_id, target_id, source_ent, target_ent, description):
        self._exec("UPDATE arrow_registry SET description = ? WHERE source_id=? AND target_id=? AND source_entity_id IS ? AND target_entity_id IS ?", (description, source_id, target_id, source_ent, target_ent))

    def get_files_by_status(self, status):
        return [dict(row) for row in self._query("SELECT * FROM file_registry WHERE status = ?", (status,), one=False)] or []

    def get_entities_by_file(self, file_id):
        return [dict(row) for row in self._query("SELECT * FROM entity_registry WHERE file_id = ?", (file_id,), one=False)] or []

    def get_all_entities(self):
        return [dict(row) for row in self._query("SELECT * FROM entity_registry", one=False)] or []

    def get_all_links(self):
        return [dict(row) for row in self._query("SELECT * FROM arrow_registry", one=False)] or []

    def get_description(self, target_id, is_entity=False):
        table, pk = ("entity_registry", "entity_id") if is_entity else ("file_registry", "file_id")
        row = self._query(f"SELECT description FROM {table} WHERE {pk} = ?", (target_id,), one=True)
        return row[0] if row else None

    def update_status(self, file_id, new_status):
        self._exec("UPDATE file_registry SET status = ? WHERE file_id = ?", (new_status, file_id))

    def get_summary(self):
        return {
            "files": self._query("SELECT COUNT(*) FROM file_registry", one=True)[0],
            "entities": self._query("SELECT COUNT(*) FROM entity_registry", one=True)[0],
            "links": self._query("SELECT COUNT(*) FROM arrow_registry", one=True)[0]
        }

    def get_node_details(self, node_id, node_type):
        if node_type == 'file':
            row = self._query("SELECT * FROM file_registry WHERE file_id = ?", (node_id,), one=True)
            return dict(row) if row else None
        elif node_type == 'entity':
            row = self._query("SELECT * FROM entity_registry WHERE entity_id = ?", (node_id,), one=True)
            return dict(row) if row else None
        return None

    def get_link_details(self, source_id, target_id, source_ent, target_ent):
        sql = "SELECT * FROM arrow_registry WHERE source_id=? AND target_id=? AND source_entity_id IS ? AND target_entity_id IS ?"
        row = self._query(sql, (source_id, target_id, source_ent, target_ent), one=True)
        return dict(row) if row else None