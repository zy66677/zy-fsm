"""
Test workflow JSON serialization and deserialization
"""
import json
import os
import sys
import pytest

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.serializer.json import JSONSerializer
from src.specs.WorkflowSpec import WorkflowSpec
from src.workflow import Workflow


class TestJSONSerialization:
    """Test JSON serialization and deserialization of workflows"""

    @pytest.fixture
    def serializer(self):
        """Create a JSON serializer"""
        return JSONSerializer()

    @pytest.fixture
    def fixtures_dir(self):
        """Get fixtures directory path"""
        return os.path.join(os.path.dirname(__file__), 'fixtures')

    def test_load_simple_workflow(self, serializer, fixtures_dir):
        """Test loading a simple sequential workflow from JSON"""
        json_path = os.path.join(fixtures_dir, 'simple_workflow.json')

        with open(json_path, 'r') as f:
            json_data = f.read()

        # Deserialize workflow spec
        spec = serializer.deserialize_workflow_spec(json_data)

        assert spec.name == 'simple_workflow'
        assert spec.description == 'A simple sequential workflow'
        assert 'Start' in spec.task_specs
        assert 'task1' in spec.task_specs
        assert 'task2' in spec.task_specs

    def test_load_multi_choice_workflow(self, serializer, fixtures_dir):
        """Test loading a multi-choice workflow from JSON"""
        json_path = os.path.join(fixtures_dir, 'multi_choice_workflow.json')

        with open(json_path, 'r') as f:
            json_data = f.read()

        # Deserialize workflow spec
        spec = serializer.deserialize_workflow_spec(json_data)

        assert spec.name == 'multi_choice_workflow'
        assert 'choice' in spec.task_specs
        assert 'branch_a' in spec.task_specs
        assert 'branch_b' in spec.task_specs
        assert 'join' in spec.task_specs

    def test_load_exclusive_choice_workflow(self, serializer, fixtures_dir):
        """Test loading an exclusive choice workflow from JSON"""
        json_path = os.path.join(fixtures_dir, 'exclusive_choice_workflow.json')

        with open(json_path, 'r') as f:
            json_data = f.read()

        # Deserialize workflow spec
        spec = serializer.deserialize_workflow_spec(json_data)

        assert spec.name == 'exclusive_choice_workflow'
        assert 'decision' in spec.task_specs
        assert 'path_a' in spec.task_specs
        assert 'path_b' in spec.task_specs
        assert 'default_path' in spec.task_specs

    # NOTE: 此测试已删除 - 使用了序列化功能
    # def test_serialize_and_deserialize_workflow(self, serializer, fixtures_dir):
    #     """Test round-trip serialization: JSON -> Spec -> JSON"""
    #     pass

    def test_workflow_execution_from_json(self, serializer, fixtures_dir):
        """Test creating and executing a workflow from JSON"""
        json_path = os.path.join(fixtures_dir, 'simple_workflow.json')

        with open(json_path, 'r') as f:
            json_data = f.read()

        # Deserialize workflow spec
        spec = serializer.deserialize_workflow_spec(json_data)

        # Create workflow instance
        workflow = Workflow(spec)

        # Check initial state
        assert workflow.is_completed() == False

        # Get ready tasks
        ready_tasks = workflow.get_tasks(state=0x10)  # READY state
        assert len(ready_tasks) > 0

    # NOTE: 此测试已删除 - 使用了序列化功能
    # def test_workflow_serialization_with_data(self, serializer, fixtures_dir):
    #     """Test workflow serialization with runtime data"""
    #     pass


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
