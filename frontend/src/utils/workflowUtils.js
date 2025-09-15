// 워크플로우 관련 유틸리티 함수들

// example_workflow.json에서 ReactFlow 형식으로 변환
export const convertExampleToReactFlow = (exampleData) => {
  if (!exampleData || !exampleData.workflow || !exampleData.workflow.workflow_data) {
    return { nodes: [], edges: [] };
  }

  const workflowData = exampleData.workflow.workflow_data;
  
  // 노드 변환
  const reactFlowNodes = workflowData.nodes.map(node => ({
    id: node.id,
    type: node.type === 'open' ? 'default' : 'default', // ReactFlow 기본 타입 사용
    position: node.meta ? { x: node.meta.x, y: node.meta.y } : { x: 0, y: 0 },
    data: {
      label: `${node.title}\n${node.question_text}`,
      title: node.title,
      questionText: node.question_text,
      questionType: node.type,
      options: node.options || []
    }
  }));

  // 엣지 변환
  const reactFlowEdges = workflowData.edges.map(edge => ({
    id: edge.id,
    source: edge.source,
    target: edge.target,
    type: 'smoothstep',
    markerEnd: {
      type: 'arrowclosed'
    }
  }));

  return {
    nodes: reactFlowNodes,
    edges: reactFlowEdges,
    title: exampleData.workflow.title,
    description: exampleData.workflow.description
  };
};

// ReactFlow에서 백엔드 API 형식으로 변환
export const convertReactFlowToAPI = (reactFlowNodes, reactFlowEdges, title = '', description = '') => {
  // 노드 변환
  const apiNodes = reactFlowNodes.map(node => ({
    id: node.id,
    title: node.data.title || node.data.label || 'Untitled',
    question_text: node.data.questionText || node.data.label || 'No question text',
    type: node.data.questionType || 'mcq',
    position: node.position,
    options: node.data.options || []
  }));

  // 엣지 변환
  const apiEdges = reactFlowEdges.map(edge => ({
    id: edge.id,
    source: edge.source,
    target: edge.target
  }));

  return {
    title: title,
    description: description,
    workflow_data: {
      nodes: apiNodes,
      edges: apiEdges
    }
  };
};

// 예시 워크플로우 데이터 (fallback용)
export const createExampleWorkflow = () => {
  return {
    title: '브랜드 인지도 조사 (예시)',
    description: '소비자 브랜드 인지도 및 선호도를 조사하는 샘플 워크플로우입니다.',
    nodes: [
      {
        id: 'start_node',
        type: 'input',
        position: { x: 100, y: 100 },
        data: {
          label: '설문 시작\n안녕하세요! 브랜드 조사에 참여해주세요.',
          title: '설문 시작',
          questionText: '안녕하세요! 브랜드 인지도 조사에 참여해 주셔서 감사합니다.',
          questionType: 'mcq',
          options: [
            { id: 'start_ok', label: '시작하기', next_node_id: 'age_question' }
          ]
        }
      },
      {
        id: 'age_question',
        type: 'default',
        position: { x: 350, y: 100 },
        data: {
          label: '연령대 질문\n귀하의 연령대를 선택해주세요.',
          title: '연령대 질문',
          questionText: '귀하의 연령대를 선택해 주세요.',
          questionType: 'mcq',
          options: [
            { id: 'age_20s', label: '20-29세', next_node_id: 'brand_question' },
            { id: 'age_30s', label: '30-39세', next_node_id: 'brand_question' },
            { id: 'age_40s', label: '40-49세', next_node_id: 'brand_question' },
            { id: 'age_50plus', label: '50세 이상', next_node_id: 'brand_question' }
          ]
        }
      },
      {
        id: 'brand_question',
        type: 'default',
        position: { x: 600, y: 100 },
        data: {
          label: '브랜드 인지도\n다음 브랜드들을 알고 계시나요?',
          title: '브랜드 인지도',
          questionText: '다음 브랜드들 중 알고 계신 것을 모두 선택해 주세요.',
          questionType: 'mcq',
          options: [
            { id: 'brand_a', label: '브랜드 A', next_node_id: 'feedback' },
            { id: 'brand_b', label: '브랜드 B', next_node_id: 'feedback' },
            { id: 'brand_c', label: '브랜드 C', next_node_id: 'feedback' },
            { id: 'no_brand', label: '모름', next_node_id: 'end_node' }
          ]
        }
      },
      {
        id: 'feedback',
        type: 'default',
        position: { x: 850, y: 50 },
        data: {
          label: '피드백\n추가 의견을 자유롭게 작성해주세요.',
          title: '추가 의견',
          questionText: '해당 브랜드에 대한 추가적인 의견이나 제안사항이 있으시면 자유롭게 작성해 주세요.',
          questionType: 'open',
          options: [
            { id: 'feedback_next', label: '다음', next_node_id: 'end_node' }
          ]
        }
      },
      {
        id: 'end_node',
        type: 'output',
        position: { x: 600, y: 250 },
        data: {
          label: '설문 완료\n참여해 주셔서 감사합니다!',
          title: '설문 완료',
          questionText: '설문이 완료되었습니다. 소중한 시간을 내어 참여해 주셔서 감사합니다!',
          questionType: 'mcq',
          options: [
            { id: 'end_ok', label: '완료', stop_survey: true }
          ]
        }
      }
    ],
    edges: [
      { id: 'e1', source: 'start_node', target: 'age_question', type: 'smoothstep' },
      { id: 'e2', source: 'age_question', target: 'brand_question', type: 'smoothstep' },
      { id: 'e3', source: 'brand_question', target: 'feedback', type: 'smoothstep' },
      { id: 'e4', source: 'brand_question', target: 'end_node', type: 'smoothstep' },
      { id: 'e5', source: 'feedback', target: 'end_node', type: 'smoothstep' }
    ]
  };
};

