"""
Test operators and conditions
"""
import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.operators import (
    Equal, NotEqual, GreaterThan, LessThan, Match,
    Attrib, PathAttrib, Assign, valueof
)
from src.task import Task
from src.workflow import Workflow
from src.specs.WorkflowSpec import WorkflowSpec
from src.specs.Simple import Simple


class MockTask:
    """Mock task for testing operators"""
    def __init__(self, data=None):
        self.data = data or {}

    def get_data(self, key, default=None):
        return self.data.get(key, default)

    def collect_log_extras(self, dct=None):
        return {}


class TestOperators:
    """Test operator functionality"""

    def test_equal_operator(self):
        """Test Equal operator"""
        task = MockTask({'value': 10})

        # Test equal values
        op = Equal(Attrib('value'), 10)
        assert op._matches(task) == True

        # Test unequal values
        op = Equal(Attrib('value'), 20)
        assert op._matches(task) == False

    def test_not_equal_operator(self):
        """Test NotEqual operator"""
        task = MockTask({'value': 10})

        op = NotEqual(Attrib('value'), 20)
        assert op._matches(task) == True

        op = NotEqual(Attrib('value'), 10)
        assert op._matches(task) == False

    def test_greater_than_operator(self):
        """Test GreaterThan operator"""
        task = MockTask({'value': 15})

        op = GreaterThan(Attrib('value'), 10)
        assert op._matches(task) == True

        op = GreaterThan(Attrib('value'), 20)
        assert op._matches(task) == False

    def test_less_than_operator(self):
        """Test LessThan operator"""
        task = MockTask({'value': 5})

        op = LessThan(Attrib('value'), 10)
        assert op._matches(task) == True

        op = LessThan(Attrib('value'), 3)
        assert op._matches(task) == False

    def test_match_operator(self):
        """Test Match (regex) operator"""
        task = MockTask({'text': 'hello world'})

        op = Match(r'hello', Attrib('text'))
        assert op._matches(task) == True

        op = Match(r'goodbye', Attrib('text'))
        assert op._matches(task) == False

    def test_attrib_valueof(self):
        """Test Attrib with valueof function"""
        task = MockTask({'name': 'test', 'count': 42})

        # Test getting attribute value
        value = valueof(task, Attrib('name'))
        assert value == 'test'

        value = valueof(task, Attrib('count'))
        assert value == 42

        # Test default value
        value = valueof(task, Attrib('missing'), default='default')
        assert value == 'default'

    def test_path_attrib(self):
        """Test PathAttrib for nested data access"""
        task = MockTask({
            'user': {
                'profile': {
                    'name': 'John'
                }
            }
        })

        # Test nested path access
        value = valueof(task, PathAttrib('user/profile/name'))
        assert value == 'John'

        # Test missing path
        value = valueof(task, PathAttrib('user/missing/path'), default='not_found')
        assert value == 'not_found'

    def test_assign_operator(self):
        """Test Assign operator"""
        # Create a simple workflow for testing
        spec = WorkflowSpec(name='test', addstart=True)
        task_spec = Simple(spec, 'task1')
        spec.start.connect(task_spec)

        workflow = Workflow(spec)
        task = workflow.get_next_task(state=0x10)  # READY

        # Test assigning static value
        assign = Assign('result', right=100)
        assign.assign(task, task)
        assert task.get_data('result') == 100

        # Test assigning from attribute
        task.set_data(source=200)
        assign = Assign('target', right_attribute='source')
        assign.assign(task, task)
        assert task.get_data('target') == 200

    # NOTE: 此测试已删除 - 使用了序列化功能
    # def test_operator_serialization(self):
    #     """Test operator serialization"""
    #     pass


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
