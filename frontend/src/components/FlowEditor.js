import React, { useCallback, useState } from 'react';
import {
  ReactFlow,
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  Panel,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import WorkflowSettings from './WorkflowSettings';
import QuestionNode from './QuestionNode';
import { 
  convertExampleToReactFlow, 
  convertReactFlowToAPI, 
  createExampleWorkflow,
  loadWorkflowFromFile,
  downloadWorkflowAsJSON,
  generateEdgesFromOptions,
  updateNodesAndRegenerateEdges,
  getAvailableNodeIds
} from '../utils/workflowUtils';
import {
  loadCSVFromFile,
  loadExcelOrCSVFromFile,
  convertCSVToNodes,
  generateEdgesFromCSVNodes
} from '../utils/csvUtils';

// 초기 노드 설정
const initialNodes = [
  {
    id: '1',
    type: 'question',
    data: { 
      title: '설문 참여 동의',
      questionText: '본 설문조사에 참여하시겠습니까?',
      questionType: 'mcq',
      questionNumber: 1,
      options: [
        { id: 'opt1_1', label: '동의합니다', next_node_id: null, stop_survey: false },
        { id: 'opt1_2', label: '동의하지 않습니다', next_node_id: null, stop_survey: true }
      ]
    },
    position: { x: 250, y: 25 },
  },
];

const initialEdges = [];

// 커스텀 노드 타입 정의
const nodeTypes = {
  question: QuestionNode,
};

const FlowEditor = () => {
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);
  const [nodeId, setNodeId] = useState(2);
  const [workflow, setWorkflow] = useState({
    title: '새 워크플로우',
    description: '',
    workflow_data: { nodes: [], edges: [] },
    is_active: true
  });

  const onConnect = useCallback(
    (params) => setEdges((eds) => addEdge(params, eds)),
    [setEdges],
  );

  // 노드 데이터 변경 핸들러
  const handleNodeChange = useCallback((nodeId, newData) => {
    const result = updateNodesAndRegenerateEdges(nodes, nodeId, newData);
    setNodes(result.nodes);
    setEdges(result.edges);
  }, [nodes, setNodes, setEdges]);

  // 사용 가능한 노드 목록을 각 노드에 전달
  const nodesWithProps = nodes.map(node => ({
    ...node,
    data: {
      ...node.data,
      onNodeChange: handleNodeChange,
      availableNodes: getAvailableNodeIds(nodes, node.id)
    }
  }));

  // 새 노드 추가
  const addNode = useCallback((questionType = 'mcq') => {
    const questionNumber = nodes.length + 1;
    const lastNode = nodes[nodes.length - 1];
    
    // 마지막 노드 아래에 위치시키기
    const newY = lastNode ? lastNode.position.y + 280 : 100;
    const newX = lastNode ? lastNode.position.x : 250;
    
    // 질문 유형에 따른 기본 보기 설정
    const getDefaultOptions = (type, qNum) => {
      if (type === 'open') return [];
      
      // 객관식 기본 옵션들
      const defaultOptions = [
        { id: `opt_${nodeId}_1`, label: '매우 그렇다', next_node_id: null, stop_survey: false },
        { id: `opt_${nodeId}_2`, label: '그렇다', next_node_id: null, stop_survey: false },
        { id: `opt_${nodeId}_3`, label: '보통이다', next_node_id: null, stop_survey: false },
        { id: `opt_${nodeId}_4`, label: '그렇지 않다', next_node_id: null, stop_survey: false },
        { id: `opt_${nodeId}_5`, label: '전혀 그렇지 않다', next_node_id: null, stop_survey: false }
      ];
      
      return defaultOptions;
    };
    
    const newNode = {
      id: `node_${nodeId}`,
      type: 'question',
      position: { 
        x: newX, 
        y: newY 
      },
      data: { 
        title: questionType === 'mcq' ? `객관식 질문 ${questionNumber}` : `주관식 질문 ${questionNumber}`,
        questionText: '질문 내용을 입력하세요',
        questionType: questionType,
        questionNumber: questionNumber,
        options: getDefaultOptions(questionType, questionNumber)
      },
    };
    
    // 이전 노드와의 자동 연결 (바로 전 질문번호에 연결)
    if (lastNode && lastNode.data.questionType === 'mcq' && lastNode.data.options.length > 0) {
      // 마지막 노드의 모든 옵션을 새 노드로 연결 (종료가 아닌 옵션들)
      const updatedLastNode = {
        ...lastNode,
        data: {
          ...lastNode.data,
          options: lastNode.data.options.map((option) => 
            !option.stop_survey && !option.next_node_id 
              ? { ...option, next_node_id: `node_${nodeId}` } 
              : option
          )
        }
      };
      setNodes((nds) => [...nds.slice(0, -1), updatedLastNode, newNode]);
    } else if (lastNode && lastNode.data.questionType === 'open') {
      // 주관식 질문의 경우 기본 output handle을 새 노드로 연결
      setNodes((nds) => nds.concat(newNode));
    } else {
      setNodes((nds) => nds.concat(newNode));
    }
    
    setNodeId((id) => id + 1);
  }, [nodeId, setNodes, nodes]);

  // 예시 워크플로우 로드
  const loadExampleWorkflow = useCallback(() => {
    const exampleWorkflow = createExampleWorkflow();
    setNodes(exampleWorkflow.nodes);
    setEdges(exampleWorkflow.edges);
    setWorkflow({
      ...workflow,
      title: exampleWorkflow.title,
      description: exampleWorkflow.description,
      workflow_data: {
        nodes: exampleWorkflow.nodes,
        edges: exampleWorkflow.edges
      }
    });
  }, [workflow, setNodes, setEdges]);

  // 파일에서 워크플로우 로드
  const loadWorkflowFromFileHandler = useCallback(() => {
    const fileInput = document.createElement('input');
    fileInput.type = 'file';
    fileInput.accept = '.json';
    fileInput.onchange = async (e) => {
      const file = e.target.files[0];
      if (file) {
        try {
          const jsonData = await loadWorkflowFromFile(file);
          
          // example_workflow.json 형식인지 확인
          if (jsonData.workflow && jsonData.workflow.workflow_data) {
            const converted = convertExampleToReactFlow(jsonData);
            setNodes(converted.nodes);
            setEdges(converted.edges);
            setWorkflow({
              ...workflow,
              title: converted.title || 'Imported Workflow',
              description: converted.description || '',
              workflow_data: {
                nodes: converted.nodes,
                edges: converted.edges
              }
            });
          } else {
            // 일반 워크플로우 형식
            const nodes = jsonData.nodes || [];
            const edges = jsonData.edges || [];
            setNodes(nodes);
            setEdges(edges);
            setWorkflow({
              ...workflow,
              title: jsonData.title || 'Imported Workflow',
              description: jsonData.description || '',
              workflow_data: { nodes, edges }
            });
          }
          
          alert('워크플로우가 성공적으로 로드되었습니다!');
        } catch (error) {
          console.error('Error loading workflow:', error);
          alert('워크플로우 로드에 실패했습니다: ' + error.message);
        }
      }
    };
    fileInput.click();
  }, [workflow, setNodes, setEdges]);

  // CSV/Excel에서 워크플로우 로드
  const loadCSVFromFileHandler = useCallback(() => {
    const fileInput = document.createElement('input');
    fileInput.type = 'file';
    fileInput.accept = '.csv,.xlsx,.xls';
    fileInput.onchange = async (e) => {
      const file = e.target.files[0];
      if (file) {
        try {
          const csvData = await loadExcelOrCSVFromFile(file);
          const csvNodes = convertCSVToNodes(csvData);
          const csvEdges = generateEdgesFromCSVNodes(csvNodes);
          
          setNodes(csvNodes);
          setEdges(csvEdges);
          setWorkflow({
            ...workflow,
            title: file.name.includes('excel') ? 'Excel로 불러온 워크플로우' : 'CSV로 불러온 워크플로우',
            description: `${file.name}에서 가져온 설문조사 워크플로우입니다.`,
            workflow_data: {
              nodes: csvNodes,
              edges: csvEdges
            }
          });
          
          alert(`${file.name}에서 ${csvNodes.length}개의 질문이 성공적으로 로드되었습니다!`);
        } catch (error) {
          console.error('Error loading file:', error);
          alert('파일 로드에 실패했습니다: ' + error.message);
        }
      }
    };
    fileInput.click();
  }, [workflow, setNodes, setEdges]);

  // 워크플로우 저장 (API)
  const saveWorkflow = useCallback(async () => {
    const apiData = convertReactFlowToAPI(nodes, edges, workflow.title, workflow.description);
    
    try {
      const response = await fetch('http://127.0.0.1:8001/api/workflows/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(apiData),
      });
      
      if (response.ok) {
        const result = await response.json();
        console.log('Workflow saved successfully:', result);
        alert('워크플로우가 성공적으로 저장되었습니다!');
      } else {
        throw new Error('Failed to save workflow');
      }
    } catch (error) {
      console.error('Error saving workflow:', error);
      alert('워크플로우 저장에 실패했습니다.');
    }
  }, [nodes, edges, workflow]);

  // 워크플로우 다운로드
  const downloadWorkflow = useCallback(() => {
    const workflowToDownload = {
      title: workflow.title,
      description: workflow.description,
      nodes: nodes,
      edges: edges,
      metadata: {
        created_at: new Date().toISOString(),
        version: '1.0',
        created_by: 'Survey Map Tool'
      }
    };
    
    const filename = `${workflow.title.replace(/[^a-zA-Z0-9가-힣]/g, '_')}_${new Date().toISOString().split('T')[0]}.json`;
    downloadWorkflowAsJSON(workflowToDownload, filename);
  }, [workflow, nodes, edges]);

  return (
    <div style={{ 
      width: '100%', 
      height: '100vh',
      background: 'linear-gradient(135deg, #F8FAFC 0%, #E2E8F0 100%)'
    }}>
      <ReactFlow
        nodes={nodesWithProps}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        nodeTypes={nodeTypes}
        fitView
        style={{
          background: 'transparent'
        }}
      >
        {/* 워크플로우 설정 패널 */}
        <WorkflowSettings
          workflow={workflow}
          onWorkflowChange={setWorkflow}
          onLoadExample={loadExampleWorkflow}
          onSave={saveWorkflow}
          onLoad={loadWorkflowFromFileHandler}
          onLoadCSV={loadCSVFromFileHandler}
        />
        <Panel position="top-left">
          <div style={{ 
            background: 'white', 
            padding: '20px', 
            borderRadius: '16px',
            boxShadow: '0 10px 25px rgba(0,0,0,0.08), 0 4px 10px rgba(0,0,0,0.03)',
            display: 'flex',
            gap: '12px',
            flexDirection: 'column',
            border: '1px solid #E5E7EB'
          }}>
            <h3 style={{ 
              margin: '0 0 16px 0', 
              fontSize: '18px',
              fontWeight: '600',
              color: '#1F2937'
            }}>Survey Builder</h3>
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
              <button 
                onClick={() => addNode('mcq')}
                style={{
                  padding: '12px 16px',
                  backgroundColor: '#10B981',
                  color: 'white',
                  border: 'none',
                  borderRadius: '10px',
                  cursor: 'pointer',
                  fontSize: '13px',
                  fontWeight: '500',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  transition: 'all 0.2s ease',
                  boxShadow: '0 2px 4px rgba(16,185,129,0.2)'
                }}
                onMouseEnter={(e) => {
                  e.target.style.backgroundColor = '#059669';
                  e.target.style.transform = 'translateY(-1px)';
                }}
                onMouseLeave={(e) => {
                  e.target.style.backgroundColor = '#10B981';
                  e.target.style.transform = 'translateY(0)';
                }}
              >
                <span>📋</span>객관식 질문
              </button>
              <button 
                onClick={() => addNode('open')}
                style={{
                  padding: '12px 16px',
                  backgroundColor: '#3B82F6',
                  color: 'white',
                  border: 'none',
                  borderRadius: '10px',
                  cursor: 'pointer',
                  fontSize: '13px',
                  fontWeight: '500',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  transition: 'all 0.2s ease',
                  boxShadow: '0 2px 4px rgba(59,130,246,0.2)'
                }}
                onMouseEnter={(e) => {
                  e.target.style.backgroundColor = '#2563EB';
                  e.target.style.transform = 'translateY(-1px)';
                }}
                onMouseLeave={(e) => {
                  e.target.style.backgroundColor = '#3B82F6';
                  e.target.style.transform = 'translateY(0)';
                }}
              >
                <span>📝</span>주관식 질문
              </button>
              <button 
                onClick={() => {
                  // 모든 엣지 재생성
                  const newEdges = generateEdgesFromOptions(nodes);
                  setEdges(newEdges);
                }}
                style={{
                  padding: '5px 10px',
                  backgroundColor: '#6f42c1',
                  color: 'white',
                  border: 'none',
                  borderRadius: '3px',
                  cursor: 'pointer',
                  fontSize: '12px'
                }}
              >
                🔗 연결선 갱신
              </button>
            </div>
            <div style={{ display: 'flex', gap: '5px' }}>
              <button 
                onClick={saveWorkflow}
                style={{
                  padding: '8px 15px',
                  backgroundColor: '#f44336',
                  color: 'white',
                  border: 'none',
                  borderRadius: '3px',
                  cursor: 'pointer',
                  fontWeight: 'bold'
                }}
              >
                💾 저장
              </button>
              <button 
                onClick={downloadWorkflow}
                style={{
                  padding: '8px 15px',
                  backgroundColor: '#17a2b8',
                  color: 'white',
                  border: 'none',
                  borderRadius: '3px',
                  cursor: 'pointer',
                  fontWeight: 'bold'
                }}
              >
                📥 다운로드
              </button>
            </div>
          </div>
        </Panel>
        
        <Controls 
          style={{
            background: 'rgba(255, 255, 255, 0.9)',
            borderRadius: '8px',
            boxShadow: '0 2px 10px rgba(0,0,0,0.1)'
          }}
        />
        <MiniMap 
          style={{
            background: 'rgba(255, 255, 255, 0.9)',
            borderRadius: '8px'
          }}
          nodeColor={(node) => {
            switch (node.data?.questionType) {
              case 'mcq': return '#34C759';
              case 'open': return '#007AFF';
              default: return '#8E8E93';
            }
          }}
        />
        <Background variant="dots" gap={20} size={1.2} color="rgba(148,163,184,0.3)" />
      </ReactFlow>
    </div>
  );
};

export default FlowEditor;