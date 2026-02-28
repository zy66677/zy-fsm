"""任务执行器基类"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class TaskExecutor(ABC):
    """任务执行器抽象基类

    所有任务执行器都需要继承此类并实现execute和health_check方法
    """

    def __init__(self, name: str = "base_executor"):
        """
        Args:
            name: 执行器名称
        """
        self.name = name

    @abstractmethod
    def execute(self, task_name: str, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行任务并返回结果

        Args:
            task_name: 任务名称
            task_data: 任务输入数据

        Returns:
            执行结果字典，至少包含:
            {
                'success': bool,  # 是否成功
                'data': dict,     # 返回数据
                'error': str      # 错误信息（如果失败）
            }
        """
        pass

    @abstractmethod
    def health_check(self) -> bool:
        """健康检查

        Returns:
            bool: True表示执行器健康可用
        """
        pass

    def __repr__(self):
        return f"<{self.__class__.__name__}(name={self.name})>"
