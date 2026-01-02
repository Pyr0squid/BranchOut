import React, { useState } from "react";
import { connect } from "./Connections";

export function SyncTreeButton({ onClick }) {
  return (
    <button
      onClick={onClick}
      style={{
        position: "absolute",
        top: 60,
        left: 10,
        padding: "10px 20px",
        backgroundColor: "#0000FF",
        color: "white",
        border: "none",
        borderRadius: "5px",
        cursor: "pointer",
      }}
    >
      Sync Trees
    </button>
  );
}

export function SyncTreeWindow({IsOpen, onClose, onClick}) {
  const [mode, setMode] = useState(null);

  if (!IsOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (mode === null) return alert("Please choose a mode!");

    console.log("Selected mode:", mode);

    await connect(mode);

    onClose();
  };

  return (
    <div
      style={{
        position: "absolute",
        top: 0,
        left: 0,
        width: "100vw",
        height: "100vh",
        backgroundColor: "rgba(0,0,0,0.5)", // semi-transparent background
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        zIndex: 1000,
      }}
      onClick={onClose}
    >
      <div
        style={{
          backgroundColor: "white",
          padding: "30px",
          borderRadius: "10px",
          minWidth: "400px",
          minHeight: "300px",
        }}
        onClick={(e) => e.stopPropagation()}
      >
        <h2>Sync Trees</h2>

        <form onSubmit={handleSubmit}>
          <label>
            <input
              type="radio"
              id="mode"
              name="mode"
              value="1"
              onChange={(e) => setMode(e.target.value)}
            />
            Listen
          </label>

          <br />

          <label>
            <input
              type="radio"
              id="mode"
              name="mode"
              value="0"
              onChange={(e) => setMode(e.target.value)}
            />
            Broadcast
          </label>

          <br /><br />

          <button
            type="submit"
            style={{
              padding: "10px 20px",
              backgroundColor: "#0000FF",
              color: "white",
              border: "none",
              borderRadius: "5px",
              cursor: "pointer",
            }}
          >
            Submit
          </button>
        </form>
      </div>
    </div>
  );
}