"""远程服务执行器"""
import logging
import requests
from typing import Dict, Any, Optional
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from .base import TaskExecutor

logger = logging.getLogger(__name__)


class RemoteServiceExecutor(TaskExecutor):
    """远程服务执行器

    通过HTTP调用远程服务执行任务，支持重试和超时控制
    """

    def __init__(
        self,
        name: str,
        service_url: str,
        timeout: int = 30,
        max_retries: int = 3,
        retry_backoff: float = 0.5
    ):
        """
        Args:
            name: 执行器名称
            service_url: 远程服务URL（例如: http://service:8001）
            timeout: 请求超时时间（秒）
            max_retries: 最大重试次数
            retry_backoff: 重试退避因子
        """
        super().__init__(name)
        self.service_url = service_url.rstrip('/')
        self.timeout = timeout
        self.max_retries = max_retries

        # 配置HTTP会话和重试策略
        self.session = requests.Session()
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=retry_backoff,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["POST", "GET"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def execute(self, task_name: str, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """调用远程服务执行任务

        Args:
            task_name: 任务名称
            task_data: 任务数据

        Returns:
            执行结果
        """
        execute_url = f"{self.service_url}/execute"

        try:
            logger.info(f"调用远程服务执行任务: {task_name} @ {self.service_url}")

            response = self.session.post(
                execute_url,
                json={
                    "task_name": task_name,
                    "data": task_data
                },
                timeout=self.timeout
            )

            # 检查HTTP状态码
            response.raise_for_status()

            # 解析响应
            result = response.json()

            # 标准化响应格式
            if 'success' not in result:
                result['success'] = True
            if 'data' not in result:
                result['data'] = result.get('result', {})
            if 'error' not in result:
                result['error'] = None

            logger.info(f"远程任务执行成功: {task_name}")
            return result

        except requests.exceptions.Timeout:
            error_msg = f"远程服务超时: {self.service_url} (timeout={self.timeout}s)"
            logger.error(error_msg)
            return {
                'success': False,
                'data': {},
                'error': error_msg
            }

        except requests.exceptions.ConnectionError as e:
            error_msg = f"无法连接到远程服务: {self.service_url} - {str(e)}"
            logger.error(error_msg)
            return {
                'success': False,
                'data': {},
                'error': error_msg
            }

        except requests.exceptions.HTTPError as e:
            error_msg = f"远程服务返回错误: {e.response.status_code} - {e.response.text}"
            logger.error(error_msg)
            return {
                'success': False,
                'data': {},
                'error': error_msg
            }

        except Exception as e:
            error_msg = f"远程执行失败: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return {
                'success': False,
                'data': {},
                'error': error_msg
            }

    def health_check(self) -> bool:
        """检查远程服务健康状态

        Returns:
            bool: True表示服务健康
        """
        health_url = f"{self.service_url}/health"

        try:
            response = self.session.get(health_url, timeout=5)
            is_healthy = response.status_code == 200
            if is_healthy:
                logger.debug(f"远程服务健康: {self.service_url}")
            else:
                logger.warning(f"远程服务不健康: {self.service_url} - status={response.status_code}")
            return is_healthy

        except Exception as e:
            logger.warning(f"远程服务健康检查失败: {self.service_url} - {str(e)}")
            return False

    def __del__(self):
        """清理资源"""
        if hasattr(self, 'session'):
            self.session.close()
