import React, { useState, useCallback } from 'react';
import { Handle, Position } from '@xyflow/react';

const QuestionNode = ({ id, data, selected }) => {
  const [isEditing, setIsEditing] = useState(false);
  const [inlineEditField, setInlineEditField] = useState(null);
  const [editedData, setEditedData] = useState({
    title: data.title || '',
    questionText: data.questionText || '',
    questionType: data.questionType || 'mcq',
    options: data.options || []
  });

  const handleSave = useCallback(() => {
    // 부모 컴포넌트에 변경사항 전달
    if (data.onNodeChange) {
      data.onNodeChange(id, editedData);
    }
    setIsEditing(false);
  }, [id, editedData, data]);

  const handleCancel = useCallback(() => {
    setEditedData({
      title: data.title || '',
      questionText: data.questionText || '',
      questionType: data.questionType || 'mcq',
      options: data.options || []
    });
    setIsEditing(false);
    setInlineEditField(null);
  }, [data]);

  const handleInlineEdit = useCallback((field) => {
    setInlineEditField(field);
  }, []);

  const handleInlineSave = useCallback((field, value) => {
    const newData = { ...editedData, [field]: value };
    setEditedData(newData);
    if (data.onNodeChange) {
      data.onNodeChange(id, newData);
    }
    setInlineEditField(null);
  }, [editedData, data, id]);

  const handleKeyPress = useCallback((e, field, value) => {
    if (e.key === 'Enter') {
      handleInlineSave(field, value);
    } else if (e.key === 'Escape') {
      setInlineEditField(null);
    }
  }, [handleInlineSave]);

  const addOption = useCallback(() => {
    const optionCount = editedData.options.length + 1;
    const suggestionsByType = {
      '연령': ['20-29세', '30-39세', '40-49세', '50세 이상'],
      '만족도': ['매우 만족', '만족', '보통', '불만족', '매우 불만족'],
      '동의': ['매우 동의', '동의', '보통', '비동의', '매우 비동의'],
      '빈도': ['매일', '주 2-3회', '주 1회', '월 1회', '거의 안함'],
      '예아니오': ['예', '아니오']
    };
    
    // 질문 내용에 따라 추천 옵션 생성
    const questionText = editedData.questionText.toLowerCase();
    let suggestedLabel = `옵션 ${optionCount}`;
    
    if (questionText.includes('연령') || questionText.includes('나이')) {
      suggestedLabel = suggestionsByType['연령'][optionCount - 1] || `옵션 ${optionCount}`;
    } else if (questionText.includes('만족')) {
      suggestedLabel = suggestionsByType['만족도'][optionCount - 1] || `옵션 ${optionCount}`;
    } else if (questionText.includes('동의') || questionText.includes('생각')) {
      suggestedLabel = suggestionsByType['동의'][optionCount - 1] || `옵션 ${optionCount}`;
    } else if (questionText.includes('자주') || questionText.includes('얼마나')) {
      suggestedLabel = suggestionsByType['빈도'][optionCount - 1] || `옵션 ${optionCount}`;
    } else if (optionCount <= 2) {
      suggestedLabel = suggestionsByType['예아니오'][optionCount - 1] || `옵션 ${optionCount}`;
    }

    const newOption = {
      id: `option_${Date.now()}`,
      label: suggestedLabel,
      next_node_id: null,
      stop_survey: false
    };
    setEditedData(prev => ({
      ...prev,
      options: [...prev.options, newOption]
    }));
  }, [editedData.questionText, editedData.options.length]);

  const updateOption = useCallback((optionIndex, field, value) => {
    setEditedData(prev => ({
      ...prev,
      options: prev.options.map((option, index) => 
        index === optionIndex ? { ...option, [field]: value } : option
      )
    }));
  }, []);

  const removeOption = useCallback((optionIndex) => {
    setEditedData(prev => ({
      ...prev,
      options: prev.options.filter((_, index) => index !== optionIndex)
    }));
  }, []);

  const getNodeStyle = () => {
    const baseStyle = {
      background: '#FFFFFF',
      border: '1px solid #E5E7EB',
      borderRadius: '16px',
      padding: '20px',
      minWidth: '340px',
      maxWidth: '480px',
      fontSize: '14px',
      boxShadow: '0 10px 25px rgba(0,0,0,0.08), 0 4px 10px rgba(0,0,0,0.03)',
      transition: 'all 0.2s ease-in-out',
      fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
    };

    if (selected) {
      baseStyle.borderColor = '#6366F1';
      baseStyle.boxShadow = '0 0 0 3px rgba(99,102,241,0.1), 0 20px 40px rgba(0,0,0,0.1)';
      baseStyle.transform = 'translateY(-2px)';
    } else {
      switch (data.questionType) {
        case 'mcq':
          baseStyle.borderLeft = '4px solid #10B981';
          baseStyle.background = 'linear-gradient(135deg, #FFFFFF 0%, #F0FDF4 100%)';
          break;
        case 'open':
          baseStyle.borderLeft = '4px solid #3B82F6';
          baseStyle.background = 'linear-gradient(135deg, #FFFFFF 0%, #EFF6FF 100%)';
          break;
        default:
          baseStyle.borderColor = '#9CA3AF';
      }
    }

    return baseStyle;
  };

  if (isEditing) {
    return (
      <div style={getNodeStyle()}>
        {/* Input handles */}
        <Handle type="target" position={Position.Top} />
        
        {/* 편집 모드 */}
        <div style={{ marginBottom: '12px' }}>
          <input
            type="text"
            value={editedData.title}
            onChange={(e) => setEditedData(prev => ({ ...prev, title: e.target.value }))}
            placeholder="질문 제목"
            style={{
              width: '100%',
              padding: '6px 8px',
              border: '1px solid #ddd',
              borderRadius: '4px',
              fontSize: '14px',
              fontWeight: 'bold',
              marginBottom: '6px'
            }}
          />
          
          <textarea
            value={editedData.questionText}
            onChange={(e) => setEditedData(prev => ({ ...prev, questionText: e.target.value }))}
            placeholder="질문 내용"
            style={{
              width: '100%',
              padding: '6px 8px',
              border: '1px solid #ddd',
              borderRadius: '4px',
              fontSize: '12px',
              minHeight: '60px',
              resize: 'vertical'
            }}
          />
        </div>

        {/* 질문 타입 선택 */}
        <div style={{ marginBottom: '12px' }}>
          <label style={{ display: 'block', marginBottom: '4px', fontWeight: 'bold' }}>
            질문 유형:
          </label>
          <select
            value={editedData.questionType}
            onChange={(e) => setEditedData(prev => ({ ...prev, questionType: e.target.value }))}
            style={{
              width: '100%',
              padding: '6px 8px',
              border: '1px solid #ddd',
              borderRadius: '4px',
              fontSize: '12px'
            }}
          >
            <option value="mcq">객관식 (MCQ)</option>
            <option value="open">주관식 (Open)</option>
          </select>
        </div>

        {/* 옵션 편집 (MCQ인 경우만) */}
        {editedData.questionType === 'mcq' && (
          <div style={{ marginBottom: '12px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
              <label style={{ fontWeight: 'bold' }}>선택지:</label>
              <button
                onClick={addOption}
                style={{
                  padding: '4px 8px',
                  backgroundColor: '#28a745',
                  color: 'white',
                  border: 'none',
                  borderRadius: '3px',
                  cursor: 'pointer',
                  fontSize: '11px'
                }}
              >
                + 추가
              </button>
            </div>
            
            {editedData.options.map((option, index) => (
              <div key={option.id || index} style={{ 
                marginBottom: '8px', 
                padding: '12px', 
                backgroundColor: '#F8F9FA',
                borderRadius: '8px',
                border: '1px solid #E9ECEF'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', width: '100%' }}>
                  {/* 옵션 텍스트 */}
                  <input
                    type="text"
                    value={option.label}
                    onChange={(e) => updateOption(index, 'label', e.target.value)}
                    placeholder="옵션 텍스트"
                    style={{
                      flex: 2,
                      padding: '8px 10px',
                      border: '1px solid #DDD',
                      borderRadius: '6px',
                      fontSize: '13px',
                      fontWeight: '500'
                    }}
                  />
                  
                  {/* 다음 노드 선택 */}
                  <select
                    value={option.next_node_id || ''}
                    onChange={(e) => updateOption(index, 'next_node_id', e.target.value)}
                    disabled={option.stop_survey}
                    style={{
                      flex: 1.5,
                      padding: '8px 10px',
                      border: '1px solid #DDD',
                      borderRadius: '6px',
                      fontSize: '12px',
                      backgroundColor: option.stop_survey ? '#F5F5F5' : 'white'
                    }}
                  >
                    <option value="">다음 노드 선택...</option>
                    {data.availableNodes && data.availableNodes.map(node => (
                      <option key={node.id} value={node.id}>
                        Q{node.id.replace('node_', '')} - {node.label}
                      </option>
                    ))}
                  </select>
                  
                  {/* 종료 체크박스 */}
                  <label style={{ 
                    display: 'flex', 
                    alignItems: 'center', 
                    fontSize: '12px',
                    fontWeight: '500',
                    cursor: 'pointer',
                    minWidth: '60px'
                  }}>
                    <input
                      type="checkbox"
                      checked={option.stop_survey || false}
                      onChange={(e) => {
                        updateOption(index, 'stop_survey', e.target.checked);
                        if (e.target.checked) {
                          updateOption(index, 'next_node_id', '');
                        }
                      }}
                      style={{ marginRight: '6px' }}
                    />
                    종료
                  </label>
                  
                  {/* 삭제 버튼 */}
                  <button
                    onClick={() => removeOption(index)}
                    style={{
                      padding: '6px 8px',
                      backgroundColor: '#DC3545',
                      color: 'white',
                      border: 'none',
                      borderRadius: '6px',
                      cursor: 'pointer',
                      fontSize: '12px',
                      fontWeight: '500',
                      minWidth: '30px'
                    }}
                  >
                    ×
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* 저장/취소 버튼 */}
        <div style={{ display: 'flex', gap: '6px', marginTop: '12px' }}>
          <button
            onClick={handleSave}
            style={{
              flex: 1,
              padding: '6px 12px',
              backgroundColor: '#007bff',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer',
              fontSize: '11px'
            }}
          >
            저장
          </button>
          <button
            onClick={handleCancel}
            style={{
              flex: 1,
              padding: '6px 12px',
              backgroundColor: '#6c757d',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer',
              fontSize: '11px'
            }}
          >
            취소
          </button>
        </div>

        {/* Output handles for options */}
        {editedData.questionType === 'mcq' && editedData.options.map((option, index) => (
          <Handle
            key={`${option.id}-${index}`}
            type="source"
            position={Position.Right}
            id={`option-${index}`}
            style={{
              top: `${50 + (index * 20)}%`,
              background: '#28a745'
            }}
          />
        ))}
        
        {/* Default output handle */}
        <Handle type="source" position={Position.Bottom} />
      </div>
    );
  }

  // 표시 모드
  return (
    <div style={getNodeStyle()}>
      {/* Input handle */}
      <Handle type="target" position={Position.Top} />
      
      {/* 헤더 */}
      <div 
        style={{ 
          display: 'flex', 
          justifyContent: 'space-between', 
          alignItems: 'flex-start',
          marginBottom: '8px'
        }}
      >
        <div style={{ flex: 1 }}>
          {inlineEditField === 'title' ? (
            <div style={{ 
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              marginBottom: '4px'
            }}>
              <span style={{
                backgroundColor: data.questionType === 'mcq' ? '#10B981' : '#3B82F6',
                color: 'white',
                borderRadius: '50%',
                width: '28px',
                height: '28px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: '13px',
                fontWeight: '600'
              }}>
                {data.questionNumber || '?'}
              </span>
              <input
                type="text"
                value={editedData.title}
                onChange={(e) => setEditedData(prev => ({ ...prev, title: e.target.value }))}
                onKeyDown={(e) => handleKeyPress(e, 'title', e.target.value)}
                onBlur={(e) => handleInlineSave('title', e.target.value)}
                autoFocus
                style={{
                  flex: 1,
                  fontWeight: '600',
                  fontSize: '18px',
                  color: '#1F2937',
                  border: '2px solid #6366F1',
                  borderRadius: '8px',
                  padding: '8px 12px',
                  background: 'white',
                  outline: 'none'
                }}
              />
            </div>
          ) : (
            <div style={{ 
              fontWeight: '600', 
              fontSize: '18px', 
              color: '#1F2937',
              marginBottom: '8px',
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              cursor: 'pointer',
              padding: '4px 0'
            }}
              onDoubleClick={() => handleInlineEdit('title')}
              title="더블클릭하여 편집">
              <span style={{
                backgroundColor: data.questionType === 'mcq' ? '#10B981' : '#3B82F6',
                color: 'white',
                borderRadius: '50%',
                width: '28px',
                height: '28px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: '13px',
                fontWeight: '600'
              }}>
                {data.questionNumber || '?'}
              </span>
              {data.title || 'Untitled'}
            </div>
          )}
          
          {inlineEditField === 'questionText' ? (
            <textarea
              value={editedData.questionText}
              onChange={(e) => setEditedData(prev => ({ ...prev, questionText: e.target.value }))}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && e.shiftKey) {
                  // Allow line breaks with Shift+Enter
                } else if (e.key === 'Enter') {
                  e.preventDefault();
                  handleInlineSave('questionText', e.target.value);
                } else if (e.key === 'Escape') {
                  setInlineEditField(null);
                }
              }}
              onBlur={(e) => handleInlineSave('questionText', e.target.value)}
              autoFocus
              style={{
                width: '100%',
                fontSize: '14px',
                color: '#4B5563',
                border: '2px solid #6366F1',
                borderRadius: '8px',
                padding: '8px 12px',
                background: 'white',
                outline: 'none',
                minHeight: '60px',
                resize: 'vertical',
                marginBottom: '8px',
                fontFamily: 'inherit'
              }}
            />
          ) : (
            <div style={{ 
              fontSize: '14px',
              color: '#4B5563',
              marginBottom: '12px',
              cursor: 'pointer',
              padding: '6px 0',
              lineHeight: '1.5'
            }}
              onDoubleClick={() => handleInlineEdit('questionText')}
              title="더블클릭하여 편집">
              {data.questionText || 'No question text'}
            </div>
          )}
        </div>
        
      </div>

      {/* 질문 타입 표시 */}
      <div style={{
        display: 'inline-flex',
        alignItems: 'center',
        backgroundColor: data.questionType === 'mcq' ? '#ECFDF5' : '#EFF6FF',
        color: data.questionType === 'mcq' ? '#059669' : '#2563EB',
        padding: '4px 10px',
        borderRadius: '20px',
        fontSize: '12px',
        fontWeight: '500',
        marginBottom: '12px',
        border: `1px solid ${data.questionType === 'mcq' ? '#A7F3D0' : '#BFDBFE'}`
      }}>
        <span style={{ marginRight: '4px' }}>
          {data.questionType === 'mcq' ? '📋' : '📝'}
        </span>
        {data.questionType === 'mcq' ? '객관식 질문' : '주관식 질문'}
      </div>

      {/* 옵션 표시 */}
      {data.questionType === 'mcq' && data.options && data.options.length > 0 && (
        <div style={{ marginBottom: '12px' }}>
          <div style={{ 
            fontSize: '13px', 
            fontWeight: '600', 
            marginBottom: '8px',
            color: '#374151'
          }}>
            선택지
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
            {data.options.map((option, index) => (
              <div key={option.id || index} style={{
                padding: '10px 12px',
                backgroundColor: '#F9FAFB',
                border: '1px solid #E5E7EB',
                borderRadius: '8px',
                fontSize: '13px',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                cursor: 'pointer',
                transition: 'all 0.2s ease',
                borderLeft: '3px solid #10B981'
              }}
                onDoubleClick={() => setIsEditing(true)}
                onMouseEnter={(e) => {
                  e.target.style.backgroundColor = '#F3F4F6';
                  e.target.style.transform = 'translateX(2px)';
                }}
                onMouseLeave={(e) => {
                  e.target.style.backgroundColor = '#F9FAFB';
                  e.target.style.transform = 'translateX(0)';
                }}
                title="더블클릭하여 편집">
                <span style={{ color: '#1F2937', fontWeight: '500' }}>
                  {String.fromCharCode(65 + index)}. {option.label}
                </span>
                <span style={{ 
                  color: '#6B7280', 
                  fontSize: '11px',
                  backgroundColor: option.stop_survey ? '#FEE2E2' : '#EFF6FF',
                  color: option.stop_survey ? '#DC2626' : '#2563EB',
                  padding: '2px 6px',
                  borderRadius: '4px',
                  fontWeight: '500'
                }}>
                  {option.stop_survey ? '🛑 종료' : 
                   option.next_node_id ? `→ Q${option.next_node_id.replace('node_', '')}` : '→ 다음'}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Output handles */}
      {data.questionType === 'mcq' && data.options && data.options.map((option, index) => (
        <Handle
          key={`${option.id}-${index}`}
          type="source"
          position={Position.Right}
          id={`option-${index}`}
          style={{
            top: `${50 + (index * 15)}%`,
            background: '#10B981',
            width: '10px',
            height: '10px',
            border: '2px solid white',
            boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
          }}
        />
      ))}
      
      {/* Default output handle */}
      <Handle 
        type="source" 
        position={Position.Bottom} 
        style={{
          background: data.questionType === 'open' ? '#3B82F6' : '#6B7280',
          width: '10px',
          height: '10px',
          border: '2px solid white',
          boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
        }}
      />
    </div>
  );
};

export default QuestionNode;