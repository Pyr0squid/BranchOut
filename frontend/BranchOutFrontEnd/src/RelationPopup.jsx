

export function RelationshipPopup({ open, relationType, onSelect, onCancel }) {
  if (!open) return null;

  const options =
    relationType === "parent"
      ? ["biological", "adopted"]
      : ["spouse", "former_spouse"];

  return (
    <div style={{
      position: "fixed",
      top: 0, left: 0, right: 0, bottom: 0,
      background: "rgba(0,0,0,0.5)",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      zIndex: 9999
    }}>
      <div style={{
        background: "white",
        padding: "20px",
        borderRadius: "8px",
        minWidth: "300px",
        textAlign: "center"
      }}>
        <h3>Select Relationship Type</h3>

        {options.map((opt) => (
          <button
            key={opt}
            onClick={() => onSelect(opt)}
            style={{
              margin: "10px",
              padding: "10px 20px",
              borderRadius: "6px",
              backgroundColor: "#0000FF",
              cursor: "pointer"
            }}
          >
            {opt}
          </button>
        ))}

        <br />
        <button
          onClick={onCancel}
          style={{
            marginTop: "10px",
            padding: "8px 16px",
            borderRadius: "6px",
            background: "#000000"
          }}
        >
          Cancel
        </button>
      </div>
    </div>
  );
}