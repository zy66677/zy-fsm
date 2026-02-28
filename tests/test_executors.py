"""
测试远程执行器功能

测试任务执行器的注册、配置加载和远程调用
"""
import pytest
import json
from pathlib import Path
import sys

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.executors import ExecutorRegistry, LocalExecutor, RemoteServiceExecutor
from src.executors.config_loader import ExecutorConfigLoader
from src.serializer.json import JSONSerializer
from src.workflow import Workflow


class TestExecutorRegistry:
    """测试执行器注册中心"""

    def test_register_and_get_executor(self):
        """测试注册和获取执行器"""
        registry = ExecutorRegistry()
        executor = LocalExecutor(name="test_executor")

        registry.register("test_task", executor)

        retrieved = registry.get_executor("test_task")
        assert retrieved is executor
        assert retrieved.name == "test_executor"

    def test_default_executor(self):
        """测试默认执行器"""
        registry = ExecutorRegistry()
        default_executor = LocalExecutor(name="default")

        registry.set_default_executor(default_executor)

        # 未注册的任务类型应返回默认执行器
        executor = registry.get_executor("unknown_task")
        assert executor is default_executor

    def test_unregister_executor(self):
        """测试注销执行器"""
        registry = ExecutorRegistry()
        executor = LocalExecutor(name="test")

        registry.register("test_task", executor)
        assert registry.get_executor("test_task") is executor

        success = registry.unregister("test_task")
        assert success is True
        assert registry.get_executor("test_task") is None


class TestLocalExecutor:
    """测试本地执行器"""

    def test_execute_without_handler(self):
        """测试没有处理函数的执行"""
        executor = LocalExecutor()
        result = executor.execute("test_task", {"key": "value"})

        assert result['success'] is True
        assert result['data'] == {"key": "value"}
        assert result['error'] is None

    def test_execute_with_handler(self):
        """测试带处理函数的执行"""
        def handler(task_name, task_data):
            return {"result": task_data['value'] * 2}

        executor = LocalExecutor(task_handler=handler)
        result = executor.execute("test_task", {"value": 10})

        assert result['success'] is True
        assert result['data']['result'] == 20

    def test_health_check(self):
        """测试健康检查"""
        executor = LocalExecutor()
        assert executor.health_check() is True


class TestConfigLoader:
    """测试配置加载器"""

    def test_load_from_dict(self):
        """测试从字典加载配置"""
        config = {
            "executors": [
                {
                    "task_type": "local_task",
                    "executor_type": "local"
                }
            ],
            "default_executor": {
                "executor_type": "local"
            }
        }

        registry = ExecutorConfigLoader.load_from_dict(config)

        assert len(registry) == 1
        executor = registry.get_executor("local_task")
        assert executor is not None
        assert isinstance(executor, LocalExecutor)

    def test_load_remote_executor_config(self):
        """测试加载远程执行器配置"""
        config = {
            "executors": [
                {
                    "task_type": "send_email",
                    "executor_type": "remote",
                    "service_url": "http://localhost:8001",
                    "timeout": 30,
                    "max_retries": 3
                }
            ]
        }

        registry = ExecutorConfigLoader.load_from_dict(config)

        executor = registry.get_executor("send_email")
        assert executor is not None
        assert isinstance(executor, RemoteServiceExecutor)
        assert executor.service_url == "http://localhost:8001"
        assert executor.timeout == 30


class TestWorkflowWithExecutors:
    """测试Workflow与执行器集成"""

    def test_workflow_with_local_executor(self):
        """测试Workflow使用本地执行器"""
        # 创建简单的workflow JSON
        workflow_json = {
            "task_specs": {
                "Start": {
                    "class": "StartTask",
                    "name": "Start",
                    "outputs": ["task1"]
                },
                "task1": {
                    "class": "Simple",
                    "name": "task1",
                    "outputs": ["End"]
                },
                "End": {
                    "class": "Simple",
                    "name": "End",
                    "outputs": []
                }
            }
        }

        # 创建执行器注册中心
        registry = ExecutorRegistry()

        # 注册task1的执行器
        def task1_handler(task_name, task_data):
            return {"processed": True, "task": task_name}

        executor = LocalExecutor(name="task1_executor", task_handler=task1_handler)
        registry.register("task1", executor)

        # 反序列化并执行workflow
        serializer = JSONSerializer()
        wf_spec = serializer.deserialize_workflow_spec(json.dumps(workflow_json))
        workflow = Workflow(wf_spec)

        # 注入执行器注册中心
        workflow.executor_registry = registry

        # 执行workflow
        workflow.run_all(halt_on_manual=False)

        # 验证结果
        assert workflow.is_completed()

        # 检查task1的数据
        task1_tasks = workflow.get_tasks(spec_name="task1")
        assert len(task1_tasks) > 0
        task1 = task1_tasks[0]
        assert task1.data.get('processed') is True
        assert task1.data.get('task') == 'task1'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
