# ONE-LINE COMMENT: SQL definitions for the hierarchical codebase graph, including entities and semantic descriptions.

CREATE_FILES_TABLE = """
CREATE TABLE IF NOT EXISTS file_registry (
    file_id TEXT PRIMARY KEY,
    content_hash TEXT,
    loc INTEGER,
    extension TEXT,
    status TEXT DEFAULT 'discovered',
    description TEXT,
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_ENTITIES_TABLE = """
CREATE TABLE IF NOT EXISTS entity_registry (
    entity_id TEXT PRIMARY KEY,
    file_id TEXT,
    name TEXT,
    type TEXT,
    start_line INTEGER,
    end_line INTEGER,
    content_hash TEXT, -- NEW: Fingerprint of normalized code
    description TEXT,
    FOREIGN KEY (file_id) REFERENCES file_registry(file_id)
);
"""

CREATE_LINKS_TABLE = """
CREATE TABLE IF NOT EXISTS arrow_registry (
    source_id TEXT,
    target_id TEXT,
    source_entity_id TEXT DEFAULT NULL,
    target_entity_id TEXT DEFAULT NULL,
    link_type TEXT,
    description TEXT, -- NEW: Stores the LLM interpretation of the connection
    PRIMARY KEY (source_id, target_id, source_entity_id, target_entity_id, link_type)
);
"""

CREATE_META_TABLE = """
CREATE TABLE IF NOT EXISTS system_meta (
    key TEXT PRIMARY KEY,
    value TEXT
);
"""