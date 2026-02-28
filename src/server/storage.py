"""内存存储管理器 - 用于存储和管理workflow数据"""
import threading
from typing import Dict, List, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class WorkflowStorage:
    """线程安全的内存存储管理器"""

    def __init__(self, max_size: int = 10000):
        """
        初始化存储管理器

        Args:
            max_size: 最大存储条数，超过后采用FIFO策略删除旧数据
        """
        self._storage: Dict[str, dict] = {}
        self._order: List[str] = []  # 用于FIFO
        self._lock = threading.RLock()
        self._max_size = max_size
        self._stats = {
            'total_received': 0,
            'total_evicted': 0,
            'current_count': 0
        }

    def add(self, workflow_id: str, workflow_data: dict, execution_result: dict = None) -> bool:
        """
        添加workflow数据

        Args:
            workflow_id: workflow唯一标识
            workflow_data: workflow JSON数据
            execution_result: workflow执行结果（可选）

        Returns:
            bool: 是否成功添加
        """
        with self._lock:
            # 如果已存在，先删除旧的
            if workflow_id in self._storage:
                self._order.remove(workflow_id)

            # 检查是否超过最大容量
            if len(self._storage) >= self._max_size:
                # FIFO删除最旧的
                oldest_id = self._order.pop(0)
                del self._storage[oldest_id]
                self._stats['total_evicted'] += 1
                logger.warning(f"存储已满，删除最旧workflow: {oldest_id}")

            # 添加新数据
            self._storage[workflow_id] = {
                'data': workflow_data,
                'execution_result': execution_result,
                'received_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            self._order.append(workflow_id)
            self._stats['total_received'] += 1
            self._stats['current_count'] = len(self._storage)

            logger.info(f"添加workflow: {workflow_id}")
            return True

    def get(self, workflow_id: str) -> Optional[dict]:
        """获取指定workflow数据"""
        with self._lock:
            return self._storage.get(workflow_id)

    def get_all(self) -> List[dict]:
        """获取所有workflow数据"""
        with self._lock:
            return [
                {'id': wf_id, **wf_info}
                for wf_id, wf_info in self._storage.items()
            ]

    def delete(self, workflow_id: str) -> bool:
        """删除指定workflow"""
        with self._lock:
            if workflow_id in self._storage:
                del self._storage[workflow_id]
                self._order.remove(workflow_id)
                self._stats['current_count'] = len(self._storage)
                logger.info(f"删除workflow: {workflow_id}")
                return True
            return False

    def clear(self) -> int:
        """清空所有数据"""
        with self._lock:
            count = len(self._storage)
            self._storage.clear()
            self._order.clear()
            self._stats['current_count'] = 0
            logger.info(f"清空存储，共删除{count}条数据")
            return count

    def get_stats(self) -> dict:
        """获取统计信息"""
        with self._lock:
            return self._stats.copy()

    def search(self, **filters) -> List[dict]:
        """
        根据条件搜索workflow

        Args:
            **filters: 搜索条件（支持workflow_data中的字段）
        """
        with self._lock:
            results = []
            for wf_id, wf_info in self._storage.items():
                match = True
                for key, value in filters.items():
                    if wf_info['data'].get(key) != value:
                        match = False
                        break
                if match:
                    results.append({'id': wf_id, **wf_info})
            return results


# 全局单例
_storage_instance: Optional[WorkflowStorage] = None


def get_storage() -> WorkflowStorage:
    """获取存储管理器单例"""
    global _storage_instance
    if _storage_instance is None:
        _storage_instance = WorkflowStorage()
    return _storage_instance
