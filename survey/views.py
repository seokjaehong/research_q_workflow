# survey/views.py
from rest_framework import viewsets, permissions
from .models import Workflow, QuestionNode, Option, WorkflowExport
from .serializers import WorkflowSerializer, QuestionNodeSerializer, OptionSerializer, WorkflowExportSerializer


class WorkflowViewSet(viewsets.ModelViewSet):
    queryset = Workflow.objects.all()
    serializer_class = WorkflowSerializer
    # 일시적으로 인증 제거
    # permission_classes = [permissions.IsAuthenticated]


class QuestionNodeViewSet(viewsets.ModelViewSet):
    queryset = QuestionNode.objects.all()
    serializer_class = QuestionNodeSerializer
    # permission_classes = [permissions.IsAuthenticated]


class OptionViewSet(viewsets.ModelViewSet):
    queryset = Option.objects.all()
    serializer_class = OptionSerializer
    # permission_classes = [permissions.IsAuthenticated]


class WorkflowExportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = WorkflowExport.objects.all()
    serializer_class = WorkflowExportSerializer
    # permission_classes = [permissions.IsAuthenticated]