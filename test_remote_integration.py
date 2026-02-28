"""
快速测试脚本 - 验证远程执行器功能

测试workflow引擎与远程服务的集成
"""
import requests
import json
import time
import sys
from pathlib import Path

# 服务地址
ENGINE_URL = "http://localhost:8000"
EMAIL_SERVICE_URL = "http://localhost:8001"
PAYMENT_SERVICE_URL = "http://localhost:8002"
NOTIFICATION_SERVICE_URL = "http://localhost:8003"


def check_service(name, url):
    """检查服务是否运行"""
    try:
        response = requests.get(f"{url}/health", timeout=2)
        if response.status_code == 200:
            print(f"✓ {name} 运行正常")
            return True
        else:
            print(f"✗ {name} 返回错误: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ {name} 无法连接: {str(e)}")
        return False


def test_workflow_with_remote_executors():
    """测试使用远程执行器的workflow"""
    print("\n" + "=" * 60)
    print("测试: Workflow 使用远程执行器")
    print("=" * 60)

    # 定义workflow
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
                    "to": "test@example.com",
                    "subject": "测试邮件",
                    "body": "这是一封测试邮件"
                },
                "outputs": ["notify_user"]
            },
            "notify_user": {
                "class": "Simple",
                "name": "notify_user",
                "data": {
                    "user_ids": ["user1", "user2"],
                    "message": "邮件已发送",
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

    # 发送workflow执行请求
    try:
        print("\n发送workflow执行请求...")
        response = requests.post(
            f"{ENGINE_URL}/workflow/push",
            json={
                "workflow_id": f"test_remote_{int(time.time())}",
                "workflow_data": workflow_data,
                "execute": True
            },
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            print(f"\n✓ Workflow执行成功!")
            print(f"  - 耗时: {result['data']['duration_ms']}ms")
            print(f"  - 任务数: {result['data']['task_count']}")
            print(f"  - 完成状态: {result['data']['completed']}")

            # 显示任务数据
            if result['data'].get('data'):
                print(f"\n任务数据:")
                print(json.dumps(result['data']['data'], indent=2, ensure_ascii=False))

            return True
        else:
            print(f"\n✗ Workflow执行失败: {response.status_code}")
            print(response.text)
            return False

    except Exception as e:
        print(f"\n✗ 请求失败: {str(e)}")
        return False


def test_executor_health():
    """测试执行器健康状态"""
    print("\n" + "=" * 60)
    print("测试: 执行器健康检查")
    print("=" * 60)

    try:
        response = requests.get(f"{ENGINE_URL}/stats", timeout=5)
        if response.status_code == 200:
            stats = response.json()['data']

            print("\n执行器健康状态:")
            executor_health = stats.get('executor_health', {})
            for task_type, is_healthy in executor_health.items():
                status = "✓ 健康" if is_healthy else "✗ 不健康"
                print(f"  - {task_type}: {status}")

            print("\n已注册的任务类型:")
            registered = stats.get('registered_executors', [])
            for task_type in registered:
                print(f"  - {task_type}")

            return True
        else:
            print(f"✗ 获取统计信息失败: {response.status_code}")
            return False

    except Exception as e:
        print(f"✗ 请求失败: {str(e)}")
        return False


def main():
    """主函数"""
    print("=" * 60)
    print("远程执行器集成测试")
    print("=" * 60)

    # 1. 检查所有服务
    print("\n步骤 1: 检查服务状态")
    print("-" * 60)

    services = [
        ("Workflow 引擎", ENGINE_URL),
        ("邮件服务", EMAIL_SERVICE_URL),
        ("支付服务", PAYMENT_SERVICE_URL),
        ("通知服务", NOTIFICATION_SERVICE_URL),
    ]

    all_running = True
    for name, url in services:
        if not check_service(name, url):
            all_running = False

    if not all_running:
        print("\n⚠ 警告: 部分服务未运行")
        print("请先运行: ./start_all.sh")
        print("\n继续测试将使用本地执行器...")
        time.sleep(2)

    # 2. 测试执行器健康检查
    print("\n步骤 2: 执行器健康检查")
    print("-" * 60)
    test_executor_health()

    # 3. 测试workflow执行
    print("\n步骤 3: 执行Workflow")
    print("-" * 60)
    success = test_workflow_with_remote_executors()

    # 总结
    print("\n" + "=" * 60)
    if success:
        print("✓ 所有测试通过!")
    else:
        print("✗ 部分测试失败")
    print("=" * 60)

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
