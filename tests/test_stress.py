#!/usr/bin/env python3
"""压力测试 - 批量发送大量workflow"""
import json
import requests
import time
from pathlib import Path
from typing import List, Dict, Any
import statistics


def load_workflow_json(filepath: str) -> Dict[str, Any]:
    """加载workflow JSON文件"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def stress_test(
    base_url: str = "http://localhost:8000",
    batch_size: int = 10,
    num_batches: int = 5
):
    """压力测试"""

    fixtures_dir = Path(__file__).parent / "fixtures"
    simple_wf = load_workflow_json(fixtures_dir / "simple_workflow.json")
    structured_wf = load_workflow_json(fixtures_dir / "structured_workflow.json")

    print("=" * 70)
    print(f"压力测试: {num_batches} 批次 × {batch_size} 个workflow = {num_batches * batch_size} 个")
    print("=" * 70)

    all_durations = []
    all_server_durations = []
    total_success = 0
    total_failed = 0

    for batch_num in range(1, num_batches + 1):
        # 构造批量请求（交替使用两种workflow）
        batch_request = []
        for i in range(batch_size):
            timestamp = int(time.time() * 1000)
            if i % 2 == 0:
                batch_request.append({
                    "workflow_id": f"simple_{batch_num}_{i}_{timestamp}",
                    "workflow_data": simple_wf,
                    "execute": True
                })
            else:
                batch_request.append({
                    "workflow_id": f"structured_{batch_num}_{i}_{timestamp}",
                    "workflow_data": structured_wf,
                    "execute": True
                })

        print(f"\n批次 {batch_num}/{num_batches}: 发送 {len(batch_request)} 个workflow...")

        # 发送请求
        start_time = time.time()
        try:
            response = requests.post(
                f"{base_url}/workflow/push/batch",
                json=batch_request,
                timeout=60
            )
            duration = (time.time() - start_time) * 1000
            all_durations.append(duration)

            if response.status_code == 200:
                result = response.json()
                data = result.get('data', {})

                success_count = data.get('success_count', 0)
                failed_count = data.get('failed_count', 0)
                server_duration = data.get('duration_ms', 0)

                total_success += success_count
                total_failed += failed_count
                all_server_durations.append(server_duration)

                print(f"  ✓ 成功: {success_count}, 失败: {failed_count}")
                print(f"  客户端耗时: {duration:.2f}ms, 服务端耗时: {server_duration}ms")
            else:
                print(f"  ✗ HTTP {response.status_code}: {response.text[:100]}")
                total_failed += len(batch_request)

        except Exception as e:
            print(f"  ✗ 错误: {str(e)}")
            total_failed += len(batch_request)

        # 短暂延迟避免过载
        time.sleep(0.1)

    # 统计结果
    print("\n" + "=" * 70)
    print("测试结果汇总")
    print("=" * 70)
    print(f"总请求数: {num_batches * batch_size}")
    print(f"成功: {total_success} ({total_success / (num_batches * batch_size) * 100:.1f}%)")
    print(f"失败: {total_failed} ({total_failed / (num_batches * batch_size) * 100:.1f}%)")

    if all_durations:
        print(f"\n客户端请求耗时统计:")
        print(f"  平均: {statistics.mean(all_durations):.2f}ms")
        print(f"  中位数: {statistics.median(all_durations):.2f}ms")
        print(f"  最小: {min(all_durations):.2f}ms")
        print(f"  最大: {max(all_durations):.2f}ms")

    if all_server_durations:
        print(f"\n服务端处理耗时统计:")
        print(f"  平均: {statistics.mean(all_server_durations):.2f}ms")
        print(f"  中位数: {statistics.median(all_server_durations):.2f}ms")
        print(f"  最小: {min(all_server_durations):.2f}ms")
        print(f"  最大: {max(all_server_durations):.2f}ms")

    # 吞吐量
    if all_durations:
        total_time_sec = sum(all_durations) / 1000
        throughput = (num_batches * batch_size) / total_time_sec
        print(f"\n吞吐量: {throughput:.2f} workflows/秒")


if __name__ == "__main__":
    import sys

    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"

    # 默认参数：5批次，每批10个
    batch_size = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    num_batches = int(sys.argv[3]) if len(sys.argv) > 3 else 5

    stress_test(base_url, batch_size, num_batches)
