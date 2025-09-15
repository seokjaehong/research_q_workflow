# backend/survey/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.contrib.admin import DateFieldListFilter
from django.db.models import Count
import json

from .models import Workflow, QuestionNode, Option, WorkflowExport


@admin.register(Workflow)
class WorkflowAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'title', 'owner', 'node_count', 'version', 
        'is_active', 'created_at', 'updated_at', 'actions_column'
    ]
    list_filter = [
        'is_active', 
        ('created_at', DateFieldListFilter),
        ('updated_at', DateFieldListFilter),
        'owner'
    ]
    search_fields = ['title', 'description', 'owner__username']
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'version',
        'workflow_preview', 'validation_status'
    ]
    filter_horizontal = []
    
    fieldsets = (
        ('기본 정보', {
            'fields': ('id', 'title', 'description', 'owner', 'is_active')
        }),
        ('워크플로우 데이터', {
            'fields': ('workflow_data', 'workflow_preview'),
            'classes': ('collapse',)
        }),
        ('메타 정보', {
            'fields': ('version', 'created_at', 'updated_at', 'validation_status'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(
            nodes_count=Count('nodes', distinct=True)
        ).select_related('owner')
    
    def node_count(self, obj):
        """Display node count"""
        if hasattr(obj, 'nodes_count'):
            return obj.nodes_count
        return len(obj.get_nodes())
    node_count.short_description = '노드 수'
    node_count.admin_order_field = 'nodes_count'
    
    def workflow_preview(self, obj):
        """Display workflow structure preview"""
        if not obj.workflow_data:
            return "No data"
        
        nodes = obj.get_nodes()
        edges = obj.get_edges()
        
        preview_html = f"""
        <div style="background: #f8f9fa; padding: 10px; border-radius: 4px; max-height: 300px; overflow-y: auto;">
            <strong>노드 ({len(nodes)}개):</strong><br/>
            <ul style="margin: 5px 0;">
        """
        
        for node in nodes[:10]:  # Show first 10 nodes
            node_type = "📝" if node.get('type') == 'open' else "📋"
            preview_html += f"<li>{node_type} {node.get('id', 'Unknown')}: {node.get('title', 'Untitled')}</li>"
        
        if len(nodes) > 10:
            preview_html += f"<li><em>... and {len(nodes) - 10} more nodes</em></li>"
        
        preview_html += f"""
            </ul>
            <strong>연결 ({len(edges)}개):</strong><br/>
            <ul style="margin: 5px 0;">
        """
        
        for edge in edges[:5]:  # Show first 5 edges
            preview_html += f"<li>{edge.get('source', 'Unknown')} → {edge.get('target', 'Unknown')}</li>"
        
        if len(edges) > 5:
            preview_html += f"<li><em>... and {len(edges) - 5} more connections</em></li>"
        
        preview_html += """
            </ul>
        </div>
        """
        
        return mark_safe(preview_html)
    workflow_preview.short_description = '워크플로우 미리보기'
    
    def validation_status(self, obj):
        """Display validation status"""
        try:
            from .validators import WorkflowValidator
            validator = WorkflowValidator(obj.workflow_data)
            is_valid, errors, warnings = validator.validate()
            
            if is_valid:
                status_html = '<span style="color: green;">✓ 유효</span>'
                if warnings:
                    status_html += f'<br/><small style="color: orange;">경고 {len(warnings)}개</small>'
            else:
                status_html = f'<span style="color: red;">✗ 오류 {len(errors)}개</span>'
                if warnings:
                    status_html += f'<br/><small style="color: orange;">경고 {len(warnings)}개</small>'
            
            return mark_safe(status_html)
        except Exception as e:
            return mark_safe(f'<span style="color: red;">검증 실패: {str(e)}</span>')
    validation_status.short_description = '검증 상태'
    
    def actions_column(self, obj):
        """Display action buttons"""
        actions_html = f"""
        <a href="{reverse('admin:survey_workflow_change', args=[obj.pk])}" 
           style="margin-right: 5px;">편집</a>
        <a href="#" onclick="exportWorkflow({obj.pk})" 
           style="margin-right: 5px; color: blue;">내보내기</a>
        """
        return mark_safe(actions_html)
    actions_column.short_description = '작업'
    
    def save_model(self, request, obj, form, change):
        if not change:  # Creating new object
            obj.owner = request.user
        super().save_model(request, obj, form, change)
    
    class Media:
        js = ('admin/js/workflow_admin.js',)
        css = {
            'all': ('admin/css/workflow_admin.css',)
        }


class OptionInline(admin.TabularInline):
    model = Option
    extra = 0
    fields = ['id', 'label', 'next_node_id', 'stop_survey', 'order_index']
    readonly_fields = ['id']
    ordering = ['order_index']


@admin.register(QuestionNode)
class QuestionNodeAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'title', 'workflow_link', 'question_type', 
        'option_count', 'order_index', 'position', 'updated_at'
    ]
    list_filter = [
        'question_type', 
        'is_start_node',
        ('created_at', DateFieldListFilter),
        'workflow__owner'
    ]
    search_fields = ['id', 'title', 'question_text', 'workflow__title']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('기본 정보', {
            'fields': ('id', 'workflow', 'title', 'question_text', 'question_type')
        }),
        ('위치 및 설정', {
            'fields': ('position_x', 'position_y', 'width', 'height', 'order_index', 'is_start_node')
        }),
        ('메타 정보', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [OptionInline]
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('workflow').prefetch_related('options')
    
    def workflow_link(self, obj):
        """Link to parent workflow"""
        if obj.workflow:
            url = reverse('admin:survey_workflow_change', args=[obj.workflow.pk])
            return format_html('<a href="{}">{}</a>', url, obj.workflow.title)
        return "-"
    workflow_link.short_description = '워크플로우'
    workflow_link.admin_order_field = 'workflow__title'
    
    def option_count(self, obj):
        """Display option count"""
        return obj.options.count()
    option_count.short_description = '선택지 수'
    
    def position(self, obj):
        """Display position coordinates"""
        return f"({obj.position_x}, {obj.position_y})"
    position.short_description = '위치'


@admin.register(Option)
class OptionAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'label', 'node_link', 'next_action', 
        'order_index', 'updated_at'
    ]
    list_filter = [
        'stop_survey',
        ('created_at', DateFieldListFilter),
        'node__question_type'
    ]
    search_fields = ['id', 'label', 'node__title', 'next_node_id']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('기본 정보', {
            'fields': ('id', 'node', 'label', 'order_index')
        }),
        ('흐름 제어', {
            'fields': ('next_node_id', 'stop_survey')
        }),
        ('메타 정보', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('node__workflow')
    
    def node_link(self, obj):
        """Link to parent node"""
        if obj.node:
            url = reverse('admin:survey_questionnode_change', args=[obj.node.pk])
            return format_html('<a href="{}">{}</a>', url, obj.node.title)
        return "-"
    node_link.short_description = '노드'
    node_link.admin_order_field = 'node__title'
    
    def next_action(self, obj):
        """Display next action"""
        if obj.stop_survey:
            return mark_safe('<span style="color: red;">설문 종료</span>')
        elif obj.next_node_id:
            return format_html('이동: {}', obj.next_node_id)
        else:
            return mark_safe('<span style="color: gray;">다음 질문</span>')
    next_action.short_description = '다음 동작'


@admin.register(WorkflowExport)
class WorkflowExportAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'workflow_link', 'format', 'file_size_display',
        'exported_by', 'created_at', 'download_link'
    ]
    list_filter = [
        'format',
        ('created_at', DateFieldListFilter),
        'exported_by'
    ]
    search_fields = ['workflow__title', 'exported_by__username']
    readonly_fields = [
        'id', 'workflow', 'format', 'file_path', 
        'exported_by', 'created_at', 'file_size'
    ]
    
    fieldsets = (
        ('내보내기 정보', {
            'fields': ('id', 'workflow', 'format', 'file_path')
        }),
        ('메타 정보', {
            'fields': ('exported_by', 'created_at', 'file_size')
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('workflow', 'exported_by')
    
    def workflow_link(self, obj):
        """Link to parent workflow"""
        if obj.workflow:
            url = reverse('admin:survey_workflow_change', args=[obj.workflow.pk])
            return format_html('<a href="{}">{}</a>', url, obj.workflow.title)
        return "-"
    workflow_link.short_description = '워크플로우'
    workflow_link.admin_order_field = 'workflow__title'
    
    def file_size_display(self, obj):
        """Display file size in human readable format"""
        if not obj.file_size:
            return "-"
        
        size = obj.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    file_size_display.short_description = '파일 크기'
    file_size_display.admin_order_field = 'file_size'
    
    def download_link(self, obj):
        """Display download link"""
        if obj.file_path:
            return format_html(
                '<a href="#" onclick="downloadExport({})" style="color: blue;">다운로드</a>', 
                obj.pk
            )
        return "-"
    download_link.short_description = '다운로드'
    
    def has_add_permission(self, request):
        """Disable manual creation of exports"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Make exports read-only"""
        return False


# Custom admin site configuration
admin.site.site_header = "Survey Map 관리자"
admin.site.site_title = "Survey Map Admin"
admin.site.index_title = "설문조사 워크플로우 관리"

# Admin actions
def duplicate_workflows(modeladmin, request, queryset):
    """Duplicate selected workflows"""
    count = 0
    for workflow in queryset:
        # Create duplicate
        new_workflow = Workflow.objects.create(
            title=f"{workflow.title} (복사본)",
            description=workflow.description,
            owner=request.user,
            workflow_data=workflow.workflow_data.copy(),
            version=1
        )
        count += 1
    
    modeladmin.message_user(
        request, 
        f"{count}개 워크플로우가 복사되었습니다."
    )

duplicate_workflows.short_description = "선택한 워크플로우 복사"

def activate_workflows(modeladmin, request, queryset):
    """Activate selected workflows"""
    updated = queryset.update(is_active=True)
    modeladmin.message_user(
        request, 
        f"{updated}개 워크플로우가 활성화되었습니다."
    )

activate_workflows.short_description = "선택한 워크플로우 활성화"

def deactivate_workflows(modeladmin, request, queryset):
    """Deactivate selected workflows"""
    updated = queryset.update(is_active=False)
    modeladmin.message_user(
        request, 
        f"{updated}개 워크플로우가 비활성화되었습니다."
    )

deactivate_workflows.short_description = "선택한 워크플로우 비활성화"

# Add actions to WorkflowAdmin
WorkflowAdmin.actions = [duplicate_workflows, activate_workflows, deactivate_workflows]