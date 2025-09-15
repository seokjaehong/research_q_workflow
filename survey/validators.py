# backend/survey/validators.py
from django.core.exceptions import ValidationError
from collections import defaultdict, deque
import re


class WorkflowValidator:
    """
    Comprehensive workflow validation class
    """
    
    def __init__(self, workflow_data):
        self.workflow_data = workflow_data
        self.nodes = workflow_data.get('nodes', [])
        self.edges = workflow_data.get('edges', [])
        self.errors = []
        self.warnings = []
        self.node_map = {node['id']: node for node in self.nodes}
        
    def validate(self):
        """
        Run all validation checks
        Returns: (is_valid, errors, warnings)
        """
        self.errors = []
        self.warnings = []
        
        # Core validations (must pass)
        self._validate_structure()
        self._validate_node_ids()
        self._validate_node_data()
        self._validate_edges()
        self._validate_options()
        
        # Advisory validations (warnings only)
        self._check_orphaned_nodes()
        self._check_start_nodes()
        self._check_dead_ends()
        self._check_circular_references()
        self._check_unused_options()
        self._check_naming_conventions()
        
        is_valid = len(self.errors) == 0
        return is_valid, self.errors, self.warnings
    
    def _validate_structure(self):
        """Validate basic JSON structure"""
        if not isinstance(self.workflow_data, dict):
            self.errors.append("Workflow data must be a dictionary")
            return
        
        if 'nodes' not in self.workflow_data:
            self.errors.append("Missing 'nodes' key in workflow data")
        
        if 'edges' not in self.workflow_data:
            self.errors.append("Missing 'edges' key in workflow data")
        
        if not isinstance(self.nodes, list):
            self.errors.append("'nodes' must be a list")
        
        if not isinstance(self.edges, list):
            self.errors.append("'edges' must be a list")
    
    def _validate_node_ids(self):
        """Validate node ID uniqueness and format"""
        if not self.nodes:
            self.errors.append("At least one node is required")
            return
        
        node_ids = []
        for i, node in enumerate(self.nodes):
            if 'id' not in node:
                self.errors.append(f"Node {i} missing required 'id' field")
                continue
            
            node_id = node['id']
            
            # Check ID format (alphanumeric, underscore, hyphen)
            if not re.match(r'^[a-zA-Z0-9_-]+$', node_id):
                self.errors.append(f"Node ID '{node_id}' contains invalid characters")
            
            # Check for duplicates
            if node_id in node_ids:
                self.errors.append(f"Duplicate node ID: '{node_id}'")
            else:
                node_ids.append(node_id)
    
    def _validate_node_data(self):
        """Validate individual node data"""
        required_fields = ['id', 'title', 'question_text', 'type']
        valid_types = ['mcq', 'open']
        
        for i, node in enumerate(self.nodes):
            # Check required fields
            for field in required_fields:
                if field not in node:
                    self.errors.append(f"Node {i} missing required field: '{field}'")
                elif not node[field] or (isinstance(node[field], str) and not node[field].strip()):
                    self.errors.append(f"Node {i} field '{field}' cannot be empty")
            
            # Validate question type
            if node.get('type') not in valid_types:
                self.errors.append(f"Node {i} has invalid type: '{node.get('type')}'. Must be one of: {valid_types}")
            
            # Validate title length
            title = node.get('title', '')
            if isinstance(title, str) and len(title) > 255:
                self.errors.append(f"Node {i} title too long (max 255 characters)")
            
            # Validate question text length
            question_text = node.get('question_text', '')
            if isinstance(question_text, str) and len(question_text) > 2000:
                self.errors.append(f"Node {i} question text too long (max 2000 characters)")
            
            # MCQ specific validation
            if node.get('type') == 'mcq':
                if 'options' not in node or not node['options']:
                    self.errors.append(f"MCQ Node {i} must have at least one option")
    
    def _validate_edges(self):
        """Validate edge connections"""
        node_ids = set(node['id'] for node in self.nodes)
        
        for i, edge in enumerate(self.edges):
            # Check required fields
            if 'source' not in edge:
                self.errors.append(f"Edge {i} missing 'source' field")
                continue
            
            if 'target' not in edge:
                self.errors.append(f"Edge {i} missing 'target' field")
                continue
            
            source = edge['source']
            target = edge['target']
            
            # Check if referenced nodes exist
            if source not in node_ids:
                self.errors.append(f"Edge {i} references non-existent source node: '{source}'")
            
            if target not in node_ids:
                self.errors.append(f"Edge {i} references non-existent target node: '{target}'")
            
            # Check for self-loops
            if source == target:
                self.warnings.append(f"Edge {i} creates self-loop on node '{source}'")
    
    def _validate_options(self):
        """Validate MCQ options"""
        for node_idx, node in enumerate(self.nodes):
            if node.get('type') != 'mcq':
                continue
            
            options = node.get('options', [])
            if not options:
                continue
            
            option_ids = []
            for opt_idx, option in enumerate(options):
                # Check required fields
                if 'id' not in option:
                    self.errors.append(f"Node {node_idx} option {opt_idx} missing 'id' field")
                
                if 'label' not in option or not option['label'].strip():
                    self.errors.append(f"Node {node_idx} option {opt_idx} missing or empty 'label'")
                
                # Check duplicate option IDs within node
                opt_id = option.get('id')
                if opt_id:
                    if opt_id in option_ids:
                        self.errors.append(f"Node {node_idx} has duplicate option ID: '{opt_id}'")
                    else:
                        option_ids.append(opt_id)
                
                # Validate next_node_id
                next_node_id = option.get('next_node_id')
                if next_node_id and next_node_id not in self.node_map:
                    self.errors.append(f"Node {node_idx} option '{option.get('label', opt_idx)}' references non-existent node: '{next_node_id}'")
                
                # Check conflicting options
                if option.get('stop') and next_node_id:
                    self.warnings.append(f"Node {node_idx} option '{option.get('label', opt_idx)}' has both stop=true and next_node_id. next_node_id will be ignored.")
                
                # Check option label length
                label = option.get('label', '')
                if len(label) > 500:
                    self.errors.append(f"Node {node_idx} option {opt_idx} label too long (max 500 characters)")
    
    def _check_orphaned_nodes(self):
        """Check for nodes that are not connected"""
        if len(self.nodes) <= 1:
            return
        
        connected_nodes = set()
        for edge in self.edges:
            connected_nodes.add(edge.get('source'))
            connected_nodes.add(edge.get('target'))
        
        # Also check option connections
        for node in self.nodes:
            if node.get('type') == 'mcq':
                for option in node.get('options', []):
                    next_node = option.get('next_node_id')
                    if next_node:
                        connected_nodes.add(node['id'])
                        connected_nodes.add(next_node)
        
        all_node_ids = set(node['id'] for node in self.nodes)
        orphaned = all_node_ids - connected_nodes
        
        if orphaned:
            self.warnings.append(f"Orphaned nodes (not connected): {list(orphaned)}")
    
    def _check_start_nodes(self):
        """Check for proper start node designation"""
        start_nodes = [node for node in self.nodes if node.get('is_start_node')]
        
        if not start_nodes:
            self.warnings.append("No start node defined. Consider marking one node as the starting point.")
        elif len(start_nodes) > 1:
            start_ids = [node['id'] for node in start_nodes]
            self.warnings.append(f"Multiple start nodes defined: {start_ids}")
    
    def _check_dead_ends(self):
        """Check for nodes that don't lead anywhere"""
        for node in self.nodes:
            node_id = node['id']
            has_outgoing = False
            
            # Check edges
            for edge in self.edges:
                if edge.get('source') == node_id:
                    has_outgoing = True
                    break
            
            # Check options for MCQ
            if not has_outgoing and node.get('type') == 'mcq':
                for option in node.get('options', []):
                    if option.get('next_node_id') or not option.get('stop'):
                        has_outgoing = True
                        break
            
            # Open questions without explicit connections are considered dead ends
            if not has_outgoing and node.get('type') == 'open':
                # Check if there are any edges from this node
                for edge in self.edges:
                    if edge.get('source') == node_id:
                        has_outgoing = True
                        break
                
                if not has_outgoing:
                    self.warnings.append(f"Node '{node_id}' appears to be a dead end (no outgoing connections)")
    
    def _check_circular_references(self):
        """Check for circular references in the workflow"""
        # Build adjacency list
        graph = defaultdict(list)
        
        # Add edges
        for edge in self.edges:
            source = edge.get('source')
            target = edge.get('target')
            if source and target:
                graph[source].append(target)
        
        # Add option connections
        for node in self.nodes:
            if node.get('type') == 'mcq':
                for option in node.get('options', []):
                    next_node = option.get('next_node_id')
                    if next_node and not option.get('stop'):
                        graph[node['id']].append(next_node)
        
        # DFS cycle detection
        visited = set()
        rec_stack = set()
        
        def has_cycle_util(node_id):
            visited.add(node_id)
            rec_stack.add(node_id)
            
            for neighbor in graph[node_id]:
                if neighbor not in visited:
                    if has_cycle_util(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            
            rec_stack.remove(node_id)
            return False
        
        for node in self.nodes:
            node_id = node['id']
            if node_id not in visited:
                if has_cycle_util(node_id):
                    self.warnings.append("Circular reference detected in workflow")
                    break
    
    def _check_unused_options(self):
        """Check for options that don't have proper flow control"""
        for node in self.nodes:
            if node.get('type') != 'mcq':
                continue
            
            for option in node.get('options', []):
                if not option.get('stop') and not option.get('next_node_id'):
                    # This option doesn't explicitly stop or go to next node
                    # It will use default "next" behavior
                    self.warnings.append(f"Node '{node['id']}' option '{option.get('label', 'unnamed')}' has no explicit flow control (will use default next behavior)")
    
    def _check_naming_conventions(self):
        """Check naming conventions and best practices"""
        for node in self.nodes:
            node_id = node['id']
            title = node.get('title', '')
            
            # Check for very short titles
            if len(title.strip()) < 3:
                self.warnings.append(f"Node '{node_id}' has very short title")
            
            # Check for excessive length
            if len(title) > 100:
                self.warnings.append(f"Node '{node_id}' title is quite long (consider shortening)")
            
            # Check question text
            question_text = node.get('question_text', '')
            if len(question_text.strip()) < 5:
                self.warnings.append(f"Node '{node_id}' has very short question text")


# Business Logic Validation Rules
VALIDATION_RULES = {
    'pre_save': [
        'Structure validation',
        'Node ID uniqueness',
        'Required fields check',
        'Data type validation',
        'Field length limits',
        'Reference integrity'
    ],
    'runtime': [
        'Workflow connectivity',
        'Start node existence',
        'Dead end detection',
        'Circular reference check',
        'Option flow validation',
        'Orphaned node check'
    ],
    'export': [
        'Complete workflow structure',
        'All nodes have proper content',
        'No broken references',
        'Export format compatibility'
    ]
}

# Content Validation Rules
CONTENT_RULES = {
    'node_title': {
        'max_length': 255,
        'min_length': 1,
        'required': True,
        'pattern': None
    },
    'question_text': {
        'max_length': 2000,
        'min_length': 1,
        'required': True,
        'pattern': None
    },
    'option_label': {
        'max_length': 500,
        'min_length': 1,
        'required': True,
        'pattern': None
    },
    'node_id': {
        'max_length': 50,
        'min_length': 1,
        'required': True,
        'pattern': r'^[a-zA-Z0-9_-]+$'
    }
}

# Workflow Limits
WORKFLOW_LIMITS = {
    'max_nodes': 200,
    'max_options_per_node': 20,
    'max_edges': 1000,
    'max_depth': 50,  # Maximum workflow depth
    'max_option_chain': 100  # Maximum option chain length
}


def validate_workflow_limits(workflow_data):
    """
    Validate workflow against system limits
    """
    errors = []
    nodes = workflow_data.get('nodes', [])
    edges = workflow_data.get('edges', [])
    
    if len(nodes) > WORKFLOW_LIMITS['max_nodes']:
        errors.append(f"Too many nodes ({len(nodes)}). Maximum allowed: {WORKFLOW_LIMITS['max_nodes']}")
    
    if len(edges) > WORKFLOW_LIMITS['max_edges']:
        errors.append(f"Too many edges ({len(edges)}). Maximum allowed: {WORKFLOW_LIMITS['max_edges']}")
    
    for node in nodes:
        options = node.get('options', [])
        if len(options) > WORKFLOW_LIMITS['max_options_per_node']:
            errors.append(f"Node '{node.get('id')}' has too many options ({len(options)}). Maximum allowed: {WORKFLOW_LIMITS['max_options_per_node']}")
    
    return errors


# Quick validation function for use in views
def quick_validate_workflow(workflow_data):
    """
    Quick validation for basic checks
    Returns: (is_valid, error_message)
    """
    try:
        validator = WorkflowValidator(workflow_data)
        is_valid, errors, warnings = validator.validate()
        
        if not is_valid:
            return False, "; ".join(errors[:3])  # Return first 3 errors
        
        # Check limits
        limit_errors = validate_workflow_limits(workflow_data)
        if limit_errors:
            return False, "; ".join(limit_errors[:3])
        
        return True, "Valid"
        
    except Exception as e:
        return False, f"Validation error: {str(e)}"