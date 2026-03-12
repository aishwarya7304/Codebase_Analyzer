import concurrent.futures
import asyncio
from pathlib import Path

# INTERNAL MODULE IMPORTS
from backend.modules.storage.manager import StorageManager
from backend.modules.llm import bridge
from backend.state import is_aborted
from backend.socket_manager import manager
import backend.settings as app_settings 


class AnalysisAgent:
    def __init__(self, project_root, db_path="codebase_graph.db", main_loop=None):
        self.db = StorageManager(db_path)
        self.project_root = Path(project_root).resolve()
        self.max_parallel = app_settings.global_settings.max_parallel 
        self.main_loop = main_loop 

    def log(self, msg):
        """Helper to send logs to the Console AND the Frontend WebSocket."""
        print(msg) 
        if self.main_loop:
            asyncio.run_coroutine_threadsafe(manager.broadcast(msg), self.main_loop)
        else:
            # Fallback for synchronous CLI usage or if loop not provided
            manager.send_sync(msg)

    def _get_context_prompt(self, file_id, start_line, end_line, entity_name):
        """Generates a context-aware prompt for the LLM."""
        abs_path = self.project_root / file_id
        try:
            lines = abs_path.read_text(errors='ignore').splitlines()
        except Exception:
            return "" 
            
        start_idx = max(0, start_line - 1)
        if len(lines) < 300:
            code_block = "\n".join(lines)
            focus_info = f"NOTE: Full file provided. Focus specifically on '{entity_name}' at lines {start_line}-{end_line}."
        else:
            code_block = "\n".join(lines[start_idx : end_line])
            focus_info = f"NOTE: Snippet provided for '{entity_name}' (Lines {start_line}-{end_line})."

        return (
            f"File: {file_id}\n{focus_info}\n\n"
            f"CODE:\n```\n{code_block}\n```\n\n"
            f"TASK: Summarize the responsibility of '{entity_name}' in 15 words or less."
        )

    def _run_batch(self, items, process_func, label):
        """Generic batch processor handling concurrency and logging."""
        if is_aborted(): return
        if app_settings.global_settings.analysis_strategy == 'smart':
            # self.log(f"AGENT: Smart Mode enabled. Skipping batch {label} analysis.")
            return

        total = len(items)
        if total == 0:
            self.log(f"AGENT: No new {label} to analyze.")
            return

        self.log(f"AGENT: Processing {total} {label}...")
        completed = 0
        
        def wrapper(item):
            nonlocal completed
            if is_aborted(): return
            process_func(item)
            completed += 1
            if completed % 5 == 0 or completed == total:
                percent = int((completed / total) * 100)
                self.log(f"{label.capitalize()}: {completed}/{total} ({percent}%)")

        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_parallel) as executor:
            list(executor.map(wrapper, items))

    def _regenerate_graph(self):
        """Helper to regenerate and export the graph JSON."""
        self.log("AGENT: Complete Analysis Finished. Regenerating Graph JSON...")
        from backend.modules.graph.generator import GraphGenerator
        gen = GraphGenerator(self.db.db_path)
        gen.sync_from_db()
        gen.export_json()
        # self.log("AGENT: Graph JSON Updated. UI should refresh.")

    def analyze_entities(self):
        entities = [e for e in self.db.get_all_entities() if e['description'] is None]
        self._run_batch(entities, self._analyze_entity_core, "entities")

    def _analyze_entity_core(self, ent):
        prompt = self._get_context_prompt(ent['file_id'], ent['start_line'], ent['end_line'], ent['name'])
        if prompt:
            summary = bridge.get_llm_response(prompt).strip()
            self.db.update_description(ent['entity_id'], summary, is_entity=True)

    def analyze_files(self):
        files = [f for f in self.db.get_files_by_status("mapped") if f['description'] is None]
        self._run_batch(files, self._analyze_file_core, "files")

    def _analyze_file_core(self, f):
        ents = self.db.get_entities_by_file(f['file_id'])
        ent_list = [f"- {e['name']}: {e['description'] or '(No analysis)'}" for e in ents]
        prompt = (
            f"File: {f['file_id']}\nComponents:\n" + "\n".join(ent_list) + "\n\n"
            f"TASK: Summarize the main purpose of this file in 20 words or less."
        )
        summary = bridge.get_llm_response(prompt).strip()
        self.db.update_description(f['file_id'], summary, is_entity=False)

    def analyze_connections(self):
        links = [l for l in self.db.get_all_links() if l['description'] is None]
        self._run_batch(links, self._analyze_connection_core, "connections")
        self._regenerate_graph()

    def _analyze_connection_core(self, l):
        src_desc = self.db.get_description(l['source_entity_id'] or l['source_id'], is_entity=bool(l['source_entity_id']))
        tgt_desc = self.db.get_description(l['target_entity_id'] or l['target_id'], is_entity=bool(l['target_entity_id']))
        prompt = (
            f"Source: {l.get('source_entity_id', 'File')} ({src_desc})\nTarget: {l.get('target_entity_id', 'File')} ({tgt_desc})\n"
            f"TASK: In 10 words or less, explain why the Source uses the Target."
        )
        interpretation = bridge.get_llm_response(prompt).strip()
        self.db.update_link_description(
            l['source_id'], l['target_id'], l['source_entity_id'], l['target_entity_id'], interpretation
        )

    def analyze_single(self, target_id, target_type, extra=None):
        self.log(f"AGENT: 🚀 Starting Analysis for {target_type}: {target_id}")
        try:
            if target_type == 'entity':
                ent = next((e for e in self.db.get_all_entities() if e['entity_id'] == target_id), None)
                if ent: self._analyze_entity_core(ent)
                else: self.log(f"AGENT: ❌ Entity not found: {target_id}")

            elif target_type == 'file':
                file = next((f for f in self.db.get_files_by_status("mapped") if f['file_id'] == target_id), None)
                if file: self._analyze_file_core(file)
                else: self.log(f"AGENT: ❌ File not found: {target_id}")

            elif target_type == 'connection' and extra:
                # Recursive dependency check
                # Recursive dependency check
                for ent_key, file_key in [('source_ent', 'source_id'), ('target_ent', 'target_id')]:
                    ent_id = extra.get(ent_key)
                    file_id = extra.get(file_key)
                    
                    if ent_id:
                        if not self.db.get_description(ent_id, is_entity=True):
                            self.log(f"AGENT: Analyzing Prerequisite Entity: {ent_id}...")
                            self.analyze_single(ent_id, 'entity')
                    elif file_id:
                        if not self.db.get_description(file_id, is_entity=False):
                            self.log(f"AGENT: Analyzing Prerequisite File: {file_id}...")
                            self.analyze_single(file_id, 'file')
                
                self._analyze_connection_core({
                    'source_id': extra.get('source_id'), 'target_id': extra.get('target_id'),
                    'source_entity_id': extra.get('source_ent'), 'target_entity_id': extra.get('target_ent')
                })

            self._regenerate_graph()
            self.log(f"AGENT: ✅ {target_type} Analyzed")
                
        except Exception as e:
            self.log(f"AGENT: ❌ Analysis Error: {e}")
            import traceback
            traceback.print_exc()