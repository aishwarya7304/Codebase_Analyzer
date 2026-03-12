const API_URL = "http://localhost:8000";

export const hydrateGraph = (data) => {
  if (!data.files || !data.entities) return data; // Backward compatibility

  const { files, entities, links, types } = data;

  // Reconstruct nodes
  const nodes = [
    ...files.map(([id, height, ext]) => ({
      id,
      node_type: 'file',
      height,
      extension: ext,
      // Metadata fetched on demand
    })),
    ...entities.map(([id, type]) => ({
      id,
      node_type: 'entity',
      parentId: id.split('::')[0], // Implicit parent
      name: id.split('::')[1] || id, // Implicit name
      type
    }))
  ];

  // Reconstruct links
  const edges = links.map(([src, tgt, typeIdx]) => {
    // Determine source/target entities vs files
    const srcEnt = src.includes('::') ? src : null;
    const tgtEnt = tgt.includes('::') ? tgt : null;
    const srcFile = src.split('::')[0];
    const tgtFile = tgt.split('::')[0];

    return {
      source: srcFile,
      target: tgtFile,
      link_type: types[typeIdx],
      source_ent: srcEnt,
      target_ent: tgtEnt
    };
  });

  return { ...data, nodes, links: edges };
};

export const getSettings = async () => {
  const res = await fetch(`${API_URL}/settings`);
  return res.json();
};

export const updateSettings = async (settings) => {
  const res = await fetch(`${API_URL}/settings`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(settings)
  });
  return res.json();
};

export const runScan = async () => {
  const res = await fetch(`${API_URL}/scan`, { method: 'POST' });
  if (!res.ok) throw new Error("Scan failed");
  return res.json();
};

export const triggerAnalysis = async () => {
  const res = await fetch(`${API_URL}/analyze`, { method: 'POST' });
  return res.json();
};

export const triggerSingleAnalysis = async (payload) => {
  const res = await fetch(`${API_URL}/analyze_target`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  return res.json();
};

export const stopProcess = async () => {
  const res = await fetch(`${API_URL}/stop`, { method: 'POST' });
  return res.json();
};

export const fetchDetails = async (payload) => {
  const res = await fetch(`${API_URL}/details`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  return res.json();
};

export const openFile = async (path) => {
  const res = await fetch(`${API_URL}/open`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ path })
  });
  return res.json();
};