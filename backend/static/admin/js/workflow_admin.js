// backend/static/admin/js/workflow_admin.js
// JavaScript for enhanced workflow admin functionality

document.addEventListener('DOMContentLoaded', function() {
    // Initialize workflow admin features
    initWorkflowAdmin();
});

function initWorkflowAdmin() {
    // Add workflow data formatting
    formatWorkflowData();
    
    // Add validation indicators
    addValidationIndicators();
}

function formatWorkflowData() {
    // Find workflow data textareas and format them
    const workflowDataTextareas = document.querySelectorAll('textarea[name*="workflow_data"]');
    
    workflowDataTextareas.forEach(function(textarea) {
        // Add syntax highlighting class
        textarea.classList.add('json-editor');
        
        // Format JSON on focus out
        textarea.addEventListener('blur', function() {
            try {
                const json = JSON.parse(this.value);
                this.value = JSON.stringify(json, null, 2);
            } catch (e) {
                // Invalid JSON, leave as is
                console.warn('Invalid JSON in workflow data');
            }
        });
    });
}

function addValidationIndicators() {
    // Add real-time validation for workflow data
    const workflowDataFields = document.querySelectorAll('textarea[name*="workflow_data"]');
    
    workflowDataFields.forEach(function(field) {
        const validationDiv = document.createElement('div');
        validationDiv.className = 'validation-status';
        validationDiv.style.cssText = 'margin-top: 5px; font-size: 12px;';
        
        field.parentNode.insertBefore(validationDiv, field.nextSibling);
        
        field.addEventListener('input', function() {
            validateWorkflowData(this.value, validationDiv);
        });
        
        // Initial validation
        if (field.value) {
            validateWorkflowData(field.value, validationDiv);
        }
    });
}

function validateWorkflowData(jsonData, statusDiv) {
    try {
        const data = JSON.parse(jsonData);
        
        // Basic structure validation
        if (!data.nodes || !Array.isArray(data.nodes)) {
            statusDiv.innerHTML = '<span style="color: red;">❌ Missing or invalid nodes array</span>';
            return;
        }
        
        if (!data.edges || !Array.isArray(data.edges)) {
            statusDiv.innerHTML = '<span style="color: red;">❌ Missing or invalid edges array</span>';
            return;
        }
        
        // Node validation
        const nodeIds = new Set();
        const errors = [];
        
        data.nodes.forEach(function(node, index) {
            if (!node.id) {
                errors.push(`Node ${index + 1} missing ID`);
            } else if (nodeIds.has(node.id)) {
                errors.push(`Duplicate node ID: ${node.id}`);
            } else {
                nodeIds.add(node.id);
            }
            
            if (!node.title) {
                errors.push(`Node ${node.id || index + 1} missing title`);
            }
            
            if (!node.question_text) {
                errors.push(`Node ${node.id || index + 1} missing question text`);
            }
            
            if (!['mcq', 'open'].includes(node.type)) {
                errors.push(`Node ${node.id || index + 1} invalid type`);
            }
            
            if (node.type === 'mcq' && (!node.options || node.options.length === 0)) {
                errors.push(`MCQ node ${node.id || index + 1} missing options`);
            }
        });
        
        // Edge validation
        data.edges.forEach(function(edge, index) {
            if (!edge.source || !nodeIds.has(edge.source)) {
                errors.push(`Edge ${index + 1} invalid source: ${edge.source}`);
            }
            
            if (!edge.target || !nodeIds.has(edge.target)) {
                errors.push(`Edge ${index + 1} invalid target: ${edge.target}`);
            }
        });
        
        // Display results
        if (errors.length === 0) {
            statusDiv.innerHTML = `<span style="color: green;">✅ Valid workflow (${data.nodes.length} nodes, ${data.edges.length} edges)</span>`;
        } else {
            const errorList = errors.slice(0, 3).join('; ');
            const moreErrors = errors.length > 3 ? ` and ${errors.length - 3} more` : '';
            statusDiv.innerHTML = `<span style="color: red;">❌ ${errorList}${moreErrors}</span>`;
        }
        
    } catch (e) {
        statusDiv.innerHTML = '<span style="color: red;">❌ Invalid JSON format</span>';
    }
}

// Export workflow function (called from admin template)
function exportWorkflow(workflowId) {
    if (confirm('이 워크플로우를 Word 문서로 내보내시겠습니까?')) {
        const form = document.createElement('form');
        form.method = 'POST';
        form.action = `/api/workflows/${workflowId}/export_docx/`;
        
        // Add CSRF token
        const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]');
        if (csrfToken) {
            const csrfInput = document.createElement('input');
            csrfInput.type = 'hidden';
            csrfInput.name = 'csrfmiddlewaretoken';
            csrfInput.value = csrfToken.value;
            form.appendChild(csrfInput);
        }
        
        document.body.appendChild(form);
        form.submit();
        document.body.removeChild(form);
    }
}

// Download export function (called from admin template)
function downloadExport(exportId) {
    window.open(`/api/exports/${exportId}/download/`, '_blank');
}

// Workflow duplication function
function duplicateWorkflow(workflowId) {
    if (confirm('이 워크플로우를 복사하시겠습니까?')) {
        fetch(`/api/workflows/${workflowId}/duplicate/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken()
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.id) {
                alert('워크플로우가 성공적으로 복사되었습니다.');
                window.location.reload();
            } else {
                alert('복사 중 오류가 발생했습니다.');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('복사 중 오류가 발생했습니다.');
        });
    }
}

// Helper function to get CSRF token
function getCsrfToken() {
    const cookieValue = document.cookie
        .split('; ')
        .find(row => row.startsWith('csrftoken='))
        ?.split('=')[1];
    return cookieValue;
}

// JSON prettifier for workflow data
function prettifyJson(textareaId) {
    const textarea = document.getElementById(textareaId);
    if (textarea) {
        try {
            const json = JSON.parse(textarea.value);
            textarea.value = JSON.stringify(json, null, 2);
        } catch (e) {
            alert('Invalid JSON format');
        }
    }
}

// Workflow validation function
function validateWorkflow(workflowId) {
    fetch(`/api/workflows/${workflowId}/validate_workflow/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        }
    })
    .then(response => response.json())
    .then(data => {
        let message = `검증 결과: ${data.is_valid ? '성공' : '실패'}\n`;
        message += `메시지: ${data.message}\n`;
        
        if (data.warnings && data.warnings.length > 0) {
            message += '\n경고:\n' + data.warnings.join('\n');
        }
        
        if (data.errors && data.errors.length > 0) {
            message += '\n오류:\n' + data.errors.join('\n');
        }
        
        alert(message);
    })
    .catch(error => {
        console.error('Error:', error);
        alert('검증 중 오류가 발생했습니다.');
    });
}