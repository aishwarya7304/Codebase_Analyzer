import React, { memo, useState, useEffect } from 'react';
import { Sparkles, Loader2 } from 'lucide-react';
import { triggerSingleAnalysis, fetchDetails } from '../api';

const DetailPanel = ({ item: initialItem, onAnalyzeComplete, onAlignFlow, onFocusMode, hasTrace }) => {
  const [analyzing, setAnalyzing] = useState(false);
  const [item, setItem] = useState(initialItem);
  const [loadingDetails, setLoadingDetails] = useState(false);

  useEffect(() => {
    setItem(initialItem);
    if (!initialItem) return;

    // Check if we need to fetch details (e.g. description is missing)
    // For now, always fetch to ensure freshness or get missing fields
    const fetchFullData = async () => {
      setLoadingDetails(true);
      try {
        const isNode = initialItem.node_type || initialItem.type === 'file';
        const payload = isNode
          ? { id: initialItem.id || initialItem.data?.id, type: (initialItem.node_type || initialItem.type) === 'file' ? 'file' : 'entity' }
          : { id: initialItem.id, type: 'connection', extra: { ...initialItem.data, source_id: initialItem.source, target_id: initialItem.target } };

        const details = await fetchDetails(payload);
        if (details) {
          // Merge details. For nodes, details are top level keys. For edges, description is key.
          setItem(prev => {
            // If prev changed while fetching, ignore (though useEffect cleanup or ID check is better)
            if ((prev.id !== initialItem.id) && (prev.source !== initialItem.source)) return prev;

            if (isNode) {
              return { ...prev, ...details, data: { ...prev.data, ...details } };
            } else {
              return { ...prev, description: details.description, data: { ...prev.data, description: details.description } };
            }
          });
        }
      } catch (e) {
        console.error("Failed to fetch details", e);
      } finally {
        setLoadingDetails(false);
      }
    };
    fetchFullData();

  }, [initialItem]);

  if (!item) return null;

  const isNode = item.node_type || item.type === 'file';
  const label = item.label || item.data?.label || item.name;
  const desc = item.description || item.data?.description;
  const ext = item.extension || item.data?.extension;
  const loc = item.loc || item.data?.loc;

  const handleAnalyze = async () => {
    setAnalyzing(true);
    try {
      const payload = isNode
        ? { id: item.id || item.data?.id, type: (item.node_type || item.type) === 'file' ? 'file' : 'entity' }
        : { id: item.id, type: 'connection', extra: { ...item.data, source_id: item.source, target_id: item.target } };

      await triggerSingleAnalysis(payload);
      // Re-fetch details after analysis
      const details = await fetchDetails(payload);
      if (details) {
        setItem(prev => isNode ? { ...prev, ...details, data: { ...prev.data, ...details } } : { ...prev, description: details.description, data: { ...prev.data, description: details.description } });
      }

      if (item.onAnalyzeComplete) item.onAnalyzeComplete();
      if (onAnalyzeComplete) onAnalyzeComplete();
    } catch (e) { console.error(e); }
    finally { setTimeout(() => setAnalyzing(false), 15000); }
  };

  return (
    <div className="detail-panel">
      <div className="panel-header">
        <h4>{isNode ? (item.node_type || 'File') : 'Connection'}</h4>
        {!desc && !loadingDetails && (
          <button className="btn-analyze" onClick={handleAnalyze} disabled={analyzing}>
            {analyzing ? <Loader2 className="spin" size={14} /> : <Sparkles size={14} />}
            {analyzing ? 'Thinking...' : 'Analyze'}
          </button>
        )}
        {hasTrace && (
          <>
            <button className="btn-analyze" onClick={onAlignFlow} style={{ marginLeft: 8, background: 'var(--accent)', border: 'none' }}>
              Align
            </button>
            <button className="btn-analyze" onClick={onFocusMode} style={{ marginLeft: 8, background: '#4e342e', border: 'none' }}>
              Focus
            </button>
          </>
        )}
      </div>

      {loadingDetails && <div style={{ padding: 10, opacity: 0.7 }}><Loader2 className="spin" size={14} /> Loading details...</div>}

      {isNode ? (
        <>
          <div style={{ marginBottom: '15px' }}>
            <div className="title-lg">{label}</div>
            <div className="label" style={{ wordBreak: 'break-all' }}>{item.id}</div>
          </div>

          <table className="detail-table">
            <tbody>
              {/* Prioritize Specific Fields */}
              {ext && <tr><td className="key">Ext</td><td className="val">{ext}</td></tr>}
              {typeof loc !== 'undefined' && <tr><td className="key">Lines</td><td className="val">{loc}</td></tr>}

              {/* Dynamic Fields */}
              {Object.entries(item.data || item).map(([k, v]) => {
                if (['label', 'description', 'extension', 'loc', 'entities', 'expanded', 'dimmed', 'traceSet', 'onEntityClick', 'id', 'parentId', 'content_hash'].includes(k)) return null;
                if (v === null || v === undefined || typeof v === 'object') return null;
                return (
                  <tr key={k}>
                    <td className="key">{k}</td>
                    <td className="val" title={v}>{v.toString()}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>

          <strong className="label-strong" style={{ marginTop: 10, display: 'block' }}>Description</strong>
          <div className="box">
            {desc || <em className="desc-empty">No analysis. Click Analyze.</em>}
          </div>
        </>
      ) : (
        <>
          <p><strong className="label">Source:</strong> {item.source}</p>
          <p><strong className="label">Target:</strong> {item.target}</p>

          <div className="box" style={{ margin: '10px 0' }}>
            <strong className="label">Relation Type</strong>
            <div>{item.data?.link_type || 'Dependency'}</div>
          </div>

          <strong className="label-strong">AI Insight</strong>
          <div className="box ai-box">
            <Sparkles size={14} style={{ display: 'inline', marginRight: '6px', color: 'var(--accent)' }} />
            {item.data?.description || item.description || <em className="desc-empty">No insight available.</em>}
          </div>
        </>
      )}
    </div>
  );
};

export default memo(DetailPanel);