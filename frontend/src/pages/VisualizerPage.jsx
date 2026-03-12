import React, { useEffect, useState, useCallback } from 'react';
import { X } from 'lucide-react';
import { runScan, triggerAnalysis, triggerSingleAnalysis, fetchDetails, hydrateGraph, openFile } from '../api';
import { ReactFlow, useNodesState, useEdgesState, ReactFlowProvider, MarkerType, useUpdateNodeInternals, useReactFlow } from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import FileNode from '../components/nodes/FileNode';
import GroupNode from '../components/nodes/GroupNode';
import ParticleEdge from '../components/edges/ParticleEdge';
import { getFlatLayout, getNestedLayout, buildNestedStructure, getFlowLayout } from '../layoutUtils';
import DetailPanel from '../components/DetailPanel';

const nodeTypes = { file: FileNode, group: GroupNode };
const edgeTypes = { particle: ParticleEdge };

function Flow() {
  const { fitView } = useReactFlow();
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [rawData, setRawData] = useState(null);
  const [entitiesMap, setEntitiesMap] = useState({});
  const [validEntityIds, setValidEntityIds] = useState(new Set());
  const [viewMode, setViewMode] = useState('LINKING');
  const [traceDirection, setTraceDirection] = useState('DOWNSTREAM'); // 'DOWNSTREAM' or 'UPSTREAM'
  const [expandedNodeIds, setExpandedNodeIds] = useState(new Set());
  const [traceIds, setTraceIds] = useState(new Set());
  const [selectedEdgeId, setSelectedEdgeId] = useState(null);
  const [selectedDetail, setSelectedDetail] = useState(null);
  const [searchTerm, setSearchTerm] = useState("");
  const [suggestions, setSuggestions] = useState([]);
  const [hideOrphans, setHideOrphans] = useState(false);
  const [showStructureLinks, setShowStructureLinks] = useState(false);
  const [isCustomLayout, setIsCustomLayout] = useState(false);
  const updateNodeInternals = useUpdateNodeInternals();

  useEffect(() => {
    fetch('/graph.json?t=' + Date.now()).then(res => res.json()).then(rawData => {
      const data = hydrateGraph(rawData);
      const eMap = {}; const vIds = new Set();
      data.nodes?.forEach(n => {
        if (n.node_type === 'entity') {
          if (!eMap[n.parentId]) eMap[n.parentId] = [];
          eMap[n.parentId].push(n);
          vIds.add(n.id);
        }
      });
      setEntitiesMap(eMap); setValidEntityIds(vIds); setRawData(data);
    }).catch(console.error);
  }, []);

  useEffect(() => { setTimeout(() => nodes.forEach(n => updateNodeInternals(n.id)), 50); }, [expandedNodeIds, nodes.length]);

  const traceConnections = useCallback((startIds, direction) => {
    if (!rawData) return new Set();
    const trace = new Set(startIds); const queue = [...startIds]; const visited = new Set(startIds);
    while (queue.length > 0) {
      const curr = queue.shift();
      rawData.links.forEach((l, i) => {
        const isDown = direction === 'DOWNSTREAM';
        const sourceMatch = l.source === curr || l.source_ent === curr;
        const targetMatch = l.target === curr || l.target_ent === curr;

        if ((isDown && sourceMatch) || (!isDown && targetMatch)) {
          const edgeId = l.id || `e-${i}`;
          if (!trace.has(edgeId)) trace.add(edgeId);

          const nextNodes = isDown ? [l.target, l.target_ent] : [l.source, l.source_ent];
          nextNodes.filter(Boolean).forEach(t => { if (!visited.has(t)) { visited.add(t); trace.add(t); queue.push(t); } });
        }
      });
    }
    return trace;
  }, [rawData]);

  useEffect(() => {
    if (selectedDetail && !selectedEdgeId) setTraceIds(traceConnections([selectedDetail.id], traceDirection));
  }, [traceDirection]);

  const handleEntityClick = useCallback((e) => { setSelectedDetail(e); setSelectedEdgeId(null); setTraceIds(traceConnections([e.id], traceDirection)); }, [traceConnections, traceDirection]);

  const onNodeClick = useCallback((e, node) => {
    if (node.type === 'group') return setSelectedDetail({ ...node, node_type: 'folder' });
    setSelectedDetail(node); setSelectedEdgeId(null);
    if (node.data.extension !== 'DIR') setExpandedNodeIds(prev => { const n = new Set(prev); n.has(node.id) ? n.delete(node.id) : n.add(node.id); return n; });
    setTraceIds(traceConnections([node.id], traceDirection));
  }, [traceConnections, traceDirection]);

  const onEdgeClick = useCallback((e, edge) => {
    e.stopPropagation(); setSelectedDetail(edge); setSelectedEdgeId(edge.id);
    const d = edge.data;
    setTraceIds(new Set([edge.id, d.rawSource, d.rawTarget, d.source_ent, d.target_ent].filter(Boolean)));
  }, []);

  const onNodeDoubleClick = useCallback((e, node) => {
    if (node.type === 'file') {
      openFile(node.id).then(res => {
        if (res.status === 'error') console.error("Failed to open file:", res.message);
        else console.log(`Opened ${node.id} in ${res.editor}`);
      });
    }
  }, []);

  useEffect(() => {
    if (viewMode || searchTerm) setIsCustomLayout(false);
  }, [viewMode, searchTerm]);

  const handleAlignFlow = useCallback(() => {
    if (!traceIds.size) return;
    getFlowLayout(nodes, edges, traceIds).then(res => {
      setNodes(res.nodes);
      setIsCustomLayout(true);
      setTimeout(() => fitView({ nodes: res.nodes.filter(n => traceIds.has(n.id)), padding: 0.2, duration: 1000 }), 100);
    });
  }, [nodes, edges, traceIds, fitView]);

  const handleFocusMode = useCallback(() => {
    if (!traceIds.size) return;
    const focusNodes = nodes.filter(n => traceIds.has(n.id));
    const focusEdges = edges.filter(e => traceIds.has(e.source) && traceIds.has(e.target));

    getFlowLayout(focusNodes, focusEdges, traceIds).then(res => {
      setNodes(res.nodes); // Only focus nodes returned
      setEdges(res.edges);
      setIsCustomLayout(true);
      setTimeout(() => fitView({ nodes: res.nodes, padding: 0.2, duration: 1000 }), 100);
    });
  }, [nodes, edges, traceIds, fitView]);

  const handleResetLayout = () => {
    setViewMode(v => v === 'LINKING' ? 'STRUCTURE' : 'LINKING');
    setTimeout(() => setViewMode(viewMode), 0);
    setIsCustomLayout(false);
  };

  const handleSearch = (e) => {
    const val = e.target.value; setSearchTerm(val);
    if (val.length > 2) {
      setSuggestions(nodes.filter(n => n.type !== 'group' && (n.data.label.toLowerCase().includes(val.toLowerCase()) || n.id.toLowerCase().includes(val.toLowerCase()))).slice(0, 8));
    } else setSuggestions([]);
  };

  const selectSuggestion = (id) => {
    fitView({ nodes: [{ id }], padding: 0.5, duration: 1000 });
    const n = nodes.find(x => x.id === id);
    if (n) onNodeClick(null, n);
    setSuggestions([]); setSearchTerm("");
  };

  useEffect(() => {
    if (!rawData) return;
    setNodes([]); setEdges([]);

    // Normalize nodes to standard ReactFlow shape with 'data'
    const nodesIn = rawData.nodes.filter(n => n.node_type === 'file').map(n => ({
      id: n.id,
      type: 'file',
      position: { x: 0, y: 0 },
      data: {
        label: n.id.split('/').pop(),
        extension: n.extension || '',
        description: n.description,
        loc: n.loc,
        entities: entitiesMap[n.id] || [],
        expanded: false
      },
      // Keep other properties if needed for layout utils but avoid duplication
      parentId: n.parentId
    }));

    const edgesIn = rawData.links.map((l, i) => ({ id: `e-${i}`, source: l.source, target: l.target, type: 'particle', data: { ...l, rawSource: l.source, rawTarget: l.target, originalIndex: i } }));

    if (viewMode === 'LINKING') {
      getFlatLayout(nodesIn, edgesIn).then(res => { setNodes(res.nodes); setEdges(res.edges); });
    } else {
      const { groupNodes, fileNodes } = buildNestedStructure(nodesIn);
      getNestedLayout([...groupNodes, ...fileNodes]).then(res => { setNodes(res.nodes); setEdges(edgesIn.map(e => ({ ...e, zIndex: 100 }))); });
    }
  }, [rawData, viewMode]);

  useEffect(() => {
    if (!rawData || !nodes.length) return;
    setNodes(nds => nds.map(n => {
      if (n.type === 'group') return n;
      const expanded = expandedNodeIds.has(n.id);
      const orphan = rawData.analysis?.orphans?.includes(n.id);
      if (hideOrphans && orphan) return { ...n, hidden: true };
      const dimmed = traceIds.size > 0 && !traceIds.has(n.id) && !n.data.entities?.some(e => traceIds.has(e.id));
      const match = !searchTerm || n.data.label.toLowerCase().includes(searchTerm.toLowerCase());
      return {
        ...n, hidden: !match, zIndex: expanded ? 50 : 20, draggable: true,
        data: { ...n.data, expanded, dimmed, traceSet: traceIds, onEntityClick: handleEntityClick },
        style: { ...n.style, opacity: match ? (dimmed ? 0.75 : 1) : 0.1 }
      };
    }));
    setEdges(eds => eds.map(e => {
      const d = e.data;
      const traced = traceIds.has(e.id);
      const selected = e.id === selectedEdgeId;
      const sExp = expandedNodeIds.has(e.source);
      const tExp = expandedNodeIds.has(e.target);
      let hidden = viewMode === 'LINKING' ? (d.rawSource === d.rawTarget && !sExp) : (!showStructureLinks && !traced && !selected && !sExp && !tExp);

      let color = '#8d6e63'; let width = 0.8; let ep = 0.6; let z = 100;
      if (traceIds.size > 0) {
        if (traced || selected) { color = '#5d4037'; ep = 1; width = 1.5; z = 120; } else ep = 0.1;
      }
      if (selected) { color = '#ffffff'; width = 2.0; ep = 1; z = 130; }

      let sH = 'file-source'; let tH = 'file-target';
      if (sExp && d.source_ent && validEntityIds.has(d.source_ent)) sH = `s-r-${d.source_ent}`;
      if (tExp && d.target_ent && validEntityIds.has(d.target_ent)) tH = d.rawSource === d.rawTarget ? `t-r-${d.target_ent}` : `t-l-${d.target_ent}`;

      return { ...e, hidden, sourceHandle: sH, targetHandle: tH, zIndex: z, style: { stroke: color, strokeWidth: width, opacity: ep }, markerEnd: { type: MarkerType.ArrowClosed, color, width: 20, height: 20 } };
    }));
  }, [expandedNodeIds, traceIds, selectedEdgeId, searchTerm, viewMode, hideOrphans, showStructureLinks, nodes.length, traceDirection]); // Added traceDirection dependency

  return (
    <div className="viz-container">
      <div className="viz-header">
        <div className="control-group">
          <div className="box" style={{ display: 'flex', gap: 5, padding: 3 }}>
            <button className={`btn-toggle ${viewMode === 'STRUCTURE' ? 'active' : ''}`} onClick={() => setViewMode('STRUCTURE')}>Structure</button>
            <button className={`btn-toggle ${viewMode === 'LINKING' ? 'active' : ''}`} onClick={() => setViewMode('LINKING')}>Linking</button>
          </div>
          {viewMode === 'STRUCTURE' && (
            <button className={`btn-toggle secondary ${showStructureLinks ? 'active' : ''}`} onClick={() => setShowStructureLinks(!showStructureLinks)}>{showStructureLinks ? 'Hide Links' : 'Show Links'}</button>
          )}
        </div>

        {/* Trace Direction Toggle */}
        <div className="box" style={{ display: 'flex', gap: 5, padding: 3, marginLeft: 10 }}>
          <span style={{ color: '#888', fontSize: '0.8em', alignSelf: 'center' }}>TRACE:</span>
          <button className={`btn-toggle ${traceDirection === 'DOWNSTREAM' ? 'active' : ''}`} onClick={() => setTraceDirection('DOWNSTREAM')}>Forward</button>
          <button className={`btn-toggle ${traceDirection === 'UPSTREAM' ? 'active' : ''}`} onClick={() => setTraceDirection('UPSTREAM')}>Backward</button>
        </div>

        <button className={`btn-toggle secondary ${hideOrphans ? 'active' : ''}`} onClick={() => setHideOrphans(!hideOrphans)}>{hideOrphans ? 'Hidden Orphans' : 'Show Orphans'}</button>
        <div className="search-box">
          <input className="search-input" placeholder="Search file..." value={searchTerm} onChange={handleSearch} />
          {suggestions.length > 0 && (
            <div className="suggestions">
              {suggestions.map(n => <div key={n.id} className="suggestion-item" onClick={() => selectSuggestion(n.id)}>{n.data.label}</div>)}
            </div>
          )}
        </div>
        {isCustomLayout && <button className="btn-toggle active" onClick={handleResetLayout} style={{ marginLeft: 10, background: '#d32f2f', color: 'white', display: 'flex', alignItems: 'center', gap: 6, padding: '4px 8px' }}><X size={14} /> Exit Focus</button>}
      </div>
      <div style={{ flex: 1, position: 'relative', background: 'var(--bg-dark)' }}>
        <ReactFlow nodes={nodes} edges={edges} onNodesChange={onNodesChange} onEdgesChange={onEdgesChange} onNodeClick={onNodeClick} onNodeDoubleClick={onNodeDoubleClick} onEdgeClick={onEdgeClick} onPaneClick={() => { setTraceIds(new Set()); setSelectedEdgeId(null); setSelectedDetail(null); }} nodeTypes={nodeTypes} edgeTypes={edgeTypes} fitView minZoom={0.01} maxZoom={4} nodesDraggable panOnDrag>

        </ReactFlow>
        <DetailPanel item={selectedDetail} onAlignFlow={handleAlignFlow} onFocusMode={handleFocusMode} hasTrace={traceIds.size > 1} />
      </div>
    </div>
  );
}



export default function VisualizerPage() { return <ReactFlowProvider><Flow /></ReactFlowProvider>; }