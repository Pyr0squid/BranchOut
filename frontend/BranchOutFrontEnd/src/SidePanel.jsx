// SidePanel.jsx

export function SidePanel({ selectedNode, onClose }) {
  if (!selectedNode) return null; // Nothing to show

  return (
    <div
      style={{
        position: 'absolute',
        right: 0,
        top: 0,
        height: '100%',
        width: '300px',
        background: 'white',
        borderLeft: '1px solid #ccc',
        padding: '1rem',
        boxShadow: '-2px 0 8px rgba(0,0,0,0.1)',
        overflowY: 'auto',
        zIndex: 10,
      }}
    >
      {/* TODO: Extend this sidebar later */}
      <h2>{selectedNode.data.label}</h2>

      <p>
        <strong>ID:</strong> {selectedNode.id}
      </p>

      {selectedNode.data.first_name && (
        <p>
          <strong>First Name:</strong> {selectedNode.data.first_name}
        </p>
      )}
      {selectedNode.data.middle_name && (
        <p>
          <strong>Middle Name:</strong> {selectedNode.data.middle_name}
        </p>
      )}
      {selectedNode.data.last_name && (
        <p>
          <strong>Last Name:</strong> {selectedNode.data.last_name}
        </p>
      )}
      {selectedNode.data.maiden_name && (
        <p>
          <strong>Maiden Name:</strong> {selectedNode.data.maiden_name}
        </p>
      )}
      {selectedNode.data.birthday && (
        <p>
          <strong>Birth Date:</strong> {selectedNode.data.birthday}
        </p>
      )}
      {selectedNode.data.sex && (
        <p>
          <strong>Sex:</strong> {selectedNode.data.sex}
        </p>
      )}
      {selectedNode.data.birth_location && (
        <p>
          <strong>Birth Location:</strong> {selectedNode.data.birth_location}
        </p>
      )}
      {selectedNode.data.death_date && (
        <p>
          <strong>Death Date:</strong> {selectedNode.data.death_date}
        </p>
      )}
      {selectedNode.data.death_location && (
        <p>
          <strong>Death Location:</strong> {selectedNode.data.death_location}
        </p>
      )}
      {selectedNode.data.country_of_origin && (
        <p>
          <strong>Country of Origin:</strong> {selectedNode.data.country_of_origin}
        </p>
      )}
      {selectedNode.data.education_degree && (
        <p>
          <strong>Education:</strong> {selectedNode.data.education_degree}
        </p>
      )}
      {selectedNode.data.misc_info && (
        <p>
          <strong>Misc info:</strong> {selectedNode.data.misc_info}
        </p>
      )}

      <button
        onClick={onClose}
        style={{
          marginTop: '1rem',
          background: '#2563eb',
          color: 'white',
          border: 'none',
          padding: '0.5rem 1rem',
          borderRadius: '6px',
          cursor: 'pointer',
        }}
      >
        Close
      </button>
    </div>
  );
}
