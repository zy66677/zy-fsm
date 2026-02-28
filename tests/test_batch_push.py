#!/usr/bin/env python3
"""批量推送workflow测试脚本"""
import json
import requests
import time
from pathlib import Path
from typing import List, Dict, Any


def load_workflow_json(filepath: str) -> Dict[str, Any]:
    """加载workflow JSON文件"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def test_batch_push(base_url: str = "http://localhost:8000"):
    """测试批量推送workflow"""

    # 加载两个workflow文件
    fixtures_dir = Path(__file__).parent / "fixtures"
    simple_wf = load_workflow_json(fixtures_dir / "simple_workflow.json")
    structured_wf = load_workflow_json(fixtures_dir / "structured_workflow.json")

    # 构造批量请求
    batch_request = [
        {
            "workflow_id": f"simple_wf_{int(time.time())}",
            "workflow_data": simple_wf,
            "execute": True
        },
        {
            "workflow_id": f"structured_wf_{int(time.time())}",
            "workflow_data": structured_wf,
            "execute": True
        }
    ]

    print("=" * 60)
    print("批量推送测试")
    print("=" * 60)
    print(f"\n发送 {len(batch_request)} 个workflow到: {base_url}/workflow/push/batch")
    print(f"  1. {batch_request[0]['workflow_id']} - simple_workflow")
    print(f"  2. {batch_request[1]['workflow_id']} - structured_workflow")

    # 发送批量请求
    start_time = time.time()
    try:
        response = requests.post(
            f"{base_url}/workflow/push/batch",
            json=batch_request,
            timeout=30
        )
        duration = (time.time() - start_time) * 1000

        print(f"\n请求耗时: {duration:.2f}ms")
        print(f"HTTP状态码: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            print("\n✓ 批量推送成功!")
            print(f"  消息: {result['message']}")

            if result.get('data'):
                data = result['data']
                print(f"\n统计信息:")
                print(f"  总数: {data['total']}")
                print(f"  成功: {data['success_count']}")
                print(f"  失败: {data['failed_count']}")
                print(f"  服务端处理耗时: {data['duration_ms']}ms")

                print(f"\n详细结果:")
                for idx, res in enumerate(data['results'], 1):
                    status = "✓" if res['success'] else "✗"
                    print(f"  {status} {idx}. {res['workflow_id']}")

                    if res.get('execution_result'):
                        exec_res = res['execution_result']
                        if exec_res['success']:
                            print(f"      执行成功 - 耗时: {exec_res['duration_ms']}ms")
                            print(f"      任务数: {exec_res['task_count']}, 完成: {exec_res['completed']}")
                        else:
                            print(f"      执行失败: {exec_res.get('error', 'Unknown error')}")

                    if res.get('error'):
                        print(f"      错误: {res['error']}")
        else:
            print(f"\n✗ 请求失败")
            print(f"响应内容: {response.text}")

    except requests.exceptions.ConnectionError:
        print(f"\n✗ 连接失败: 无法连接到 {base_url}")
        print("请确保服务已启动: python -m src.server.main")
    except requests.exceptions.Timeout:
        print(f"\n✗ 请求超时")
    except Exception as e:
        print(f"\n✗ 发生错误: {str(e)}")
        import traceback
        traceback.print_exc()


def test_single_push(base_url: str = "http://localhost:8000"):
    """测试单个推送（对比用）"""

    fixtures_dir = Path(__file__).parent / "fixtures"
    simple_wf = load_workflow_json(fixtures_dir / "simple_workflow.json")

    print("\n" + "=" * 60)
    print("单个推送测试（对比）")
    print("=" * 60)

    request_data = {
        "workflow_id": f"single_simple_{int(time.time())}",
        "workflow_data": simple_wf,
        "execute": True
    }

    print(f"\n发送workflow到: {base_url}/workflow/push")

    start_time = time.time()
    try:
        response = requests.post(
            f"{base_url}/workflow/push",
            json=request_data,
            timeout=30
        )
        duration = (time.time() - start_time) * 1000

        print(f"请求耗时: {duration:.2f}ms")
        print(f"HTTP状态码: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            print(f"\n✓ 推送成功!")
            print(f"  消息: {result['message']}")

            if result.get('data'):
                exec_res = result['data']
                print(f"  执行耗时: {exec_res['duration_ms']}ms")
                print(f"  任务数: {exec_res['task_count']}, 完成: {exec_res['completed']}")
        else:
            print(f"\n✗ 请求失败: {response.text}")

    except Exception as e:
        print(f"\n✗ 发生错误: {str(e)}")


if __name__ == "__main__":
    import sys

    # 从命令行参数获取服务地址，默认localhost:8000
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"

    # 先测试批量推送
    test_batch_push(base_url)

    # 再测试单个推送作为对比
    test_single_push(base_url)

    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
