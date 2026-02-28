"""执行器注册中心"""
import logging
from typing import Dict, Optional, List
from .base import TaskExecutor

logger = logging.getLogger(__name__)


class ExecutorRegistry:
    """执行器注册中心

    管理任务类型与执行器的映射关系，支持任务路由到不同的执行服务
    """

    def __init__(self):
        """初始化注册中心"""
        self._executors: Dict[str, TaskExecutor] = {}
        self._default_executor: Optional[TaskExecutor] = None

    def register(self, task_type: str, executor: TaskExecutor) -> None:
        """注册任务类型的执行器

        Args:
            task_type: 任务类型名称（对应TaskSpec的name）
            executor: 执行器实例
        """
        if task_type in self._executors:
            logger.warning(f"任务类型 {task_type} 的执行器被覆盖")

        self._executors[task_type] = executor
        logger.info(f"注册执行器: {task_type} -> {executor}")

    def unregister(self, task_type: str) -> bool:
        """注销任务类型的执行器

        Args:
            task_type: 任务类型名称

        Returns:
            bool: 是否成功注销
        """
        if task_type in self._executors:
            executor = self._executors.pop(task_type)
            logger.info(f"注销执行器: {task_type} -> {executor}")
            return True
        return False

    def get_executor(self, task_type: str) -> Optional[TaskExecutor]:
        """获取任务类型对应的执行器

        Args:
            task_type: 任务类型名称

        Returns:
            TaskExecutor或None: 如果找不到则返回默认执行器或None
        """
        executor = self._executors.get(task_type)
        if executor is None:
            if self._default_executor:
                logger.debug(f"任务类型 {task_type} 未注册执行器，使用默认执行器")
                return self._default_executor
            else:
                logger.warning(f"任务类型 {task_type} 未注册执行器且无默认执行器")
        return executor

    def set_default_executor(self, executor: TaskExecutor) -> None:
        """设置默认执行器

        当任务类型没有注册专用执行器时，使用默认执行器

        Args:
            executor: 默认执行器实例
        """
        self._default_executor = executor
        logger.info(f"设置默认执行器: {executor}")

    def get_all_task_types(self) -> List[str]:
        """获取所有已注册的任务类型

        Returns:
            任务类型列表
        """
        return list(self._executors.keys())

    def health_check_all(self) -> Dict[str, bool]:
        """检查所有执行器的健康状态

        Returns:
            任务类型到健康状态的映射
        """
        health_status = {}
        for task_type, executor in self._executors.items():
            try:
                health_status[task_type] = executor.health_check()
            except Exception as e:
                logger.error(f"执行器健康检查失败: {task_type} - {str(e)}")
                health_status[task_type] = False

        if self._default_executor:
            try:
                health_status['_default'] = self._default_executor.health_check()
            except Exception as e:
                logger.error(f"默认执行器健康检查失败: {str(e)}")
                health_status['_default'] = False

        return health_status

    def clear(self) -> None:
        """清空所有注册的执行器"""
        count = len(self._executors)
        self._executors.clear()
        self._default_executor = None
        logger.info(f"清空注册中心，共移除 {count} 个执行器")

    def __len__(self) -> int:
        """返回已注册执行器的数量"""
        return len(self._executors)

    def __repr__(self) -> str:
        return f"<ExecutorRegistry(executors={len(self._executors)}, default={self._default_executor is not None})>"
