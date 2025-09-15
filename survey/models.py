# backend/survey/models.py
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator
import json


class Workflow(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255, validators=[MinLengthValidator(1)])
    description = models.TextField(blank=True, null=True)
    owner = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='workflows',
        db_index=True
    )
    workflow_data = models.JSONField(
        default=dict,
        help_text="Serialized workflow including nodes and edges"
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True, db_index=True)
    version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = 'survey_workflows'
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['owner', 'is_active']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.title} (v{self.version})"

    def get_nodes(self):
        """Extract nodes from workflow_data"""
        return self.workflow_data.get('nodes', [])

    def get_edges(self):
        """Extract edges from workflow_data"""
        return self.workflow_data.get('edges', [])

    def validate_workflow(self):
        """Basic workflow validation"""
        nodes = self.get_nodes()
        edges = self.get_edges()
        
        if not nodes:
            return False, "Workflow must have at least one node"
        
        node_ids = {node['id'] for node in nodes}
        
        # Check for orphaned edges
        for edge in edges:
            if edge['source'] not in node_ids or edge['target'] not in node_ids:
                return False, f"Invalid edge: {edge['source']} -> {edge['target']}"
        
        return True, "Valid"


class QuestionNode(models.Model):
    QUESTION_TYPES = [
        ('mcq', 'Multiple Choice'),
        ('open', 'Open Text'),
    ]
    
    id = models.CharField(max_length=50, primary_key=True)  # UUID-like string
    workflow = models.ForeignKey(
        Workflow, 
        on_delete=models.CASCADE, 
        related_name='nodes',
        db_index=True
    )
    title = models.CharField(max_length=255)
    question_text = models.TextField()
    question_type = models.CharField(
        max_length=10, 
        choices=QUESTION_TYPES, 
        default='mcq',
        db_index=True
    )
    position_x = models.FloatField(default=0)
    position_y = models.FloatField(default=0)
    width = models.FloatField(default=250)
    height = models.FloatField(default=150)
    order_index = models.PositiveIntegerField(default=0, db_index=True)
    is_start_node = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'survey_question_nodes'
        ordering = ['order_index']
        indexes = [
            models.Index(fields=['workflow', 'order_index']),
            models.Index(fields=['workflow', 'is_start_node']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['workflow', 'order_index'],
                name='unique_workflow_order'
            )
        ]

    def __str__(self):
        return f"Node {self.id}: {self.title}"


class Option(models.Model):
    id = models.CharField(max_length=50, primary_key=True)  # UUID-like string
    node = models.ForeignKey(
        QuestionNode, 
        on_delete=models.CASCADE, 
        related_name='options',
        db_index=True
    )
    label = models.CharField(max_length=500)
    next_node_id = models.CharField(
        max_length=50, 
        blank=True, 
        null=True,
        help_text="ID of the next node to navigate to"
    )
    stop_survey = models.BooleanField(
        default=False,
        help_text="If True, survey ends after selecting this option"
    )
    order_index = models.PositiveIntegerField(default=0, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'survey_options'
        ordering = ['order_index']
        indexes = [
            models.Index(fields=['node', 'order_index']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['node', 'order_index'],
                name='unique_node_option_order'
            )
        ]

    def __str__(self):
        return f"Option {self.id}: {self.label}"

    def get_next_action(self):
        """Return next action: node_id, 'STOP', or 'NEXT'"""
        if self.stop_survey:
            return 'STOP'
        elif self.next_node_id:
            return self.next_node_id
        else:
            return 'NEXT'


class WorkflowExport(models.Model):
    EXPORT_FORMATS = [
        ('docx', 'Microsoft Word'),
        ('pdf', 'PDF Document'),
    ]
    
    workflow = models.ForeignKey(
        Workflow, 
        on_delete=models.CASCADE, 
        related_name='exports',
        db_index=True
    )
    format = models.CharField(max_length=10, choices=EXPORT_FORMATS, default='docx')
    file_path = models.CharField(max_length=500)
    exported_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    file_size = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        db_table = 'survey_workflow_exports'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.workflow.title} - {self.format.upper()} export"