# backend/survey/utils.py
import os
import uuid
from datetime import datetime
from django.conf import settings


def generate_docx_export(workflow):
    """
    Generate DOCX export for workflow.
    This is a placeholder - actual implementation in docx export section.
    """
    # Create exports directory if it doesn't exist
    exports_dir = os.path.join(settings.MEDIA_ROOT, 'exports')
    os.makedirs(exports_dir, exist_ok=True)
    
    # Generate unique filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"workflow_{workflow.id}_{timestamp}.docx"
    file_path = os.path.join(exports_dir, filename)
    
    # Import and call actual export function (defined later)
    from .export import create_workflow_docx
    create_workflow_docx(workflow, file_path)
    
    return file_path