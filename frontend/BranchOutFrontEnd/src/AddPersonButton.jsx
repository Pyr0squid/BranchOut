import React, { useState } from "react";
import { addPerson } from "./Connections";

export function AddPersonButton({ onClick }) {
  return (
    <button
      onClick={onClick}
      style={{
        position: "absolute",
        top: 10,
        left: 10,
        padding: "10px 20px",
        backgroundColor: "#0000FF",
        color: "white",
        border: "none",
        borderRadius: "5px",
        cursor: "pointer",
      }}
    >
      Add Person
    </button>
  );
}

export function AddPersonWindow({ IsOpen, onClose, onPersonAdded }) {
  const [formData, setFormData] = useState({
    first_name: "",
    middle_name: "",
    last_name: "",
    maiden_name: "",
    birthday: "",
    sex: "",
    birth_location: "",
    death_date: "",
    death_location: "",
    country_of_origin: "",
    education_degree: "",
    misc_info: "",
  });

  if (!IsOpen) return null;

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const newPerson = await addPerson(formData);
    console.log("backend returned: ", newPerson);

    if (newPerson) {
      console.log("Person created:", newPerson);
      onPersonAdded(newPerson);
      onClose();
    }
  };

  return (
    <div
      style={{
        position: "fixed",
        top: 0,
        left: 0,
        width: "100vw",
        height: "100vh",
        backgroundColor: "rgba(0,0,0,0.5)",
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
        <h2>New Person</h2>

        <form onSubmit={handleSubmit}>
          <div
            style={{
              maxHeight: "225px",
              overflowY: "scroll",
            }}
          >
            <label>
              First Name (Required):<br />
              <input
                type="text"
                name="first_name"
                value={formData.first_name}
                onChange={handleChange}
                style={{ width: "100%" }}
              />
            </label>
            <br />

            <label>
              Middle Name:<br />
              <input
                type="text"
                name="middle_name"
                value={formData.middle_name}
                onChange={handleChange}
                style={{ width: "100%" }}
              />
            </label>
            <br />

            <label>
              Last Name (Required):<br />
              <input
                type="text"
                name="last_name"
                value={formData.last_name}
                onChange={handleChange}
                style={{ width: "100%" }}
              />
            </label>
            <br />

            <label>
              Birthday:<br />
              <input
                type="date"
                name="birthday"
                value={formData.birthday}
                onChange={handleChange}
                style={{ width: "100%" }}
              />
            </label>
            <br />

            <label>
              sex:<br />
              <input
                type="text"
                name="sex"
                value={formData.sex}
                onChange={handleChange}
                style={{ width: "100%" }}
              />
            </label>
            <br />

            <label>
              Birth Location:<br />
              <input
                type="text"
                name="birth_location"
                value={formData.birth_location}
                onChange={handleChange}
                style={{ width: "100%" }}
              />
            </label>
            <br />

            <label>
              Death Date:<br />
              <input
                type="date"
                name="death_date"
                value={formData.death_date}
                onChange={handleChange}
                style={{ width: "100%" }}
              />
            </label>
            <br />

            <label>
              Death Location:<br />
              <input
                type="text"
                name="death_location"
                value={formData.death_location}
                onChange={handleChange}
                style={{ width: "100%" }}
              />
            </label>
            <br />

            <label>
              Country of Origin:<br />
              <input
                type="text"
                name="country_of_origin"
                value={formData.country_of_origin}
                onChange={handleChange}
                style={{ width: "100%" }}
              />
            </label>
            <br />

            <label>
              Education Degree:<br />
              <input
                type="text"
                name="education_degree"
                value={formData.education_degree}
                onChange={handleChange}
                style={{ width: "100%" }}
              />
            </label>
            <br />

            <label>
              Misc. Info:<br />
              <input
                type="text"
                name="misc_info"
                value={formData.misc_info}
                onChange={handleChange}
                style={{ width: "100%" }}
              />
            </label>
          </div>

          <br />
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
