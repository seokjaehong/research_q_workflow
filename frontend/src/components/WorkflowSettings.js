import React, { useState } from 'react';

const WorkflowSettings = ({ workflow, onWorkflowChange, onLoadExample, onSave, onLoad, onLoadCSV }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const handleInputChange = (field, value) => {
    onWorkflowChange({
      ...workflow,
      [field]: value
    });
  };

  return (
    <div style={{
      position: 'absolute',
      top: '10px',
      right: '10px',
      background: 'white',
      borderRadius: '8px',
      boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
      zIndex: 1000,
      minWidth: '300px',
      maxWidth: '400px'
    }}>
      {/* 헤더 */}
      <div 
        style={{
          padding: '12px 16px',
          borderBottom: '1px solid #e0e0e0',
          cursor: 'pointer',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          backgroundColor: '#f8f9fa',
          borderRadius: isExpanded ? '8px 8px 0 0' : '8px'
        }}
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <h3 style={{ margin: 0, fontSize: '16px', color: '#333' }}>
          워크플로우 설정
        </h3>
        <span style={{ fontSize: '14px', color: '#666' }}>
          {isExpanded ? '▼' : '▶'}
        </span>
      </div>

      {/* 설정 패널 */}
      {isExpanded && (
        <div style={{ padding: '16px' }}>
          {/* 기본 정보 */}
          <div style={{ marginBottom: '16px' }}>
            <label style={{ 
              display: 'block', 
              marginBottom: '4px', 
              fontSize: '14px', 
              fontWeight: '500',
              color: '#333'
            }}>
              워크플로우 제목
            </label>
            <input
              type="text"
              value={workflow?.title || ''}
              onChange={(e) => handleInputChange('title', e.target.value)}
              style={{
                width: '100%',
                padding: '8px 12px',
                border: '1px solid #ddd',
                borderRadius: '4px',
                fontSize: '14px'
              }}
              placeholder="워크플로우 제목을 입력하세요"
            />
          </div>

          <div style={{ marginBottom: '20px' }}>
            <label style={{ 
              display: 'block', 
              marginBottom: '4px', 
              fontSize: '14px', 
              fontWeight: '500',
              color: '#333'
            }}>
              설명
            </label>
            <textarea
              value={workflow?.description || ''}
              onChange={(e) => handleInputChange('description', e.target.value)}
              style={{
                width: '100%',
                padding: '8px 12px',
                border: '1px solid #ddd',
                borderRadius: '4px',
                fontSize: '14px',
                minHeight: '60px',
                resize: 'vertical'
              }}
              placeholder="워크플로우에 대한 설명을 입력하세요"
            />
          </div>

          {/* 통계 정보 */}
          <div style={{
            backgroundColor: '#f8f9fa',
            padding: '12px',
            borderRadius: '4px',
            marginBottom: '16px',
            fontSize: '13px'
          }}>
            <div style={{ marginBottom: '4px' }}>
              <strong>노드 수:</strong> {workflow?.workflow_data?.nodes?.length || 0}개
            </div>
            <div style={{ marginBottom: '4px' }}>
              <strong>연결 수:</strong> {workflow?.workflow_data?.edges?.length || 0}개
            </div>
            <div>
              <strong>상태:</strong> {workflow?.is_active ? '활성' : '비활성'}
            </div>
          </div>

          {/* 액션 버튼들 */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            <button
              onClick={onLoadExample}
              style={{
                padding: '10px 16px',
                backgroundColor: '#28a745',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer',
                fontSize: '14px',
                fontWeight: '500'
              }}
            >
              📋 예시 워크플로우 불러오기
            </button>

            <button
              onClick={onLoadCSV}
              style={{
                padding: '10px 16px',
                backgroundColor: '#FF9500',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer',
                fontSize: '14px',
                fontWeight: '500'
              }}
            >
              📊 Excel/CSV 파일 불러오기
            </button>

            <div style={{ display: 'flex', gap: '8px' }}>
              <button
                onClick={onSave}
                style={{
                  flex: 1,
                  padding: '10px 16px',
                  backgroundColor: '#007bff',
                  color: 'white',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: 'pointer',
                  fontSize: '14px',
                  fontWeight: '500'
                }}
              >
                💾 저장
              </button>

              <button
                onClick={onLoad}
                style={{
                  flex: 1,
                  padding: '10px 16px',
                  backgroundColor: '#6c757d',
                  color: 'white',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: 'pointer',
                  fontSize: '14px',
                  fontWeight: '500'
                }}
              >
                📂 불러오기
              </button>
            </div>

            <button
              onClick={() => {
                if (window.confirm('새로운 워크플로우를 시작하시겠습니까? 현재 작업이 저장되지 않을 수 있습니다.')) {
                  onWorkflowChange({
                    title: '새 워크플로우',
                    description: '',
                    workflow_data: { nodes: [], edges: [] },
                    is_active: true
                  });
                }
              }}
              style={{
                padding: '10px 16px',
                backgroundColor: '#dc3545',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer',
                fontSize: '14px',
                fontWeight: '500'
              }}
            >
              🗑️ 새 워크플로우
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default WorkflowSettings;