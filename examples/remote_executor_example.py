"""
完整示例：使用远程执行器的Workflow

演示如何配置和使用远程服务执行器
"""
import json
import logging
from pathlib import Path
import sys

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.server.executor import WorkflowExecutor
from src.executors.config_loader import ExecutorConfigLoader

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """主函数"""

    # 1. 从配置文件加载执行器
    logger.info("=== 步骤1: 加载执行器配置 ===")
    config_path = Path(__file__).parent.parent / "config" / "executors.yaml"
    executor_registry = ExecutorConfigLoader.load_from_yaml(str(config_path))

    logger.info(f"已注册的任务类型: {executor_registry.get_all_task_types()}")

    # 2. 创建WorkflowExecutor并注入执行器注册中心
    logger.info("\n=== 步骤2: 创建WorkflowExecutor ===")
    workflow_executor = WorkflowExecutor(executor_registry=executor_registry)

    # 3. 定义一个包含远程任务的workflow
    logger.info("\n=== 步骤3: 定义Workflow ===")
    workflow_data = {
        "task_specs": {
            "Start": {
                "class": "StartTask",
                "name": "Start",
                "outputs": ["send_email"]
            },
            "send_email": {
                "class": "Simple",
                "name": "send_email",
                "data": {
                    "to": "user@example.com",
                    "subject": "Welcome!",
                    "body": "Thank you for signing up."
                },
                "outputs": ["notify_user"]
            },
            "notify_user": {
                "class": "Simple",
                "name": "notify_user",
                "data": {
                    "user_ids": ["user123", "user456"],
                    "message": "New email sent",
                    "type": "push"
                },
                "outputs": ["End"]
            },
            "End": {
                "class": "Simple",
                "name": "End",
                "outputs": []
            }
        }
    }

    # 4. 执行workflow
    logger.info("\n=== 步骤4: 执行Workflow ===")
    logger.info("注意: 此示例需要远程服务运行在 localhost:8001 和 localhost:8003")
    logger.info("如果服务未运行，任务将使用默认的本地执行器")

    result = workflow_executor.execute_from_dict(workflow_data)

    # 5. 输出结果
    logger.info("\n=== 步骤5: 执行结果 ===")
    logger.info(f"成功: {result['success']}")
    logger.info(f"完成: {result['completed']}")
    logger.info(f"耗时: {result['duration_ms']}ms")
    logger.info(f"任务数: {result['task_count']}")

    if result['error']:
        logger.error(f"错误: {result['error']}")
    else:
        logger.info(f"数据: {json.dumps(result['data'], indent=2, ensure_ascii=False)}")

    # 6. 健康检查
    logger.info("\n=== 步骤6: 执行器健康检查 ===")
    health_status = executor_registry.health_check_all()
    for task_type, is_healthy in health_status.items():
        status = "✓ 健康" if is_healthy else "✗ 不健康"
        logger.info(f"{task_type}: {status}")


if __name__ == "__main__":
    main()
