"""本地任务执行器"""
import logging
from typing import Dict, Any, Callable, Optional
from .base import TaskExecutor

logger = logging.getLogger(__name__)


class LocalExecutor(TaskExecutor):
    """本地任务执行器

    在当前进程中执行任务，适用于简单任务或测试场景
    """

    def __init__(self, name: str = "local_executor", task_handler: Optional[Callable] = None):
        """
        Args:
            name: 执行器名称
            task_handler: 可选的任务处理函数，接收(task_name, task_data)返回结果
        """
        super().__init__(name)
        self.task_handler = task_handler

    def execute(self, task_name: str, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """在本地执行任务

        Args:
            task_name: 任务名称
            task_data: 任务数据

        Returns:
            执行结果
        """
        try:
            logger.info(f"本地执行任务: {task_name}")

            if self.task_handler:
                result = self.task_handler(task_name, task_data)
                return {
                    'success': True,
                    'data': result if isinstance(result, dict) else {'result': result},
                    'error': None
                }
            else:
                # 默认行为：直接返回输入数据
                logger.warning(f"任务 {task_name} 没有配置处理函数，返回原始数据")
                return {
                    'success': True,
                    'data': task_data,
                    'error': None
                }

        except Exception as e:
            logger.error(f"本地执行任务失败: {task_name} - {str(e)}", exc_info=True)
            return {
                'success': False,
                'data': {},
                'error': str(e)
            }

    def health_check(self) -> bool:
        """本地执行器始终健康"""
        return True
