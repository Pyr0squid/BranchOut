import {
  Background,
  Controls,
  MiniMap,
  ReactFlow,
  addEdge,
  applyEdgeChanges,
  applyNodeChanges
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { useCallback, useState, useEffect } from 'react';
import { buildBidirectionalTree} from './SampleTreedata';
import { SidePanel } from './SidePanel';
import { CustomNode } from './CustomNode';
import { fetchPeople, fetchRelationships, addRelationship } from './Connections';
import { AddPersonButton, AddPersonWindow } from './AddPersonButton';
import { SyncTreeButton, SyncTreeWindow } from './SyncTreesButton';
import { RelationshipPopup } from './RelationPopup';

const CustomNodeType = { custom: CustomNode };

export default function App() {
  const [nodes, setNodes] = useState([]);
  const [edges, setEdges] = useState([]);
  const [selectedNode, setSelectedNode] = useState(null);
  const [popupOpen, setPopupOpen] = useState(false);
  const [popupOpen2, setPopupOpen2] = useState(false);
  const [pendingRelation, setPendingRelation] = useState(null);
  const [relationshipPopup, setRelationshipPopup] = useState({open: false, relationType:null});

  useEffect(() => {
    async function loadData() {
      const peopleData = await fetchPeople();
      const relationshipsData = await fetchRelationships();
      console.log("people data", peopleData);
      console.log("relationship data", relationshipsData);

      const { Builtnodes, Builtedges } = await buildBidirectionalTree(
        peopleData,
        relationshipsData
      );
      setNodes(Builtnodes);
      setEdges(Builtedges);
      console.log("node", Builtnodes);
      console.log("edges", Builtedges);
    }

    loadData();
  }, []);

  const handleAddPersonClick = () => {
    setPopupOpen(true);
  };

  const AddPersonFunction = (newPerson) => {
    setNodes((prev) => [
      ...prev,
      {
        id: newPerson.id.toString(),
        type: "custom",
        data: { label: `${newPerson.first_name} ${newPerson.last_name}`, ...newPerson },
        position: { x: 0, y: 0 },
      },
    ]);
  };

  const handleClosePopup = () => {
    setPopupOpen(false);
  };

  const handleSyncTreeClick = () => {
    setPopupOpen2(true);
  };

  const handleCloseSyncTreePopup = () => {
    setPopupOpen2(false);
  };

  const onNodeClick = useCallback(
    (event, node) => {setSelectedNode(node);}, 
    [],
  );

  const onNodesChange = useCallback(
    (changes) => setNodes((nodesSnapshot) => applyNodeChanges(changes, nodesSnapshot)),
    [],
  );
  const onEdgesChange = useCallback(
    (changes) => setEdges((edgesSnapshot) => applyEdgeChanges(changes, edgesSnapshot)),
    [],
  );
  
  const onConnect = useCallback(
    (params) => {
    let relationType = null;
    
    if (params.sourceHandle === "child" && params.targetHandle === "parent") {
      relationType = "parent";
    } else if (params.sourceHandle === "spouseL" && params.targetHandle === "spouseR") {
      relationType = "spouse";
    } else {
      console.warn("Unknown handle combination:", params);
      return;
    }
    setPendingRelation(params);

    setRelationshipPopup({open: true, relationType});
    },
    []
  );

  const handleRelationshipSelect = async (selectedType) => {
    const params = pendingRelation;
    setRelationshipPopup({open:false, relationType:null});
    
    if (!params) return;

    let payload;

    if (relationshipPopup.relationType === "parent"){
      payload = {
        child_id: params.target,
        parent_id: params.source,
        relation: selectedType
      };
    } else {
      payload = {
        child_id: params.source,
        parent_id: params.target,
        relation: selectedType
      };
    }

    setEdges((edgesSnapshot) => addEdge(params, edgesSnapshot));

    try {
      const response = await addRelationship(payload);
      console.log("Relationship saved to DB:", response);
    } catch (err) {
      console.error("Failed to save relationship:", err);
    }
  };

  {/*can be changed later to add or remove features (onconnect, onedgeschange, etc)*/}
  return (
    <div style={{ width: '100vw', height: '100vh' }}>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={CustomNodeType}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        onNodeClick={onNodeClick}
        fitView
      >
        <Controls />
        <MiniMap />
        <Background variant="dots" gap={12} size={1} />
      </ReactFlow>

      <RelationshipPopup open={relationshipPopup.open} relationType={relationshipPopup.relationType} onSelect={handleRelationshipSelect} onCancel={() => setRelationshipPopup({open:false, relationType: null})}/>

      <SidePanel selectedNode={selectedNode} onClose={() => setSelectedNode(null)} />

      <AddPersonButton onClick={handleAddPersonClick}/>

      <AddPersonWindow IsOpen={popupOpen} onClose={handleClosePopup} onPersonAdded={AddPersonFunction}/>

      <SyncTreeButton onClick={handleSyncTreeClick}/>

      <SyncTreeWindow IsOpen={popupOpen2} onClose={handleCloseSyncTreePopup}/>

    </div>
  );
}