"""执行器配置加载器"""
import yaml
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

from .registry import ExecutorRegistry
from .remote import RemoteServiceExecutor
from .local import LocalExecutor

logger = logging.getLogger(__name__)


class ExecutorConfigLoader:
    """从配置文件加载执行器配置"""

    @staticmethod
    def load_from_yaml(config_path: str) -> ExecutorRegistry:
        """从YAML配置文件加载执行器

        Args:
            config_path: 配置文件路径

        Returns:
            配置好的ExecutorRegistry实例
        """
        config_file = Path(config_path)
        if not config_file.exists():
            logger.warning(f"配置文件不存在: {config_path}，返回空注册中心")
            return ExecutorRegistry()

        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)

            return ExecutorConfigLoader.load_from_dict(config)

        except Exception as e:
            logger.error(f"加载配置文件失败: {config_path} - {str(e)}", exc_info=True)
            return ExecutorRegistry()

    @staticmethod
    def load_from_dict(config: Dict[str, Any]) -> ExecutorRegistry:
        """从字典配置加载执行器

        配置格式:
        {
            "executors": [
                {
                    "task_type": "send_email",
                    "executor_type": "remote",
                    "service_url": "http://email-service:8001",
                    "timeout": 30,
                    "max_retries": 3
                },
                {
                    "task_type": "local_task",
                    "executor_type": "local"
                }
            ],
            "default_executor": {
                "executor_type": "local"
            }
        }

        Args:
            config: 配置字典

        Returns:
            配置好的ExecutorRegistry实例
        """
        registry = ExecutorRegistry()

        if not config or 'executors' not in config:
            logger.warning("配置中没有executors字段")
            return registry

        executors_config = config.get('executors', [])
        for executor_config in executors_config:
            try:
                executor = ExecutorConfigLoader._create_executor(executor_config)
                task_type = executor_config.get('task_type')

                if executor and task_type:
                    registry.register(task_type, executor)
                    logger.info(f"注册执行器: {task_type} -> {executor}")
                else:
                    logger.warning(f"执行器配置无效: {executor_config}")

            except Exception as e:
                logger.error(f"创建执行器失败: {executor_config} - {str(e)}", exc_info=True)

        # 配置默认执行器
        default_config = config.get('default_executor')
        if default_config:
            try:
                default_executor = ExecutorConfigLoader._create_executor(default_config)
                if default_executor:
                    registry.set_default_executor(default_executor)
                    logger.info(f"设置默认执行器: {default_executor}")
            except Exception as e:
                logger.error(f"创建默认执行器失败: {str(e)}", exc_info=True)

        return registry

    @staticmethod
    def _create_executor(config: Dict[str, Any]):
        """根据配置创建执行器实例

        Args:
            config: 执行器配置

        Returns:
            执行器实例
        """
        executor_type = config.get('executor_type', 'local')

        if executor_type == 'remote':
            return RemoteServiceExecutor(
                name=config.get('task_type', 'remote_executor'),
                service_url=config['service_url'],
                timeout=config.get('timeout', 30),
                max_retries=config.get('max_retries', 3),
                retry_backoff=config.get('retry_backoff', 0.5)
            )

        elif executor_type == 'local':
            return LocalExecutor(
                name=config.get('task_type', 'local_executor')
            )

        else:
            logger.error(f"未知的执行器类型: {executor_type}")
            return None
