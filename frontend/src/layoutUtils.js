import ELK from 'elkjs/lib/elk.bundled.js';
const elk = new ELK();

const baseElkOptions = { 'elk.direction': 'RIGHT', 'elk.padding': '[top=50,left=50,bottom=50,right=50]' };
const flatOptions = { ...baseElkOptions, 'elk.algorithm': 'layered', 'elk.spacing.nodeNode': '250', 'elk.layered.spacing.nodeNodeBetweenLayers': '400', 'elk.edgeRouting': 'SPLINES' };
const nestedOptions = { ...baseElkOptions, 'elk.algorithm': 'rectpacking', 'elk.spacing.nodeNode': '200', 'elk.hierarchyHandling': 'INCLUDE_CHILDREN', 'elk.aspectRatio': '1.5' };

const getDim = (n) => {
  const count = n.data.entities?.length || 0;
  return { width: 280, height: 50 + (count > 0 ? (count * 32) + 20 : 0) };
};

const mapToElk = (nodes) => nodes.map(n => ({ ...n, id: n.id, ...getDim(n), ports: [{ id: 'in', properties: { 'port.side': 'WEST' } }, { id: 'out', properties: { 'port.side': 'EAST' } }] }));

const applyPositions = (nodes, graph) => {
  const positions = {};
  const traverse = (n) => { positions[n.id] = { x: n.x, y: n.y, width: n.width, height: n.height }; n.children?.forEach(traverse); };
  graph.children?.forEach(traverse);

  return nodes.map(n => {
    const pos = positions[n.id];
    return pos ? { ...n, position: { x: pos.x, y: pos.y }, style: { ...n.style, width: pos.width, height: pos.height } } : n;
  });
};

export const getFlatLayout = async (nodes, edges) => {
  if (!nodes.length) return { nodes: [], edges: [] };
  const validIds = new Set(nodes.map(n => n.id));
  const safeEdges = edges.filter(e => validIds.has(e.source) && validIds.has(e.target));

  try {
    const graph = await elk.layout({ id: 'root', layoutOptions: flatOptions, children: mapToElk(nodes), edges: safeEdges.map(e => ({ id: e.id, sources: [e.source], targets: [e.target] })) });
    return { nodes: applyPositions(nodes, graph), edges: safeEdges };
  } catch (e) { console.error("ELK Flat Error:", e); return { nodes, edges: safeEdges }; }
};

export const getNestedLayout = async (nodes) => {
  const nodeMap = {}; const children = [];
  nodes.forEach(n => {
    nodeMap[n.id] = { id: n.id, ...(n.type === 'file' ? getDim(n) : { layoutOptions: nestedOptions }), children: [] };
    if (!n.parentId) children.push(nodeMap[n.id]);
  });
  nodes.forEach(n => { if (n.parentId && nodeMap[n.parentId]) nodeMap[n.parentId].children.push(nodeMap[n.id]); });

  try {
    const graph = await elk.layout({ id: 'root', layoutOptions: nestedOptions, children, edges: [] });
    return { nodes: applyPositions(nodes, graph), edges: [] };
  } catch (e) { console.error("ELK Nested Error:", e); return { nodes, edges: [] }; }
};

export const buildNestedStructure = (fileNodes) => {
  const groupNodes = []; const fileNodesOut = []; const groups = new Set();
  fileNodes.forEach(n => {
    const parts = n.id.split('/'); let parentPath = "";
    parts.slice(0, -1).forEach(folder => {
      const curr = parentPath ? `${parentPath}/${folder}` : folder;
      if (!groups.has(curr)) { groupNodes.push({ id: curr, type: 'group', data: { label: folder }, position: { x: 0, y: 0 }, style: { width: 100, height: 100 }, parentId: parentPath || undefined }); groups.add(curr); }
      parentPath = curr;
    });
    // Data is already populated by VisualizerPage, just setting parentId
    fileNodesOut.push({ ...n, parentId: parentPath || undefined });
  });
  return { groupNodes, fileNodes: fileNodesOut };
};

export const getFlowLayout = async (nodes, edges, traceIds) => {
  if (!nodes.length || !traceIds.size) return { nodes, edges };

  const focusNodes = nodes.filter(n => traceIds.has(n.id));
  const bgNodes = nodes.filter(n => !traceIds.has(n.id));

  // Edges strictly between focus nodes
  const focusEdges = edges.filter(e => traceIds.has(e.source) && traceIds.has(e.target));

  try {
    // 1. Layout Focus Nodes (Left -> Right)
    const focusGraph = await elk.layout({
      id: 'root-focus',
      layoutOptions: { ...flatOptions, 'elk.direction': 'RIGHT', 'elk.spacing.nodeNode': '100' },
      children: mapToElk(focusNodes),
      edges: focusEdges.map(e => ({ id: e.id, sources: [e.source], targets: [e.target] }))
    });

    // 2. Calculate Bounding Box of Background Nodes
    let bgMinY = Infinity, bgMaxY = -Infinity, bgMinX = Infinity, bgMaxX = -Infinity;
    if (bgNodes.length > 0) {
      bgNodes.forEach(n => {
        bgMinX = Math.min(bgMinX, n.position.x);
        bgMaxX = Math.max(bgMaxX, n.position.x + (n.width || 0));
        bgMinY = Math.min(bgMinY, n.position.y);
        bgMaxY = Math.max(bgMaxY, n.position.y + (n.height || 0));
      });
    } else {
      bgMinY = 0; bgMaxY = 0; bgMinX = 0; bgMaxX = 0;
    }

    // 3. Calculate Centroid of Original Focus Nodes
    const centerX = focusNodes.reduce((sum, n) => sum + n.position.x, 0) / focusNodes.length;
    const centerY = focusNodes.reduce((sum, n) => sum + n.position.y, 0) / focusNodes.length;

    // 4. Determine Placement Strategy
    // We want to place the New Flow (focusGraph) as close to center as possible without overlapping BG.
    const flowW = focusGraph.width || 1000;
    const flowH = focusGraph.height || 200;
    const gap = 150;

    let targetX = centerX - flowW / 2;
    let targetY = centerY - flowH / 2;

    // Simple overlapping check with BG Box
    const overlaps = (
      targetX < bgMaxX + gap && targetX + flowW > bgMinX - gap &&
      targetY < bgMaxY + gap && targetY + flowH > bgMinY - gap
    );

    if (overlaps && bgNodes.length > 0) {
      // Find nearest edge to push out to
      const distTop = Math.abs(centerY - bgMinY);
      const distBottom = Math.abs(centerY - bgMaxY);
      // const distLeft = Math.abs(centerX - bgMinX); // Usually flows are wide, so horizontal stacking is rarer, but let's stick to vertical for simplicity and readability of code flows usually being L->R

      // Prefer vertical displacement for L->R flows to preserve timeline look
      if (distTop < distBottom) {
        targetY = bgMinY - flowH - gap; // Place Top
      } else {
        targetY = bgMaxY + gap; // Place Bottom
      }

      // Keep X centered relative to original centroid, but clamped to not fly away too far?
      // Actually, keeping X as original centroid is fine.
    }

    const positionedFocusNodes = applyPositions(focusNodes, focusGraph).map(n => ({
      ...n,
      position: { x: targetX + n.position.x, y: targetY + n.position.y },
      data: { ...n.data, isFocused: true }
    }));

    return { nodes: [...bgNodes, ...positionedFocusNodes], edges };
  } catch (e) {
    console.error("ELK Flow Error:", e);
    return { nodes, edges };
  }
};