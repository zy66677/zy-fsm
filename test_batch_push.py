#!/usr/bin/env python3
"""测试批量推送workflow"""
import requests
import json
import time

def test_single_push():
    """测试单个workflow推送"""
    print("=" * 60)
    print("测试1: 单个workflow推送")
    print("=" * 60)

    with open('tests/fixtures/simple_workflow.json', 'r') as f:
        workflow_data = json.load(f)

    response = requests.post(
        'http://localhost:8000/workflow/push',
        json={
            'workflow_id': 'test_single_001',
            'workflow_data': workflow_data,
            'execute': True
        }
    )

    print(f"状态码: {response.status_code}")
    print(f"响应:\n{json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    print()


def test_batch_push():
    """测试批量workflow推送"""
    print("=" * 60)
    print("测试2: 批量workflow推送（3个workflow）")
    print("=" * 60)

    # 读取workflow模板
    with open('tests/fixtures/simple_workflow.json', 'r') as f:
        wf1 = json.load(f)

    with open('tests/fixtures/multi_choice_workflow.json', 'r') as f:
        wf2 = json.load(f)

    with open('tests/fixtures/exclusive_choice_workflow.json', 'r') as f:
        wf3 = json.load(f)

    # 批量推送
    start_time = time.time()
    response = requests.post(
        'http://localhost:8000/workflow/push/batch',
        json=[
            {
                'workflow_id': 'batch_test_001',
                'workflow_data': wf1,
                'execute': True
            },
            {
                'workflow_id': 'batch_test_002',
                'workflow_data': wf2,
                'execute': True
            },
            {
                'workflow_id': 'batch_test_003',
                'workflow_data': wf3,
                'execute': True
            }
        ]
    )
    end_time = time.time()

    print(f"状态码: {response.status_code}")
    print(f"客户端耗时: {int((end_time - start_time) * 1000)}ms")
    print(f"响应:\n{json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    print()


def test_stats():
    """测试统计信息"""
    print("=" * 60)
    print("测试3: 查询统计信息")
    print("=" * 60)

    response = requests.get('http://localhost:8000/stats')

    print(f"状态码: {response.status_code}")
    print(f"响应:\n{json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    print()


def test_list_workflows():
    """测试查询所有workflow"""
    print("=" * 60)
    print("测试4: 查询所有workflow")
    print("=" * 60)

    response = requests.get('http://localhost:8000/workflow?limit=10')

    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"总数: {result['data']['total']}")
    print(f"返回: {len(result['data']['workflows'])}条")

    # 只显示workflow_id和执行状态
    for wf in result['data']['workflows']:
        wf_id = wf['id']
        exec_result = wf.get('execution_result')
        if exec_result:
            status = f"✓ 成功 (耗时{exec_result['duration_ms']}ms, {exec_result['task_count']}个任务)"
        else:
            status = "未执行"
        print(f"  - {wf_id}: {status}")
    print()


if __name__ == '__main__':
    try:
        # 测试服务是否运行
        response = requests.get('http://localhost:8000/')
        print(f"服务状态: {response.json()['message']}\n")

        # 运行测试
        test_single_push()
        test_batch_push()
        test_stats()
        test_list_workflows()

        print("=" * 60)
        print("✓ 所有测试完成")
        print("=" * 60)

    except requests.exceptions.ConnectionError:
        print("错误: 无法连接到服务，请确保服务已启动")
        print("启动命令: python -m uvicorn src.server.main:app --host 0.0.0.0 --port 8000 --reload")
    except Exception as e:
        print(f"错误: {str(e)}")
        import traceback
        traceback.print_exc()
