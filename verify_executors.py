"""
简单验证脚本 - 不依赖pytest

验证执行器模块的基本功能
"""
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from src.executors import (
    ExecutorRegistry,
    LocalExecutor,
    RemoteServiceExecutor,
    ExecutorConfigLoader
)


def test_executor_registry():
    """测试执行器注册中心"""
    print("测试: ExecutorRegistry")

    registry = ExecutorRegistry()
    executor = LocalExecutor(name="test_executor")

    # 注册
    registry.register("test_task", executor)
    retrieved = registry.get_executor("test_task")

    assert retrieved is executor, "注册的执行器应该能被获取"
    assert retrieved.name == "test_executor", "执行器名称应该匹配"

    # 默认执行器
    default_executor = LocalExecutor(name="default")
    registry.set_default_executor(default_executor)

    unknown = registry.get_executor("unknown_task")
    assert unknown is default_executor, "未注册的任务应返回默认执行器"

    # 注销
    success = registry.unregister("test_task")
    assert success is True, "注销应该成功"

    print("  ✓ 所有测试通过")


def test_local_executor():
    """测试本地执行器"""
    print("\n测试: LocalExecutor")

    # 无处理函数
    executor = LocalExecutor()
    result = executor.execute("test_task", {"key": "value"})

    assert result['success'] is True, "执行应该成功"
    assert result['data'] == {"key": "value"}, "数据应该原样返回"

    # 有处理函数
    def handler(task_name, task_data):
        return {"result": task_data['value'] * 2}

    executor = LocalExecutor(task_handler=handler)
    result = executor.execute("test_task", {"value": 10})

    assert result['success'] is True, "执行应该成功"
    assert result['data']['result'] == 20, "处理函数应该被调用"

    # 健康检查
    assert executor.health_check() is True, "本地执行器应该始终健康"

    print("  ✓ 所有测试通过")


def test_remote_executor():
    """测试远程执行器"""
    print("\n测试: RemoteServiceExecutor")

    executor = RemoteServiceExecutor(
        name="test_remote",
        service_url="http://localhost:8001",
        timeout=30
    )

    assert executor.name == "test_remote", "名称应该匹配"
    assert executor.service_url == "http://localhost:8001", "URL应该匹配"
    assert executor.timeout == 30, "超时应该匹配"

    print("  ✓ 基本属性测试通过")


def test_config_loader():
    """测试配置加载器"""
    print("\n测试: ExecutorConfigLoader")

    config = {
        "executors": [
            {
                "task_type": "local_task",
                "executor_type": "local"
            },
            {
                "task_type": "remote_task",
                "executor_type": "remote",
                "service_url": "http://localhost:8001",
                "timeout": 30
            }
        ],
        "default_executor": {
            "executor_type": "local"
        }
    }

    registry = ExecutorConfigLoader.load_from_dict(config)

    assert len(registry) == 2, "应该注册2个执行器"

    local_exec = registry.get_executor("local_task")
    assert local_exec is not None, "本地执行器应该被注册"
    assert isinstance(local_exec, LocalExecutor), "应该是LocalExecutor类型"

    remote_exec = registry.get_executor("remote_task")
    assert remote_exec is not None, "远程执行器应该被注册"
    assert isinstance(remote_exec, RemoteServiceExecutor), "应该是RemoteServiceExecutor类型"

    print("  ✓ 所有测试通过")


def main():
    """运行所有测试"""
    print("=" * 60)
    print("执行器模块验证")
    print("=" * 60)

    try:
        test_executor_registry()
        test_local_executor()
        test_remote_executor()
        test_config_loader()

        print("\n" + "=" * 60)
        print("✓ 所有验证通过!")
        print("=" * 60)
        return 0

    except AssertionError as e:
        print(f"\n✗ 验证失败: {str(e)}")
        return 1

    except Exception as e:
        print(f"\n✗ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
