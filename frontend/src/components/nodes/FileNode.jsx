import React, { memo } from 'react';
import { Handle, Position } from '@xyflow/react';

const FileNode = ({ data, selected }) => {
  const isExpanded = data.expanded;
  const count = data.entities?.length || 0;
  const isDir = data.extension === 'DIR';

  const EntityHandle = ({ id, side }) => {
    const isLeft = side === 'left';
    return (
      <>
        <Handle type="target" id={isLeft ? `t-l-${id}` : `t-r-${id}`} position={isLeft ? Position.Left : Position.Right} style={{ opacity: 0, [side]: -5 }} />
        <Handle type="source" id={isLeft ? `s-l-${id}` : `s-r-${id}`} position={isLeft ? Position.Left : Position.Right} style={{ opacity: 0, [side]: -5 }} />
      </>
    )
  };

  return (
    <div className={`file-node ${selected ? 'selected' : ''} ${data.dimmed ? 'dimmed' : ''}`}>
      <Handle type="target" id="file-target" position={Position.Left} className={selected ? 'selected' : ''} style={{ top: 20 }} />
      <Handle type="source" id="file-source" position={Position.Right} className={selected ? 'selected' : ''} style={{ top: 20 }} />

      <div className={`node-header ${isExpanded && count ? 'border-b' : ''}`}>
        <div className="header-left">
          <span className={`ext-badge ${isDir ? 'dir' : ''}`}>{data.extension || 'DIR'}</span>
          <span style={{ fontWeight: 600 }}>{data.label}</span>
        </div>

        {!isDir && count > 0 && (
          <div className="header-right">
            <span>{count}</span>
            <span style={{ transform: isExpanded ? 'rotate(180deg)' : 'rotate(0deg)' }}>▼</span>
          </div>
        )}
      </div>

      {isExpanded && count > 0 && (
        <div className="node-content">
          {data.entities.map(e => {
            const active = data.traceSet?.has(e.id);
            return (
              <div key={e.id} className={`entity-row ${active ? 'active' : ''}`}
                onClick={(ev) => { ev.stopPropagation(); data.onEntityClick(e); }}>
                <EntityHandle id={e.id} side="left" />
                <span className={`dot ${active ? 'active' : ''}`} />
                {e.name}
                <EntityHandle id={e.id} side="right" />
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default memo(FileNode);