// 파일에서 JSON 로드
export const loadWorkflowFromFile = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const jsonData = JSON.parse(e.target.result);
        resolve(jsonData);
      } catch (error) {
        reject(new Error('Invalid JSON file'));
      }
    };
    reader.onerror = () => reject(new Error('Failed to read file'));
    reader.readAsText(file);
  });
};

// 워크플로우를 JSON 파일로 다운로드
export const downloadWorkflowAsJSON = (workflow, filename = 'workflow.json') => {
  const dataStr = JSON.stringify(workflow, null, 2);
  const dataBlob = new Blob([dataStr], { type: 'application/json' });
  
  const link = document.createElement('a');
  link.href = URL.createObjectURL(dataBlob);
  link.download = filename;
  link.click();
  
  // Clean up
  URL.revokeObjectURL(link.href);
};

// 옵션 기반 엣지 자동 생성 (주관식 노드 연결도 포함)
export const generateEdgesFromOptions = (nodes) => {
  const edges = [];
  let edgeId = 1;

  nodes.forEach((node, nodeIndex) => {
    // 객관식 질문의 옵션 기반 연결
    if (node.data.questionType === 'mcq' && node.data.options) {
      node.data.options.forEach((option, index) => {
        if (option.next_node_id && !option.stop_survey) {
          // 타겟 노드가 존재하는지 확인
          const targetExists = nodes.some(n => n.id === option.next_node_id);
          if (targetExists) {
            edges.push({
              id: `edge_${node.id}_option_${index}_${edgeId++}`,
              source: node.id,
              sourceHandle: `option-${index}`,
              target: option.next_node_id,
              type: 'smoothstep',
              label: option.label,
              markerEnd: {
                type: 'arrowclosed'
              },
              style: {
                stroke: '#10B981',
                strokeWidth: 2
              }
            });
          }
        }
      });
    }
    
    // 주관식 질문의 기본 연결 (다음 순서 노드로)
    if (node.data.questionType === 'open') {
      const nextNode = nodes[nodeIndex + 1];
      if (nextNode) {
        edges.push({
          id: `edge_${node.id}_default_${edgeId++}`,
          source: node.id,
          sourceHandle: null, // 기본 bottom handle 사용
          target: nextNode.id,
          type: 'smoothstep',
          markerEnd: {
            type: 'arrowclosed'
          },
          style: {
            stroke: '#3B82F6',
            strokeWidth: 2
          }
        });
      }
    }
  });

  return edges;
};

// 노드 데이터 업데이트 후 엣지 재생성
export const updateNodesAndRegenerateEdges = (nodes, nodeId, newData) => {
  const updatedNodes = nodes.map(node => 
    node.id === nodeId 
      ? { ...node, data: { ...node.data, ...newData } }
      : node
  );
  
  const newEdges = generateEdgesFromOptions(updatedNodes);
  
  return { nodes: updatedNodes, edges: newEdges };
};

// 사용 가능한 노드 ID 목록 가져오기
export const getAvailableNodeIds = (nodes, excludeNodeId = null) => {
  return nodes
    .filter(node => node.id !== excludeNodeId)
    .map(node => ({
      id: node.id,
      label: node.data.title || node.id
    }));
};

// 노드 위치 자동 배치
export const autoLayoutNodes = (nodes) => {
  const startNodes = nodes.filter(node => 
    node.data.questionType === 'mcq' || node.type === 'input'
  );
  
  let currentX = 100;
  let currentY = 100;
  const nodeSpacing = 350;
  const levelSpacing = 200;
  
  return nodes.map((node, index) => ({
    ...node,
    position: {
      x: currentX + (index % 3) * nodeSpacing,
      y: currentY + Math.floor(index / 3) * levelSpacing
    }
  }));
};