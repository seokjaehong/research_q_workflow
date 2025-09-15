# backend/survey/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    WorkflowViewSet, QuestionNodeViewSet, 
    OptionViewSet, WorkflowExportViewSet
)

router = DefaultRouter()
router.register(r'workflows', WorkflowViewSet)
router.register(r'nodes', QuestionNodeViewSet)
router.register(r'options', OptionViewSet)
router.register(r'exports', WorkflowExportViewSet)

urlpatterns = [
    path('', include(router.urls)),
]

# URL patterns generated:
# GET /api/workflows/ - List workflows
# POST /api/workflows/ - Create workflow
# GET /api/workflows/{id}/ - Retrieve workflow
# PUT /api/workflows/{id}/ - Update workflow
# DELETE /api/workflows/{id}/ - Delete workflow
# POST /api/workflows/{id}/export_docx/ - Export to DOCX
# POST /api/workflows/{id}/validate_workflow/ - Validate workflow
# POST /api/workflows/{id}/duplicate/ - Duplicate workflow

# GET /api/nodes/ - List nodes
# POST /api/nodes/ - Create node
# GET /api/nodes/{id}/ - Retrieve node
# PUT /api/nodes/{id}/ - Update node
# DELETE /api/nodes/{id}/ - Delete node

# GET /api/options/ - List options
# POST /api/options/ - Create option
# GET /api/options/{id}/ - Retrieve option
# PUT /api/options/{id}/ - Update option
# DELETE /api/options/{id}/ - Delete option

# GET /api/exports/ - List exports
# GET /api/exports/{id}/ - Retrieve export
# GET /api/exports/{id}/download/ - Download export file