import sys, os, asyncio, webbrowser
from pathlib import Path
from fastapi import FastAPI, BackgroundTasks, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

sys.path.insert(0, str(Path(__file__).parent.parent))

import backend.settings as app_settings
from backend.state import trigger_abort, reset_abort
from backend.socket_manager import manager
from backend.modules.scanner.indexer import scan_files
from backend.modules.middleware.orchestrator import SyncOrchestrator
from backend.modules.linker.core import LinkerCore
from backend.modules.graph.generator import GraphGenerator
from backend.modules.analysis.orchestrator import AnalysisAgent
from backend.modules.storage.manager import StorageManager

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True: await websocket.receive_text()
    except WebSocketDisconnect: manager.disconnect(websocket)

@app.get("/settings")
def get_settings(): return app_settings.global_settings

@app.post("/settings")
def update_settings(new_settings: app_settings.AppSettings):
    app_settings.global_settings = new_settings
    app_settings.save_settings(new_settings)
    return {"status": "updated"}

@app.post("/scan")
async def run_scan():
    trigger_abort()
    await manager.broadcast("--- STOPPING PREVIOUS TASKS ---")
    await asyncio.sleep(0.5); reset_abort()
    
    path = app_settings.global_settings.current_project_path
    if not os.path.exists(path): raise HTTPException(404, "Project path not found")
    await manager.broadcast(f"--- STARTING SCAN: {path} ---")

    db = StorageManager()
    if db.get_active_project_path() != path:
        db.clear_database(); db.set_active_project_path(path)
        await manager.broadcast("New project detected. Clearing Database...")

    # Run blocking scan in thread
    files = await asyncio.to_thread(scan_files, path, app_settings.global_settings.allowed_extensions, app_settings.global_settings.blacklist_dirs)
    await manager.broadcast(f"Step 1: Scanned {len(files)} files.")

    # Run blocking sync in thread
    report = await asyncio.to_thread(SyncOrchestrator(path).sync_file_list, files)
    if report['processed'] or report['errors']:
        await manager.broadcast(f"Step 2: Updates: {report['processed']}. Errors: {len(report['errors'])}")
    
    # Run blocking linker in thread
    linker_res = await asyncio.to_thread(LinkerCore("codebase_graph.db", path).run)
    links = linker_res['links']
    await manager.broadcast(f"Step 3: Refreshed dependencies. ({links} links)")

    # Run blocking graph generation in thread
    generator = GraphGenerator("codebase_graph.db")
    await asyncio.to_thread(generator.sync_from_db)
    await asyncio.to_thread(generator.export_json, "frontend/public/graph.json")
    
    await manager.broadcast("--- GRAPH GENERATION COMPLETE ---")
    return {"status": "complete", "files_found": len(files)}

@app.post("/analyze")
async def trigger_analysis(bt: BackgroundTasks):
    if not app_settings.global_settings.use_llm: return {"status": "skipped"}
    
    async def worker():
        await manager.broadcast("--- AGENT STARTED ---")
        loop = asyncio.get_running_loop()
        # Run heavy blocking analysis in a thread to not block the event loop
        agent = await asyncio.to_thread(AnalysisAgent, app_settings.global_settings.current_project_path, "codebase_graph.db", loop)
        await asyncio.to_thread(agent.analyze_entities)
        await asyncio.to_thread(agent.analyze_files)
        await asyncio.to_thread(agent.analyze_connections)
        
        # Generator also has heavy IO
        gen = await asyncio.to_thread(GraphGenerator, "codebase_graph.db")
        await asyncio.to_thread(gen.sync_from_db)
        await asyncio.to_thread(gen.export_json, "frontend/public/graph.json")
        
        await manager.broadcast("--- AGENT FINISHED ---")

    bt.add_task(worker)
    return {"status": "started"}

@app.post("/analyze_target")
async def analyze_target(payload: dict):
    if not app_settings.global_settings.use_llm: return {"status": "skipped"}
    loop = asyncio.get_running_loop()
    
    # Run synchronously (blocking) so frontend waits
    await asyncio.to_thread(
        _run_analysis_target,
        payload,
        loop
    )
    return {"status": "complete"}

def _run_analysis_target(payload, loop):
    # Wrapper to unpack and run
    agent = AnalysisAgent(app_settings.global_settings.current_project_path, "codebase_graph.db", loop)
    agent.analyze_single(
        payload.get('id'), 
        payload.get('type'), 
        payload.get('extra', {})
    )

@app.post("/details")
def get_details(payload: dict):
    db = StorageManager()
    target_type = payload.get('type')
    target_id = payload.get('id')
    
    if target_type == 'connection':
        extra = payload.get('extra', {})
        return db.get_link_details(
            extra.get('source_id'), extra.get('target_id'), 
            extra.get('source_ent'), extra.get('target_ent')
        ) or {}
    else:
        return db.get_node_details(target_id, target_type) or {}

@app.post("/open")
def open_file(payload: dict):
    path = payload.get("path")
    if not path:
        return {"status": "error", "message": "No path provided"}

    import subprocess
    
    # Handle :: split for entities to get the file path
    if "::" in path:
        path = path.split("::")[0]

    full_path = os.path.join(
        app_settings.global_settings.current_project_path,
        path
    )
    
    print(f"DEBUG: Attempting to open: {full_path}")

    if not os.path.exists(full_path):
        print(f"DEBUG: File not found: {full_path}")
        return {"status": "error", "message": "File not found"}

    try:
        # If it's a web file, open in default browser
        if full_path.endswith((".html", ".htm")):
            webbrowser.open(f"file://{os.path.abspath(full_path)}")
            return {"status": "opened", "editor": "browser"}

        # Try VS Code
        if os.system(f"code -r '{full_path}'") == 0:
            return {"status": "opened", "editor": "vscode"}

        # Try Cursor
        if os.system(f"cursor '{full_path}'") == 0:
            return {"status": "opened", "editor": "cursor"}

        # Native macOS open command (most reliable fallback)
        if sys.platform == 'darwin':
            subprocess.run(['open', full_path], check=True)
            return {"status": "opened", "editor": "macos_open"}

        # Generic fallback
        webbrowser.open(full_path)
        return {"status": "opened", "editor": "system"}

    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/stop")
def stop_process():
    trigger_abort()
    return {"status": "stopped"}