//CustomNode.jsx
import { Position, Handle } from '@xyflow/react';

export function CustomNode({data}) {
  return (
    <div
      style={{
      background: 'white',
      border: '1px solid #ccc',
      borderRadius: '8px',
      boxShadow: '0 2px 5px rgba(0,0,0,0.1)',
      padding: '8px',
      textAlign: 'center',
      minWidth: '120px'
    }}
    >
    
      <div className="font-semibold">{data.label}</div>

      {/* Handles */}
      <Handle type="target" position={Position.Top} id="parent" />
      <Handle type="source" position={Position.Bottom} id="child" />
      <Handle type="source" position={Position.Left} id="spouseL" />
      <Handle type="target" position={Position.Right} id="spouseR" />
    </div>
  );
}