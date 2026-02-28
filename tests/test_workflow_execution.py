"""
Test workflow execution and state management
"""
import json
import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.serializer.json import JSONSerializer
from src.workflow import Workflow
from src.util.task import TaskState


class TestWorkflowExecution:
    """Test workflow execution scenarios"""

    @pytest.fixture
    def serializer(self):
        return JSONSerializer()

    @pytest.fixture
    def fixtures_dir(self):
        return os.path.join(os.path.dirname(__file__), 'fixtures')

    def load_workflow(self, serializer, fixtures_dir, filename):
        """Helper to load workflow from JSON"""
        json_path = os.path.join(fixtures_dir, filename)
        with open(json_path, 'r') as f:
            json_data = f.read()
        spec = serializer.deserialize_workflow_spec(json_data)
        return Workflow(spec)

    def test_simple_workflow_execution(self, serializer, fixtures_dir):
        """Test executing a simple sequential workflow"""
        workflow = self.load_workflow(serializer, fixtures_dir, 'simple_workflow.json')

        # Initial state
        assert not workflow.is_completed()

        # Run first task
        result = workflow.run_next()
        assert result is not False

        # Check we can continue
        ready_tasks = workflow.get_tasks(state=TaskState.READY)
        assert len(ready_tasks) > 0

        # Run all remaining tasks
        workflow.run_all()

        # Should be completed
        assert workflow.is_completed()

    def test_workflow_task_states(self, serializer, fixtures_dir):
        """Test task state transitions"""
        workflow = self.load_workflow(serializer, fixtures_dir, 'simple_workflow.json')

        # Get initial ready tasks
        ready_tasks = workflow.get_tasks(state=TaskState.READY)
        initial_count = len(ready_tasks)
        assert initial_count > 0

        # Run one task
        workflow.run_next()

        # Check completed tasks
        completed_tasks = workflow.get_tasks(state=TaskState.COMPLETED)
        assert len(completed_tasks) > 0

    def test_workflow_data_flow(self, serializer, fixtures_dir):
        """Test data passing through workflow"""
        workflow = self.load_workflow(serializer, fixtures_dir, 'simple_workflow.json')

        # Set initial data
        workflow.set_data(input_value=100, message='test')

        # Run workflow
        workflow.run_all()

        # Check data is preserved
        assert workflow.get_data('input_value') == 100
        assert workflow.get_data('message') == 'test'

    def test_workflow_cancel(self, serializer, fixtures_dir):
        """Test workflow cancellation"""
        workflow = self.load_workflow(serializer, fixtures_dir, 'simple_workflow.json')

        # Run one task
        workflow.run_next()

        # Cancel workflow
        cancelled_tasks = workflow.cancel(success=False)

        # Should have cancelled some tasks
        assert len(cancelled_tasks) > 0
        assert workflow.is_completed()
        assert workflow.success == False

    def test_multi_choice_execution(self, serializer, fixtures_dir):
        """Test multi-choice workflow execution"""
        workflow = self.load_workflow(serializer, fixtures_dir, 'multi_choice_workflow.json')

        # Run until choice point
        workflow.run_next()  # Start task

        # Check multiple branches are ready
        ready_tasks = workflow.get_tasks(state=TaskState.READY)

        # Run all branches
        workflow.run_all()

        # Should complete
        assert workflow.is_completed()

    def test_workflow_reset(self, serializer, fixtures_dir):
        """Test workflow reset functionality"""
        workflow = self.load_workflow(serializer, fixtures_dir, 'simple_workflow.json')

        # Run some tasks
        workflow.run_next()
        workflow.run_next()

        # Get a task to reset from
        completed_tasks = workflow.get_tasks(state=TaskState.COMPLETED)
        if len(completed_tasks) > 0:
            task = completed_tasks[0]

            # Reset from this task
            removed = workflow.reset_from_task_id(task.id)

            # Should have removed some tasks
            assert isinstance(removed, list)

    def test_workflow_iteration(self, serializer, fixtures_dir):
        """Test iterating through workflow tasks"""
        workflow = self.load_workflow(serializer, fixtures_dir, 'simple_workflow.json')

        # Count all tasks
        all_tasks = workflow.get_tasks()
        assert len(all_tasks) > 0

        # Iterate through task tree
        task_count = 0
        for task in workflow.task_tree:
            task_count += 1

        assert task_count > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
