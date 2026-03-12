import json
import networkx as nx
from datetime import datetime
from pathlib import Path
from backend.modules.storage.manager import StorageManager

class GraphGenerator:
    def __init__(self, db_path="codebase_graph.db"):
        self.db = StorageManager(db_path)
        self.graph = nx.MultiDiGraph()

    def sync_from_db(self):
        files = self.db.get_files_by_status("mapped")
        entities = self.db.get_all_entities()
        edges = self.db.get_all_links()
        self.graph.clear()
        
        for f in files:
            file_ents = [e for e in entities if e['file_id'] == f['file_id']]
            self.graph.add_node(f['file_id'], node_type="file", height=60+(len(file_ents)*40), **f)

        for e in entities:
            self.graph.add_node(e['entity_id'], node_type="entity", parentId=e['file_id'], **e)

        # Post-process edges to remove redundancy
        from collections import defaultdict
        edges_by_pair = defaultdict(list)
        for edge in edges:
            u = edge['source_id']
            v = edge['target_id']
            edges_by_pair[(u, v)].append(edge)

        for (u, v), pair_edges in edges_by_pair.items():
            # Check if we have any granular edges
            has_granular = any(e['source_entity_id'] or e['target_entity_id'] for e in pair_edges)
            
            for edge in pair_edges:
                # Skip generic file_to_file if granular exists
                if has_granular and not edge['source_entity_id'] and not edge['target_entity_id']:
                    continue
                
                if self.graph.has_node(u) and self.graph.has_node(v):
                    self.graph.add_edge(
                        u, 
                        v, 
                        source_ent=edge['source_entity_id'], 
                        target_ent=edge['target_entity_id'],
                        description=edge.get('description'), 
                        type=edge['link_type']
                    )

        return self

    def analyze(self):
        file_nodes = [n for n, d in self.graph.nodes(data=True) if d.get('node_type') == 'file']
        file_subgraph = self.graph.subgraph(file_nodes)
        
        return {
            "cycles": list(nx.simple_cycles(file_subgraph)),
            "hubs": sorted(file_subgraph.in_degree, key=lambda x: x[1], reverse=True)[:5],
            "orphans": [n for n, d in file_subgraph.degree() if d == 0]
        }

    def export_json(self, output_path="frontend/public/graph.json"):
        # ULTRA-LIGHT PROTOCOL IMPLEMENTATION
        # Tuple-based format to minimize JSON size.
        
        analysis = self.analyze()
        
        # 1. Collect unique link types for indexing
        link_types = sorted(list(set(d.get('type') or 'unknown' for u, v, d in self.graph.edges(data=True))))
        type_map = {t: i for i, t in enumerate(link_types)}

        # 2. Files Array: [id, height, extension]
        files = []
        for n, d in self.graph.nodes(data=True):
            if d.get('node_type') == 'file':
                files.append([
                    n, 
                    d.get('height', 60), 
                    d.get('extension', '')
                ])

        # 3. Entities Array: [id, type]
        # Parent is derived from ID (splitting by ::)
        entities = []
        for n, d in self.graph.nodes(data=True):
            if d.get('node_type') == 'entity':
                # Only store essential visual data
                entities.append([
                    n, 
                    d.get('type', 'unknown')
                ])

        # 4. Links Array: [source, target, typeIndex]
        # Source/Target can be file path or entity ID string.
        links = []
        for u, v, d in self.graph.edges(data=True):
            # Prefer specific entity source/target if available, else node ID
            src = d.get('source_ent') or u
            tgt = d.get('target_ent') or v
            
            links.append([
                src,
                tgt,
                type_map.get(d.get('type'), 0)
            ])

        data = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "stats": { "f": len(files), "e": len(entities), "l": len(links) }
            },
            "types": link_types,
            "files": files,
            "entities": entities,
            "links": links,
            "analysis": analysis
        }
        
        # Ensure directory exists
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, "w") as f:
            json.dump(data, f, separators=(',', ':')) # Minimal separators
        return output_path