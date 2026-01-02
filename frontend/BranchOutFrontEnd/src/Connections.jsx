
export async function fetchPeople() {
  try {
    const res = await fetch(`http://localhost:5000/api/person`);
    if (!res.ok) throw new Error("Failed to fetch people");
    return await res.json();
  } catch (err) {
    console.error(err);
    return [];
  }
}

export async function fetchRelationships() {
  try {
    const res = await fetch(`http://localhost:5000/api/relationship`);
    if (!res.ok) throw new Error("Failed to fetch relationships");

    const data = await res.json();

    return data.map((rel) => ({
      id1: rel.person1_id?.toString(),
      id2: rel.person2_id?.toString(),
      relation: rel.relation,
    }));
  } catch (err) {
    console.error(err);
    return [];
  }
}


export async function addPerson(person) {
  try {
    const res = await fetch(`http://localhost:5000/api/person`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(person),
    });
    if (!res.ok) throw new Error("Failed to add person");
    return await res.json();
  } catch (err) {
    console.error(err);
    return null;
  }
}


export async function addRelationship(relation) {
  try {
    const res = await fetch(`http://localhost:5000/api/relationship`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(relation),
    });
    if (!res.ok) throw new Error("Failed to add relationship");
    return await res.json();
  } catch (err) {
    console.error(err);
    return null;
  }
}

export async function connect(mode) {
  try {
    const res = await fetch(`http://localhost:5000/api/connect`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode } ),
    });
    if (!res.ok) throw new Error("Failed to connect");
    return await res.json();
  } catch (err) {
    console.error(err);
    return null;
  }
}