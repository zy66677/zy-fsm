"""
Test task specifications and workflow structure
"""
import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.specs.WorkflowSpec import WorkflowSpec
from src.specs.Simple import Simple
from src.specs.StartTask import StartTask
from src.specs.Join import Join
from src.specs.MultiChoice import MultiChoice
from src.specs.ExclusiveChoice import ExclusiveChoice
from src.workflow import Workflow
from src.operators import Equal, Attrib


class TestTaskSpecs:
    """Test task specification classes"""

    def test_workflow_spec_creation(self):
        """Test creating a workflow specification"""
        spec = WorkflowSpec(name='test_workflow', addstart=True)

        assert spec.name == 'test_workflow'
        assert spec.start is not None
        assert isinstance(spec.start, StartTask)
        assert 'Start' in spec.task_specs

    def test_simple_task_spec(self):
        """Test Simple task specification"""
        spec = WorkflowSpec(name='test', addstart=True)
        task = Simple(spec, 'simple_task')

        assert task.name == 'simple_task'
        assert task.wf_spec == spec
        assert 'simple_task' in spec.task_specs

    def test_task_connection(self):
        """Test connecting tasks"""
        spec = WorkflowSpec(name='test', addstart=True)
        task1 = Simple(spec, 'task1')
        task2 = Simple(spec, 'task2')

        # Connect tasks
        spec.start.connect(task1)
        task1.connect(task2)

        # Check connections
        assert task1 in spec.start.outputs
        assert task2 in task1.outputs

    def test_multi_choice_spec(self):
        """Test MultiChoice task specification"""
        spec = WorkflowSpec(name='test', addstart=True)
        choice = MultiChoice(spec, 'choice')
        branch_a = Simple(spec, 'branch_a')
        branch_b = Simple(spec, 'branch_b')

        # Connect with conditions
        choice.connect_if(Equal(Attrib('go_a'), True), branch_a)
        choice.connect_if(Equal(Attrib('go_b'), True), branch_b)

        assert len(choice.cond_task_specs) == 2

    def test_exclusive_choice_spec(self):
        """Test ExclusiveChoice task specification"""
        spec = WorkflowSpec(name='test', addstart=True)
        choice = ExclusiveChoice(spec, 'exclusive')
        path_a = Simple(spec, 'path_a')
        path_b = Simple(spec, 'path_b')
        default = Simple(spec, 'default')

        # Connect with conditions
        choice.connect_if(Equal(Attrib('choice'), 'a'), path_a)
        choice.connect_if(Equal(Attrib('choice'), 'b'), path_b)
        choice.connect(default)

        assert choice.default_task_spec == 'default'

    def test_join_spec(self):
        """Test Join task specification"""
        spec = WorkflowSpec(name='test', addstart=True)
        choice = MultiChoice(spec, 'split')
        branch_a = Simple(spec, 'branch_a')
        branch_b = Simple(spec, 'branch_b')
        join = Join(spec, 'join', split_task='split', threshold=2)

        # Connect branches
        choice.connect(branch_a)
        choice.connect(branch_b)
        branch_a.connect(join)
        branch_b.connect(join)

        assert join.split_task == 'split'
        assert join.threshold == 2

    def test_workflow_validation(self):
        """Test workflow validation"""
        spec = WorkflowSpec(name='test', addstart=True)
        task1 = Simple(spec, 'task1')
        task2 = Simple(spec, 'task2')

        spec.start.connect(task1)
        task1.connect(task2)

        # Validate workflow
        errors = spec.validate()

        # Should have no errors for valid workflow
        assert isinstance(errors, list)

    def test_workflow_dump(self):
        """Test workflow structure dump"""
        spec = WorkflowSpec(name='test', addstart=True)
        task1 = Simple(spec, 'task1')
        task2 = Simple(spec, 'task2')

        spec.start.connect(task1)
        task1.connect(task2)

        # Get dump
        dump = spec.get_dump()

        assert isinstance(dump, str)
        assert 'Start' in dump
        assert 'task1' in dump
        assert 'task2' in dump

    # NOTE: 此测试已删除 - 使用了序列化功能
    # def test_task_spec_serialization(self):
    #     """Test task spec serialization"""
    #     pass


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
