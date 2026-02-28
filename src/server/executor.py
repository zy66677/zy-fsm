"""Workflow执行器 - 负责反序列化和执行workflow"""
import logging
from typing import Dict, Any, Optional
from datetime import datetime
import json

from ..workflow import Workflow
from ..serializer.json import JSONSerializer
from ..executors.registry import ExecutorRegistry

logger = logging.getLogger(__name__)


class WorkflowExecutor:
    """Workflow执行器"""

    def __init__(self, executor_registry: Optional[ExecutorRegistry] = None):
        """
        Args:
            executor_registry: 执行器注册中心，用于任务的远程执行
        """
        self.serializer = JSONSerializer()
        self.executor_registry = executor_registry or ExecutorRegistry()

    def execute_from_dict(self, workflow_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        从WorkflowSpec字典创建并执行新的workflow实例

        Args:
            workflow_data: WorkflowSpec的字典数据（包含task_specs字段）

        Returns:
            执行结果字典
        """
        start_time = datetime.now()
        result = {
            'success': False,
            'workflow_id': None,
            'workflow_name': None,
            'start_time': start_time.isoformat(),
            'end_time': None,
            'duration_ms': None,
            'completed': False,
            'error': None,
            'data': {},
            'task_count': 0
        }

        try:
            # 将字典转换为JSON字符串
            spec_json = json.dumps(workflow_data)

            # 反序列化WorkflowSpec
            wf_spec = self.serializer.deserialize_workflow_spec(spec_json)
            result['workflow_name'] = wf_spec.name

            # 校验workflow完整性
            validation_errors = wf_spec.validate()
            if validation_errors:
                error_msg = '; '.join(validation_errors)
                result['error'] = f"Workflow校验失败: {error_msg}"
                logger.error(f"Workflow校验失败: {wf_spec.name} - {error_msg}")
                return result

            # 创建新的Workflow实例
            workflow = Workflow(wf_spec)
            result['workflow_id'] = str(workflow.task_tree.id)

            # 将执行器注册中心注入到workflow中
            workflow.executor_registry = self.executor_registry

            logger.info(f"开始执行workflow: {wf_spec.name} (ID: {result['workflow_id']})")

            # 执行所有任务
            workflow.run_all(halt_on_manual=False)

            # 收集执行结果
            result['success'] = True
            result['completed'] = workflow.is_completed()
            result['data'] = workflow.data.copy()
            result['task_count'] = len(workflow.tasks)

            logger.info(f"Workflow执行完成: {wf_spec.name}, "
                       f"任务数: {result['task_count']}, "
                       f"完成状态: {result['completed']}")

        except Exception as e:
            result['error'] = str(e)
            logger.error(f"Workflow执行失败: {str(e)}", exc_info=True)

        finally:
            end_time = datetime.now()
            result['end_time'] = end_time.isoformat()
            result['duration_ms'] = int((end_time - start_time).total_seconds() * 1000)

        return result


# 全局单例
_executor_instance: Optional[WorkflowExecutor] = None


def get_executor() -> WorkflowExecutor:
    """获取执行器单例"""
    global _executor_instance
    if _executor_instance is None:
        _executor_instance = WorkflowExecutor()
    return _executor_instance
