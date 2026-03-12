import React, { memo } from 'react';

const GroupNode = ({ data, selected }) => {
  return (
    <div className={`group-node ${selected ? 'selected' : ''}`}>
      <div className="group-label">{data.label}</div>
    </div>
  );
};

export default memo(GroupNode);