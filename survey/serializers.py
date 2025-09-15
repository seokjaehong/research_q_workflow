# backend/survey/serializers.py
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Workflow, QuestionNode, Option, WorkflowExport


class OptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = [
            'id', 'label', 'next_node_id', 'stop_survey', 
            'order_index', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def validate(self, data):
        if data.get('stop_survey') and data.get('next_node_id'):
            raise serializers.ValidationError(
                "Option cannot both stop survey and have next_node_id"
            )
        return data


class QuestionNodeSerializer(serializers.ModelSerializer):
    options = OptionSerializer(many=True, read_only=True)
    
    class Meta:
        model = QuestionNode
        fields = [
            'id', 'title', 'question_text', 'question_type',
            'position_x', 'position_y', 'width', 'height',
            'order_index', 'is_start_node', 'options',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def validate_question_type(self, value):
        if value not in ['mcq', 'open']:
            raise serializers.ValidationError("Invalid question type")
        return value


class WorkflowSerializer(serializers.ModelSerializer):
    nodes = QuestionNodeSerializer(many=True, read_only=True)
    owner_username = serializers.CharField(source='owner.username', read_only=True)
    node_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Workflow
        fields = [
            'id', 'title', 'description', 'owner', 'owner_username',
            'workflow_data', 'created_at', 'updated_at', 'is_active',
            'version', 'nodes', 'node_count'
        ]
        read_only_fields = ['created_at', 'updated_at', 'owner']

    def get_node_count(self, obj):
        return len(obj.get_nodes())

    def validate_workflow_data(self, value):
        """Validate workflow_data JSON structure"""
        if not isinstance(value, dict):
            raise serializers.ValidationError("workflow_data must be a dictionary")
        
        if 'nodes' not in value:
            raise serializers.ValidationError("workflow_data must contain 'nodes' key")
        
        if 'edges' not in value:
            raise serializers.ValidationError("workflow_data must contain 'edges' key")
        
        nodes = value['nodes']
        if not isinstance(nodes, list):
            raise serializers.ValidationError("nodes must be a list")
        
        # Validate node structure
        for i, node in enumerate(nodes):
            required_fields = ['id', 'title', 'question_text', 'type']
            for field in required_fields:
                if field not in node:
                    raise serializers.ValidationError(
                        f"Node {i} missing required field: {field}"
                    )
            
            if node['type'] not in ['mcq', 'open']:
                raise serializers.ValidationError(
                    f"Node {i} has invalid type: {node['type']}"
                )
            
            if node['type'] == 'mcq' and 'options' not in node:
                raise serializers.ValidationError(
                    f"MCQ Node {i} must have options"
                )
        
        return value

    def create(self, validated_data):
        request = self.context.get('request')
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            validated_data['owner'] = request.user
        else:
            # 개발용으로 임시 처리 - 첫 번째 사용자를 기본 owner로 설정
            from django.contrib.auth.models import User
            validated_data['owner'] = User.objects.first()
        return super().create(validated_data)


class WorkflowListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for workflow list views"""
    owner_username = serializers.CharField(source='owner.username', read_only=True)
    node_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Workflow
        fields = [
            'id', 'title', 'description', 'owner_username',
            'created_at', 'updated_at', 'is_active', 'version', 'node_count'
        ]

    def get_node_count(self, obj):
        return len(obj.get_nodes())


class WorkflowExportSerializer(serializers.ModelSerializer):
    exported_by_username = serializers.CharField(
        source='exported_by.username', 
        read_only=True
    )
    
    class Meta:
        model = WorkflowExport
        fields = [
            'id', 'workflow', 'format', 'file_path', 
            'exported_by', 'exported_by_username', 'created_at', 'file_size'
        ]
        read_only_fields = ['created_at', 'exported_by', 'file_path', 'file_size']