import React from 'react';
import { BaseEdge, getBezierPath, useViewport } from '@xyflow/react';

const STYLES = {
  default: { color: '#8d6e63', width: 1, dash: undefined }, // Brown
  global_usage: { color: '#f8c090', width: 1, dash: '5 5' },
  inheritance: { color: '#c4a4d0', width: 1, dash: undefined }
};

const ParticleEdge = ({ sourceX, sourceY, targetX, targetY, sourcePosition, targetPosition, style = {}, markerEnd, data }) => {
  const { zoom } = useViewport();
  const [edgePath] = getBezierPath({ sourceX, sourceY, sourcePosition, targetX, targetY, targetPosition });
  const type = STYLES[data?.link_type] || STYLES.default;

  // Check if edge is highlighted (based on width > 1.2 from VisualizerPage logic)
  const isActive = (style.strokeWidth || 0) > 1.2;

  const baseWidth = isActive ? style.strokeWidth : type.width;
  const strokeWidth = baseWidth / Math.max(0.1, zoom);

  const edgeStyle = {
    ...style,
    stroke: isActive ? style.stroke : type.color,
    strokeWidth,
    strokeDasharray: type.dash
  };

  return (
    <>
      <BaseEdge path={edgePath} markerEnd={markerEnd} style={edgeStyle} />
      {isActive && (
        <circle r={4 / Math.max(0.1, zoom)} fill={style.stroke || type.color}>
          <animateMotion dur={data?.link_type === 'inheritance' ? "6s" : "3s"} repeatCount="indefinite" path={edgePath} />
        </circle>
      )}
    </>
  );
};

export default ParticleEdge;