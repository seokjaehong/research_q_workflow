// CSV 파서 및 변환 유틸리티 함수들

export const parseCSV = (csvText) => {
  const lines = csvText.trim().split('\n');
  const headers = lines[0].split(',');
  const data = [];

  for (let i = 1; i < lines.length; i++) {
    const values = lines[i].split(',');
    const row = {};
    headers.forEach((header, index) => {
      row[header.trim()] = values[index] ? values[index].trim() : '';
    });
    data.push(row);
  }

  return data;
};

export const convertCSVToNodes = (csvData) => {
  const nodes = [];
  const nodeSpacing = 200;
  const verticalSpacing = 250;
  let currentY = 100;

  csvData.forEach((row, index) => {
    const questionNumber = row['질문번호'] || (index + 1).toString();
    const questionType = row['질문유형'] === 'open' ? 'open' : 'mcq';
    
    // 옵션 생성
    const options = [];
    if (questionType === 'mcq') {
      for (let i = 1; i <= 4; i++) {
        const optionText = row[`선택지${i}`];
        const nextNodeId = row[`다음질문번호${i}`];
        const stopSurvey = row[`종료${i}`] === 'TRUE';
        
        if (optionText && optionText.trim() !== '') {
          options.push({
            id: `opt_${questionNumber}_${i}`,
            label: optionText,
            next_node_id: nextNodeId || null,
            stop_survey: stopSurvey
          });
        }
      }
    }

    const node = {
      id: `node_${questionNumber}`,
      type: 'question',
      position: { 
        x: 250 + (index % 3) * 350, 
        y: currentY + Math.floor(index / 3) * verticalSpacing 
      },
      data: {
        title: row['질문제목'] || `질문 ${questionNumber}`,
        questionText: row['질문내용'] || '',
        questionType: questionType,
        options: options,
        questionNumber: questionNumber
      }
    };

    nodes.push(node);
  });

  return nodes;
};

export const generateEdgesFromCSVNodes = (nodes) => {
  const edges = [];
  let edgeId = 1;

  nodes.forEach(node => {
    if (node.data.questionType === 'mcq' && node.data.options) {
      node.data.options.forEach((option, index) => {
        if (option.next_node_id && !option.stop_survey) {
          const targetNodeId = `node_${option.next_node_id}`;
          // 타겟 노드가 존재하는지 확인
          const targetExists = nodes.some(n => n.id === targetNodeId);
          if (targetExists) {
            edges.push({
              id: `edge_csv_${node.id}_option_${index}_${edgeId++}`,
              source: node.id,
              sourceHandle: `option-${index}`,
              target: targetNodeId,
              type: 'smoothstep',
              label: option.label,
              markerEnd: {
                type: 'arrowclosed'
              },
              style: {
                stroke: '#34C759',
                strokeWidth: 2
              }
            });
          }
        }
      });
    }
  });

  return edges;
};

export const loadCSVFromFile = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const csvText = e.target.result;
        const csvData = parseCSV(csvText);
        resolve(csvData);
      } catch (error) {
        reject(new Error('CSV 파일 파싱에 실패했습니다: ' + error.message));
      }
    };
    reader.onerror = () => reject(new Error('파일 읽기에 실패했습니다'));
    reader.readAsText(file, 'UTF-8');
  });
};

// Excel/CSV 파일 자동 감지 및 처리
export const loadExcelOrCSVFromFile = (file) => {
  return new Promise((resolve, reject) => {
    const fileExtension = file.name.split('.').pop().toLowerCase();
    
    if (fileExtension === 'csv') {
      // CSV 파일 처리
      loadCSVFromFile(file).then(resolve).catch(reject);
    } else if (fileExtension === 'xlsx' || fileExtension === 'xls') {
      // Excel 파일은 CSV로 저장 후 업로드하도록 안내
      reject(new Error('Excel 파일은 CSV 형식으로 저장 후 업로드해주세요.\n파일 → 다른 이름으로 저장 → CSV(UTF-8) 형식 선택'));
    } else {
      reject(new Error('지원하지 않는 파일 형식입니다. CSV 파일만 업로드 가능합니다.'));
    }
  });
};