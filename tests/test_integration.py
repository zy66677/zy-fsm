"""
Integration tests for complete workflow scenarios
"""
import json
import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.serializer.json import JSONSerializer
from src.workflow import Workflow
from src.util.task import TaskState


class TestIntegration:
    """Integration tests for complete workflow scenarios"""

    @pytest.fixture
    def serializer(self):
        return JSONSerializer()

    @pytest.fixture
    def fixtures_dir(self):
        return os.path.join(os.path.dirname(__file__), 'fixtures')

    # NOTE: 此测试已删除 - 使用了序列化功能
    # def test_complete_workflow_lifecycle(self, serializer, fixtures_dir):
    #     """Test complete workflow lifecycle: load, execute, serialize, restore"""
    #     pass

    def test_multi_branch_workflow(self, serializer, fixtures_dir):
        """Test workflow with multiple parallel branches"""
        json_path = os.path.join(fixtures_dir, 'multi_choice_workflow.json')
        with open(json_path, 'r') as f:
            json_data = f.read()

        spec = serializer.deserialize_workflow_spec(json_data)
        workflow = Workflow(spec)

        # Execute workflow
        workflow.run_all()

        # Check both branches executed
        completed_tasks = workflow.get_tasks(state=TaskState.COMPLETED)
        task_names = [t.task_spec.name for t in completed_tasks]

        assert 'branch_a' in task_names
        assert 'branch_b' in task_names
        assert 'join' in task_names

    def test_workflow_with_conditions(self, serializer, fixtures_dir):
        """Test workflow with conditional branching"""
        json_path = os.path.join(fixtures_dir, 'exclusive_choice_workflow.json')
        with open(json_path, 'r') as f:
            json_data = f.read()

        spec = serializer.deserialize_workflow_spec(json_data)
        workflow = Workflow(spec)

        # Set condition data
        workflow.set_data(condition_a=True)

        # Execute
        workflow.run_all()

        # Verify workflow completed
        assert workflow.is_completed()

    def test_workflow_error_handling(self, serializer, fixtures_dir):
        """Test workflow error handling"""
        json_path = os.path.join(fixtures_dir, 'simple_workflow.json')
        with open(json_path, 'r') as f:
            json_data = f.read()

        spec = serializer.deserialize_workflow_spec(json_data)
        workflow = Workflow(spec)

        # Get a task
        task = workflow.get_next_task(state=TaskState.READY)

        if task:
            # Manually mark as error
            task.error()

            # Check error state
            assert task.has_state(TaskState.ERROR)

    # NOTE: 此测试已删除 - 使用了序列化功能
    # def test_workflow_persistence(self, serializer, fixtures_dir, tmp_path):
    #     """Test saving and loading workflow to/from file"""
    #     pass

    def test_multiple_workflows_isolation(self, serializer, fixtures_dir):
        """Test that multiple workflow instances are isolated"""
        json_path = os.path.join(fixtures_dir, 'simple_workflow.json')
        with open(json_path, 'r') as f:
            json_data = f.read()

        spec = serializer.deserialize_workflow_spec(json_data)

        # Create two workflow instances
        workflow1 = Workflow(spec)
        workflow2 = Workflow(spec)

        # Set different data
        workflow1.set_data(instance='first')
        workflow2.set_data(instance='second')

        # Verify isolation
        assert workflow1.get_data('instance') == 'first'
        assert workflow2.get_data('instance') == 'second'

        # Execute independently
        workflow1.run_next()
        workflow2.run_all()

        # Verify different states
        assert workflow1.is_completed() != workflow2.is_completed()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
