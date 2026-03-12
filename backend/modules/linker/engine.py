import tree_sitter_python, tree_sitter_javascript, tree_sitter_typescript
from tree_sitter import Language, Parser, Query, QueryCursor
from pathlib import Path

class UniversalEngine:
    def __init__(self):
        try:
            self.langs = {
                ".py": Language(tree_sitter_python.language()),
                ".js": Language(tree_sitter_javascript.language()),
                ".jsx": Language(tree_sitter_javascript.language()),
                ".ts": Language(tree_sitter_typescript.language_typescript()),
                ".tsx": Language(tree_sitter_typescript.language_tsx())
            }
            self.parser = Parser()
        except: pass

    def _run(self, ext, code, query_path, fn):
        lang = self.langs.get(ext)
        if not lang or not Path(query_path).exists(): return []
        self.parser.language = lang
        try:
            tree = self.parser.parse(code)
            cursor = QueryCursor(Query(lang, Path(query_path).read_text()))
            return fn(cursor, tree.root_node)
        except: return []

    def get_entities(self, ext, code, qp):
        def _extract(cur, root):
            res = []
            captures = cur.captures(root)
            if "entity_name" in captures and "entity_node" in captures:
                for name, node in zip(captures["entity_name"], captures["entity_node"]):
                    final_name = name.text.decode()
                    
                    # Python Method Naming: Class.method
                    if ext == ".py" and node.type == "function_definition":
                        parent = node.parent
                        while parent:
                            if parent.type == "class_definition":
                                class_name_node = parent.child_by_field_name("name")
                                if class_name_node:
                                    final_name = f"{class_name_node.text.decode()}.{final_name}"
                                break
                            if parent.type == "function_definition": # Nested function
                                # You could handle nested functions here too if desired
                                pass
                            parent = parent.parent

                    res.append({"name": final_name, "type": node.type, "start": node.start_point[0]+1, "end": node.end_point[0]+1})
            
            # Handle Default Exports
            if "default_export" in captures:
                for node in captures["default_export"]:
                     res.append({"name": "default", "type": node.type, "start": node.start_point[0]+1, "end": node.end_point[0]+1})
            return res
        return self._run(ext, code, qp, _extract)

    def get_imports(self, ext, code, qp):
        def _extract(cur, root):
            res = []
            for _, caps in cur.matches(root):
                mod = caps.get("module", [])
                if not mod: continue
                m_text = mod[0].text.decode()
                
                # 1. Named Imports: { A } or { A as B }
                if "symbol" in caps:
                    syms = caps["symbol"]
                    aliases = caps.get("alias", []) # Optional aliases
                    
                    # If aliases are present, they must be 1:1 with symbols or handled via specific matches
                    # Tree-sitter 'matches' are per-pattern. 
                    # If pattern has both @symbol and @alias, they come together.
                    # Standard import: (import_specifier name: (identifier) @symbol alias: (identifier) @alias)
                    
                    if aliases and len(aliases) == len(syms):
                         for s, a in zip(syms, aliases):
                             res.append((m_text, s.text.decode(), a.text.decode()))
                    else:
                         # No alias or mismatch (assume simple import)
                         for s in syms:
                             res.append((m_text, s.text.decode(), s.text.decode()))

                # 2. Default Import: import A from "mod"
                elif "default_import" in caps:
                    # Remote is "default", Local is the captured identifier
                    for local in caps["default_import"]:
                        res.append((m_text, "default", local.text.decode()))
                
                # 3. Namespace Import: import * as A
                elif "namespace_import" in caps:
                     # Remote is "*", Local is identifier (Handled by Wildcard logic later?)
                     # For now, treat remote as "*"
                     for local in caps["namespace_import"]:
                         res.append((m_text, "*", local.text.decode()))
                
                # 4. Side-effect: import "mod"
                else:
                    res.append((m_text, None, None))
            return res
        return self._run(ext, code, qp, _extract)

    def get_calls(self, ext, code, qp):
        def _extract(cur, root):
            res = []
            captures = cur.captures(root)
            if "call_name" in captures and "call_node" in captures:
                for name, node in zip(captures["call_name"], captures["call_node"]):
                    res.append({"type": "call", "name": name.text.decode(), "line": node.start_point[0]+1})
            
            # Handle Assignments for Type Tracking (Python)
            if "assignment_node" in captures:
                # We need to pair var_name and type_name if they exist in valid pairs
                # captures returns list of nodes.
                # assignment_node is the container. Inside it we have var_name and type_name.
                # Iterating captures["assignment_node"] won't easily give us children.
                # Better to use cursor.matches() for this if the query is structured as a match pattern?
                # The query IS a match pattern (assignment ...).
                pass

            # Alternative approach using matches for everything in get_calls to support complex extractions
            return res

        # Rewrite to use matches for assignments
        def _extract_hybrid(cur, root):
            res = []
            
            # 1. Calls (using simple captures for speed/simplicity as before, or matches)
            # Existing calls logic relies on "call_name" capture.
            # Let's check matches.
            
            for match in cur.matches(root):
                # match is (id, capture_dict)
                caps = match[1]
                
                if "call_name" in caps:
                    # It's a call
                    name = caps["call_name"][0]
                    node = caps["call_node"][0] if "call_node" in caps else name
                    res.append({"type": "call", "name": name.text.decode(), "line": node.start_point[0]+1})
                
                elif "var_name" in caps and "type_name" in caps:
                    # It's an assignment
                    var = caps["var_name"][0]
                    typ = caps["type_name"][0]
                    res.append({"type": "assignment", "var": var.text.decode(), "class": typ.text.decode(), "line": var.start_point[0]+1})
            
            return res

        return self._run(ext, code, qp, _extract_hybrid)

    def get_inheritance(self, ext, code, qp):
        def _extract(cur, root):
            res = []
            for _, caps in cur.matches(root):
                child = caps.get("child", [])
                parent = caps.get("parent", [])
                if child and parent:
                    c_text = child[0].text.decode()
                    res.extend({"child": c_text, "parent": p.text.decode()} for p in parent)
            return res
        return self._run(ext, code, qp, _extract)