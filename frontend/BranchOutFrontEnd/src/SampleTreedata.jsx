import { Handle } from "@xyflow/react";

/* -----------------------------------------------------------
   STEP 1 — Build family graph
------------------------------------------------------------ */
function buildFamilyGraph(people, relationships) {
  const map = new Map();

  people.forEach((p) => {
    map.set(p.id, {
      id: p.id,
      parents: new Set(),
      children: new Set(),
      spouses: new Set(),
    });
  });

  relationships.forEach((r) => {
    const a = map.get(r.id1?.toString());
    const b = map.get(r.id2?.toString());
    if (!a || !b) return;

    const rel = r.relation.toLowerCase();

    if (rel === "biological" || rel === "adopted") {
      a.parents.add(b.id);
      b.children.add(a.id);
    }

    if (rel === "spouse" || rel === "prev_spouse") {
      a.spouses.add(b.id);
      b.spouses.add(a.id);
    }
  });

  return map;
}

/* -----------------------------------------------------------
   STEP 2 — Assign levels (parents above, children below)
------------------------------------------------------------ */
function assignLevels(familyMap, rootId = null) {
  const levels = new Map();
  const visited = new Set();
  const queue = [];

  // Pick a root if not provided
  const ids = Array.from(familyMap.keys());
  if (!rootId) rootId = ids[0];

  queue.push({ id: rootId, level: 0 });

  while (queue.length > 0) {
    const { id, level } = queue.shift();
    if (visited.has(id)) continue;
    visited.add(id);

    levels.set(id, level);

    const node = familyMap.get(id);
    if (!node) continue;

    node.parents.forEach((pId) => {
      if (!visited.has(pId)) queue.push({ id: pId, level: level - 1 });
    });

    node.children.forEach((cId) => {
      if (!visited.has(cId)) queue.push({ id: cId, level: level + 1 });
    });

    node.spouses.forEach((sId) => {
      if (!visited.has(sId)) queue.push({ id: sId, level: level });
    });
  }

  return levels;
}

/* -----------------------------------------------------------
   STEP 3 — Spouse clustering
------------------------------------------------------------ */
function getSpouseClusters(levelIds, familyMap) {
  const visited = new Set();
  const clusters = [];

  levelIds.forEach((id) => {
    if (visited.has(id)) return;

    const cluster = [];
    const queue = [id];

    while (queue.length) {
      const cur = queue.shift();
      if (visited.has(cur)) continue;
      visited.add(cur);
      cluster.push(cur);

      const node = familyMap.get(cur);
      node.spouses.forEach((sId) => {
        if (levelIds.has(sId) && !visited.has(sId)) queue.push(sId);
      });
    }

    clusters.push(cluster);
  });

  return clusters;
}

/* -----------------------------------------------------------
   STEP 4 — Position nodes horizontally per level
------------------------------------------------------------ */
function placeNodesByLevel(levels, familyMap, nodeWidth = 160, spacing = 40, levelHeight = 200) {
  const resultPositions = {};
  const nextAvailableX = new Map();

  const levelKeys = Array.from(levels.keys()).sort((a, b) => a - b);

  levelKeys.forEach((lvl) => {
    const ids = levels.get(lvl);
    let currentX = nextAvailableX.get(lvl) || 0;

    const clusters = getSpouseClusters(ids, familyMap);

    clusters.forEach((cluster) => {
      const clusterWidth = cluster.length * (nodeWidth + spacing) - spacing;
      cluster.forEach((id, i) => {
        resultPositions[id] = {
          x: currentX + i * (nodeWidth + spacing),
          y: lvl * levelHeight,
        };
      });
      currentX += clusterWidth + spacing;
    });

    nextAvailableX.set(lvl, currentX);
  });

  // Ensure all nodes have a position
  for (const id of familyMap.keys()) {
    if (!resultPositions[id]) {
      const lvl = levels.get(id) ?? 0;
      resultPositions[id] = { x: 0, y: lvl * levelHeight };
    }
  }

  return resultPositions;
}

/* -----------------------------------------------------------
   STEP 5 — Main function
------------------------------------------------------------ */
export async function buildBidirectionalTree(people, relationships) {
  const normalizedPeople = people.map((p) => ({
    ...p,
    id: p.id?.toString(),
    name: `${p.first_name ?? ""} ${p.last_name ?? ""}`.trim(),
  }));

  const familyMap = buildFamilyGraph(normalizedPeople, relationships);
  const levelsMap = assignLevels(familyMap);

  // Organize nodes by level
  const levelSets = new Map();
  for (const [id, lvl] of levelsMap) {
    if (!levelSets.has(lvl)) levelSets.set(lvl, new Set());
    levelSets.get(lvl).add(id);
  }

  // Compute positions
  const positions = placeNodesByLevel(levelSets, familyMap);

  // Build final nodes
  const finalNodes = normalizedPeople.map((p) => ({
    id: p.id,
    type: "custom",
    position: positions[p.id],
    data: { ...p, label: p.name },
  }));

  // Build final edges
  const finalEdges = relationships.flatMap((r) => {
    const type = r.relation.toLowerCase();
    let style = {};
    let label = null;
    let edgeType = "default";

    if (type === "biological") {
      label = "biological";
      style = { stroke: "black", strokeWidth: 2 };
      edgeType = "default";
    } else if (type === "adopted") {
      label = "adopted";
      style = { stroke: "black", strokeWidth: 2, strokeDasharray: "8 4" };
      edgeType = "default";
    } else if (type === "spouse") {
      label = "spouse";
      style = { stroke: "black", strokeWidth: 2 };
      edgeType = "straight";
    } else if (type === "prev_spouse") {
      label = "former spouse";
      style = { stroke: "black", strokeWidth: 2, strokeDasharray: "6 4" };
      edgeType = "straight";
    }

    if (type === "biological" || type === "adopted") {
      return {
        id: `e-${r.id2}-${r.id1}`,
        source: r.id2,
        target: r.id1,
        type: edgeType,
        label,
        style,
        data: { relation: type },
      };
    }

    // Spouse edges (two-way)
    if (type === "spouse" || type === "prev_spouse") {
      return [
        {
          id: `e-${r.id1}-${r.id2}`,
          source: r.id1,
          target: r.id2,
          sourceHandle: "spouseL",
          targetHandle: "spouseR",
          type: edgeType,
          label,
          style,
          data: { relation: type },
        },
        {
          id: `e-${r.id2}-${r.id1}`,
          source: r.id2,
          target: r.id1,
          sourceHandle: "spouseL",
          targetHandle: "spouseR",
          type: edgeType,
          label,
          style,
          data: { relation: type },
        },
      ];
    }

    return [];
  });

  return {
    Builtnodes: finalNodes,
    Builtedges: finalEdges.flat(),
  };
}
