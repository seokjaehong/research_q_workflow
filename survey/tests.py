# backend/survey/tests.py
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
import json
import tempfile
import os

from .models import Workflow, QuestionNode, Option, WorkflowExport
from .validators import WorkflowValidator, quick_validate_workflow
from .export import create_workflow_docx


class WorkflowModelTest(TestCase):
    """Test Workflow model functionality"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        self.sample_workflow_data = {
            "nodes": [
                {
                    "id": "node_1",
                    "title": "Test Question",
                    "question_text": "What is your age?",
                    "type": "mcq",
                    "options": [
                        {"id": "opt_1", "label": "20-30", "next_node_id": None, "stop": False},
                        {"id": "opt_2", "label": "30-40", "next_node_id": None, "stop": True}
                    ],
                    "meta": {"x": 100, "y": 100, "width": 250, "height": 150}
                }
            ],
            "edges": []
        }
    
    def test_create_workflow(self):
        """Test workflow creation"""
        workflow = Workflow.objects.create(
            title="Test Workflow",
            description="Test description",
            owner=self.user,
            workflow_data=self.sample_workflow_data
        )
        
        self.assertEqual(workflow.title, "Test Workflow")
        self.assertEqual(workflow.owner, self.user)
        self.assertEqual(workflow.version, 1)
        self.assertTrue(workflow.is_active)
    
    def test_get_nodes(self):
        """Test get_nodes method"""
        workflow = Workflow.objects.create(
            title="Test Workflow",
            owner=self.user,
            workflow_data=self.sample_workflow_data
        )
        
        nodes = workflow.get_nodes()
        self.assertEqual(len(nodes), 1)
        self.assertEqual(nodes[0]['id'], 'node_1')
    
    def test_validate_workflow(self):
        """Test workflow validation"""
        workflow = Workflow.objects.create(
            title="Test Workflow",
            owner=self.user,
            workflow_data=self.sample_workflow_data
        )
        
        is_valid, message = workflow.validate_workflow()
        self.assertTrue(is_valid)
        self.assertEqual(message, "Valid")


class WorkflowValidatorTest(TestCase):
    """Test WorkflowValidator functionality"""
    
    def setUp(self):
        self.valid_data = {
            "nodes": [
                {
                    "id": "node_1",
                    "title": "Question 1",
                    "question_text": "What is your name?",
                    "type": "open",
                    "options": [],
                    "meta": {"x": 0, "y": 0}
                },
                {
                    "id": "node_2", 
                    "title": "Question 2",
                    "question_text": "Choose your age group",
                    "type": "mcq",
                    "options": [
                        {"id": "opt_1", "label": "18-25", "next_node_id": None, "stop": False}
                    ],
                    "meta": {"x": 100, "y": 0}
                }
            ],
            "edges": [
                {"source": "node_1", "target": "node_2"}
            ]
        }
    
    def test_valid_workflow(self):
        """Test validation of valid workflow"""
        validator = WorkflowValidator(self.valid_data)
        is_valid, errors, warnings = validator.validate()
        
        self.assertTrue(is_valid)
        self.assertEqual(len(errors), 0)
    
    def test_missing_nodes(self):
        """Test validation with missing nodes"""
        invalid_data = {"edges": []}
        validator = WorkflowValidator(invalid_data)
        is_valid, errors, warnings = validator.validate()
        
        self.assertFalse(is_valid)
        self.assertIn("Missing 'nodes' key", str(errors))
    
    def test_duplicate_node_ids(self):
        """Test validation with duplicate node IDs"""
        invalid_data = {
            "nodes": [
                {"id": "node_1", "title": "Q1", "question_text": "Text1", "type": "open"},
                {"id": "node_1", "title": "Q2", "question_text": "Text2", "type": "open"}
            ],
            "edges": []
        }
        validator = WorkflowValidator(invalid_data)
        is_valid, errors, warnings = validator.validate()
        
        self.assertFalse(is_valid)
        self.assertTrue(any("Duplicate node ID" in error for error in errors))
    
    def test_mcq_without_options(self):
        """Test MCQ node without options"""
        invalid_data = {
            "nodes": [
                {"id": "node_1", "title": "Q1", "question_text": "Choose one", "type": "mcq"}
            ],
            "edges": []
        }
        validator = WorkflowValidator(invalid_data)
        is_valid, errors, warnings = validator.validate()
        
        self.assertFalse(is_valid)
        self.assertTrue(any("must have at least one option" in error for error in errors))
    
    def test_invalid_edge_reference(self):
        """Test edge referencing non-existent node"""
        invalid_data = {
            "nodes": [
                {"id": "node_1", "title": "Q1", "question_text": "Text", "type": "open"}
            ],
            "edges": [
                {"source": "node_1", "target": "non_existent"}
            ]
        }
        validator = WorkflowValidator(invalid_data)
        is_valid, errors, warnings = validator.validate()
        
        self.assertFalse(is_valid)
        self.assertTrue(any("non-existent target node" in error for error in errors))


class WorkflowAPITest(APITestCase):
    """Test Workflow API endpoints"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        # Get JWT token
        refresh = RefreshToken.for_user(self.user)
        self.access_token = str(refresh.access_token)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
        
        self.workflow_data = {
            "title": "API Test Workflow",
            "description": "Test workflow for API",
            "workflow_data": {
                "nodes": [
                    {
                        "id": "node_1",
                        "title": "Test Question",
                        "question_text": "What is your favorite color?",
                        "type": "mcq",
                        "options": [
                            {"id": "opt_1", "label": "Red", "next_node_id": None, "stop": False},
                            {"id": "opt_2", "label": "Blue", "next_node_id": None, "stop": True}
                        ],
                        "meta": {"x": 0, "y": 0}
                    }
                ],
                "edges": []
            }
        }
    
    def test_create_workflow(self):
        """Test creating workflow via API"""
        url = reverse('workflow-list')
        response = self.client.post(url, self.workflow_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], self.workflow_data['title'])
        self.assertEqual(response.data['owner'], self.user.id)
    
    def test_get_workflow(self):
        """Test retrieving workflow"""
        workflow = Workflow.objects.create(
            title="Test Workflow",
            owner=self.user,
            workflow_data=self.workflow_data['workflow_data']
        )
        
        url = reverse('workflow-detail', kwargs={'pk': workflow.pk})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], workflow.title)
    
    def test_update_workflow(self):
        """Test updating workflow"""
        workflow = Workflow.objects.create(
            title="Original Title",
            owner=self.user,
            workflow_data=self.workflow_data['workflow_data']
        )
        
        updated_data = self.workflow_data.copy()
        updated_data['title'] = "Updated Title"
        
        url = reverse('workflow-detail', kwargs={'pk': workflow.pk})
        response = self.client.put(url, updated_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], "Updated Title")
        
        # Check version increment
        workflow.refresh_from_db()
        self.assertEqual(workflow.version, 2)
    
    def test_delete_workflow(self):
        """Test deleting workflow"""
        workflow = Workflow.objects.create(
            title="To Delete",
            owner=self.user,
            workflow_data=self.workflow_data['workflow_data']
        )
        
        url = reverse('workflow-detail', kwargs={'pk': workflow.pk})
        response = self.client.delete(url)
        
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Workflow.objects.filter(pk=workflow.pk).exists())
    
    def test_validate_workflow_endpoint(self):
        """Test workflow validation endpoint"""
        workflow = Workflow.objects.create(
            title="Test Workflow",
            owner=self.user,
            workflow_data=self.workflow_data['workflow_data']
        )
        
        url = reverse('workflow-validate-workflow', kwargs={'pk': workflow.pk})
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('is_valid', response.data)
        self.assertIn('warnings', response.data)
    
    def test_unauthorized_access(self):
        """Test unauthorized API access"""
        self.client.credentials()  # Remove credentials
        
        url = reverse('workflow-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_user_isolation(self):
        """Test that users can only access their own workflows"""
        other_user = User.objects.create_user(
            username='otheruser',
            password='otherpass123'
        )
        
        # Create workflow for other user
        other_workflow = Workflow.objects.create(
            title="Other User's Workflow",
            owner=other_user,
            workflow_data=self.workflow_data['workflow_data']
        )
        
        # Try to access with current user
        url = reverse('workflow-detail', kwargs={'pk': other_workflow.pk})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class WorkflowExportTest(TestCase):
    """Test workflow export functionality"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.workflow = Workflow.objects.create(
            title="Export Test Workflow",
            description="Test workflow for export",
            owner=self.user,
            workflow_data={
                "nodes": [
                    {
                        "id": "node_1",
                        "title": "Age Question",
                        "question_text": "What is your age group?",
                        "type": "mcq",
                        "options": [
                            {"id": "opt_1", "label": "18-25", "next_node_id": "node_2", "stop": False},
                            {"id": "opt_2", "label": "26-35", "next_node_id": "node_2", "stop": False},
                            {"id": "opt_3", "label": "36+", "next_node_id": None, "stop": True}
                        ],
                        "meta": {"x": 100, "y": 100}
                    },
                    {
                        "id": "node_2",
                        "title": "Feedback",
                        "question_text": "Please provide your feedback",
                        "type": "open",
                        "options": [],
                        "meta": {"x": 400, "y": 100}
                    }
                ],
                "edges": [
                    {"source": "node_1", "target": "node_2"}
                ]
            }
        )
    
    def test_docx_export(self):
        """Test DOCX export functionality"""
        with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as tmp_file:
            try:
                # Generate DOCX
                output_path = create_workflow_docx(self.workflow, tmp_file.name)
                
                # Check file was created
                self.assertTrue(os.path.exists(output_path))
                self.assertGreater(os.path.getsize(output_path), 0)
                
                # Check file is valid DOCX (basic check)
                with open(output_path, 'rb') as f:
                    header = f.read(4)
                    self.assertEqual(header[:2], b'PK')  # ZIP file signature
                
            finally:
                # Cleanup
                if os.path.exists(tmp_file.name):
                    os.unlink(tmp_file.name)


class QuestionNodeModelTest(TestCase):
    """Test QuestionNode model"""
    
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.workflow = Workflow.objects.create(
            title="Test Workflow",
            owner=self.user,
            workflow_data={"nodes": [], "edges": []}
        )
    
    def test_create_question_node(self):
        """Test creating question node"""
        node = QuestionNode.objects.create(
            id="test_node_1",
            workflow=self.workflow,
            title="Test Question",
            question_text="What is your name?",
            question_type="open"
        )
        
        self.assertEqual(node.id, "test_node_1")
        self.assertEqual(node.workflow, self.workflow)
        self.assertEqual(node.question_type, "open")
    
    def test_create_options(self):
        """Test creating options for MCQ node"""
        node = QuestionNode.objects.create(
            id="mcq_node_1",
            workflow=self.workflow,
            title="MCQ Question",
            question_text="Choose one:",
            question_type="mcq"
        )
        
        option1 = Option.objects.create(
            id="opt_1",
            node=node,
            label="Option 1",
            order_index=1
        )
        
        option2 = Option.objects.create(
            id="opt_2", 
            node=node,
            label="Option 2",
            next_node_id="next_node",
            order_index=2
        )
        
        self.assertEqual(node.options.count(), 2)
        self.assertEqual(option1.get_next_action(), "NEXT")
        self.assertEqual(option2.get_next_action(), "next_node")


# Test Data Fixtures
TEST_WORKFLOWS = {
    "simple_linear": {
        "nodes": [
            {"id": "q1", "title": "Question 1", "question_text": "Name?", "type": "open", "options": []},
            {"id": "q2", "title": "Question 2", "question_text": "Age?", "type": "mcq", 
             "options": [{"id": "opt1", "label": "18-25", "next_node_id": None, "stop": False}]}
        ],
        "edges": [{"source": "q1", "target": "q2"}]
    },
    
    "branching": {
        "nodes": [
            {"id": "start", "title": "Start", "question_text": "Are you over 18?", "type": "mcq",
             "options": [
                 {"id": "yes", "label": "Yes", "next_node_id": "adult_q", "stop": False},
                 {"id": "no", "label": "No", "next_node_id": None, "stop": True}
             ]},
            {"id": "adult_q", "title": "Adult Question", "question_text": "Your profession?", "type": "open", "options": []}
        ],
        "edges": [{"source": "start", "target": "adult_q"}]
    },
    
    "complex": {
        "nodes": [
            {"id": "demographics", "title": "Demographics", "question_text": "Age group?", "type": "mcq",
             "options": [
                 {"id": "young", "label": "18-30", "next_node_id": "tech_q", "stop": False},
                 {"id": "middle", "label": "31-50", "next_node_id": "career_q", "stop": False},
                 {"id": "senior", "label": "50+", "next_node_id": "retirement_q", "stop": False}
             ]},
            {"id": "tech_q", "title": "Technology", "question_text": "Favorite tech?", "type": "open", "options": []},
            {"id": "career_q", "title": "Career", "question_text": "Job satisfaction?", "type": "mcq",
             "options": [
                 {"id": "satisfied", "label": "Satisfied", "next_node_id": None, "stop": True},
                 {"id": "unsatisfied", "label": "Unsatisfied", "next_node_id": "feedback", "stop": False}
             ]},
            {"id": "retirement_q", "title": "Retirement", "question_text": "Retirement plans?", "type": "open", "options": []},
            {"id": "feedback", "title": "Feedback", "question_text": "Additional comments?", "type": "open", "options": []}
        ],
        "edges": [
            {"source": "demographics", "target": "tech_q"},
            {"source": "demographics", "target": "career_q"},
            {"source": "demographics", "target": "retirement_q"},
            {"source": "career_q", "target": "feedback"}
        ]
    }
}


# Performance Test
class PerformanceTest(TestCase):
    """Test performance with large workflows"""
    
    def test_large_workflow_validation(self):
        """Test validation performance with large workflow"""
        import time
        
        # Create large workflow (100 nodes)
        nodes = []
        edges = []
        
        for i in range(100):
            node = {
                "id": f"node_{i}",
                "title": f"Question {i}",
                "question_text": f"This is question number {i}?",
                "type": "mcq",
                "options": [
                    {"id": f"opt_{i}_1", "label": "Yes", "next_node_id": f"node_{i+1}" if i < 99 else None, "stop": False},
                    {"id": f"opt_{i}_2", "label": "No", "next_node_id": None, "stop": True}
                ],
                "meta": {"x": i * 50, "y": 100}
            }
            nodes.append(node)
            
            if i < 99:
                edges.append({"source": f"node_{i}", "target": f"node_{i+1}"})
        
        large_workflow_data = {"nodes": nodes, "edges": edges}
        
        # Test validation time
        start_time = time.time()
        validator = WorkflowValidator(large_workflow_data)
        is_valid, errors, warnings = validator.validate()
        validation_time = time.time() - start_time
        
        self.assertTrue(is_valid)
        self.assertLess(validation_time, 1.0)  # Should validate in under 1 second