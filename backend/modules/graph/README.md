# GRAPH_LOGIC
One-sentence pitch: A NetworkX-powered analysis engine that converts SQLite data into a structured JSON graph.

### Why this tool exists
Raw SQL tables are difficult for UI libraries to visualize. GRAPH_LOGIC acts as a transformer that builds a mathematical model of your codebase, detects architectural flaws like circular imports, and exports a standardized JSON format ready for React or D3.

### API Reference
* `sync_from_db()`: Refreshes the internal NetworkX model from SQLite.
* `analyze()`: Returns a report on cycles, hubs (highly depended-on files), and orphans.
* `export_json(path)`: Saves the graph in a Node-Link format.

### Features
* **Cycle Detection:** Identifies A -> B -> A dependency loops.
* **NetworkX Integration:** Uses industry-standard graph algorithms.
* **UI-Ready Export:** JSON structure is optimized for React Flow and D3.js.

### Installation
1. `pip install networkx`
2. Ensure `STORAGE_TOOL` is configured and populated.