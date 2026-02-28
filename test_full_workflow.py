"""
全流程集成测试脚本

测试包含多路选择和二路选择的完整workflow流程
所有任务通过远程独立服务执行
"""
import sys
import time
import json
import requests
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from tests.workflow_test_cases_simple import ALL_TEST_WORKFLOWS


# 服务配置
ENGINE_URL = "http://localhost:8000"
SERVICES = {
    "engine": {"url": ENGINE_URL, "name": "Workflow引擎"},
    "email": {"url": "http://localhost:8001", "name": "邮件服务"},
    "payment": {"url": "http://localhost:8002", "name": "支付服务"},
    "notification": {"url": "http://localhost:8003", "name": "通知服务"},
    "order": {"url": "http://localhost:8004", "name": "订单服务"},
    "risk": {"url": "http://localhost:8005", "name": "风控服务"},
    "logistics": {"url": "http://localhost:8006", "name": "物流服务"},
}


class TestRunner:
    """测试运行器"""

    def __init__(self):
        self.results = []
        self.start_time = None
        self.end_time = None

    def print_header(self, text: str, char: str = "="):
        """打印标题"""
        print(f"\n{char * 80}")
        print(f"{text:^80}")
        print(f"{char * 80}\n")

    def print_section(self, text: str):
        """打印章节"""
        print(f"\n{'─' * 80}")
        print(f"  {text}")
        print(f"{'─' * 80}")

    def check_service(self, name: str, url: str) -> bool:
        """检查服务是否运行"""
        try:
            # Workflow引擎使用根路径，其他服务使用/health
            check_path = "/" if "8000" in url else "/health"
            response = requests.get(f"{url}{check_path}", timeout=2)
            if response.status_code == 200:
                print(f"  ✓ {name:20s} - 运行正常")
                return True
            else:
                print(f"  ✗ {name:20s} - 返回错误: {response.status_code}")
                return False
        except Exception as e:
            print(f"  ✗ {name:20s} - 无法连接: {str(e)[:40]}")
            return False

    def check_all_services(self) -> bool:
        """检查所有服务"""
        self.print_section("步骤 1: 检查服务状态")

        all_running = True
        for service_id, service_info in SERVICES.items():
            if not self.check_service(service_info["name"], service_info["url"]):
                all_running = False

        if not all_running:
            print("\n⚠️  警告: 部分服务未运行")
            print("请先运行: ./start_all.sh")
            return False

        print("\n✓ 所有服务运行正常")
        return True

    def execute_workflow(self, workflow_id: str, workflow_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行workflow"""
        try:
            response = requests.post(
                f"{ENGINE_URL}/workflow/push",
                json={
                    "workflow_id": workflow_id,
                    "workflow_data": workflow_data,
                    "execute": True
                },
                timeout=60
            )

            if response.status_code == 200:
                return response.json()
            else:
                return {
                    "success": False,
                    "message": f"HTTP {response.status_code}: {response.text}"
                }

        except Exception as e:
            return {
                "success": False,
                "message": f"请求失败: {str(e)}"
            }

    def run_test_case(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """运行单个测试用例"""
        workflow_id = test_case["workflow_id"]
        name = test_case["name"]
        description = test_case["description"]
        workflow_data = test_case["workflow_data"]

        print(f"\n{'=' * 80}")
        print(f"测试用例: {name}")
        print(f"ID: {workflow_id}")
        print(f"描述: {description}")
        print(f"{'=' * 80}")

        start_time = time.time()

        # 执行workflow
        print("\n执行workflow...")
        result = self.execute_workflow(workflow_id, workflow_data)

        end_time = time.time()
        duration = end_time - start_time

        # 分析结果
        test_result = {
            "workflow_id": workflow_id,
            "name": name,
            "description": description,
            "success": False,
            "duration": duration,
            "error": None,
            "details": {}
        }

        if result.get("success"):
            data = result.get("data", {})
            test_result["success"] = data.get("success", False)
            test_result["details"] = {
                "completed": data.get("completed", False),
                "task_count": data.get("task_count", 0),
                "duration_ms": data.get("duration_ms", 0),
                "workflow_data": data.get("data", {})
            }

            if test_result["success"]:
                print(f"\n✓ 测试通过")
                print(f"  - 完成状态: {test_result['details']['completed']}")
                print(f"  - 任务数量: {test_result['details']['task_count']}")
                print(f"  - 执行耗时: {test_result['details']['duration_ms']}ms")
                print(f"  - 总耗时: {duration:.2f}s")

                # 显示关键数据
                workflow_data = test_result['details']['workflow_data']
                if workflow_data:
                    print(f"\n  关键数据:")
                    for key, value in list(workflow_data.items())[:5]:
                        if isinstance(value, (str, int, float, bool)):
                            print(f"    - {key}: {value}")
            else:
                print(f"\n✗ 测试失败")
                print(f"  错误: {data.get('error', 'Unknown error')}")
                test_result["error"] = data.get('error')
        else:
            print(f"\n✗ 测试失败")
            print(f"  错误: {result.get('message', 'Unknown error')}")
            test_result["error"] = result.get('message')

        return test_result

    def run_all_tests(self):
        """运行所有测试"""
        self.print_header("全流程集成测试")

        # 检查服务
        if not self.check_all_services():
            print("\n❌ 测试终止: 服务未就绪")
            return False

        # 运行测试用例
        self.print_section("步骤 2: 执行测试用例")

        self.start_time = time.time()

        for i, test_case in enumerate(ALL_TEST_WORKFLOWS, 1):
            print(f"\n[{i}/{len(ALL_TEST_WORKFLOWS)}] ", end="")
            result = self.run_test_case(test_case)
            self.results.append(result)

            # 测试间隔
            if i < len(ALL_TEST_WORKFLOWS):
                time.sleep(1)

        self.end_time = time.time()

        # 显示汇总
        self.print_summary()

        return all(r["success"] for r in self.results)

    def print_summary(self):
        """打印测试汇总"""
        self.print_section("步骤 3: 测试汇总")

        total = len(self.results)
        passed = sum(1 for r in self.results if r["success"])
        failed = total - passed
        total_duration = self.end_time - self.start_time

        print(f"\n总测试数: {total}")
        print(f"通过: {passed} ✓")
        print(f"失败: {failed} ✗")
        print(f"总耗时: {total_duration:.2f}s")

        # 详细结果
        print(f"\n{'测试用例':<40} {'状态':<10} {'耗时':<10}")
        print("─" * 80)

        for result in self.results:
            status = "✓ 通过" if result["success"] else "✗ 失败"
            duration = f"{result['duration']:.2f}s"
            name = result["name"][:38]
            print(f"{name:<40} {status:<10} {duration:<10}")

        # 失败详情
        if failed > 0:
            print(f"\n失败详情:")
            print("─" * 80)
            for result in self.results:
                if not result["success"]:
                    print(f"\n{result['name']}:")
                    print(f"  错误: {result['error']}")

        # 最终结果
        self.print_header("测试结果", "=")

        if failed == 0:
            print(f"{'✓ 所有测试通过!':^80}")
        else:
            print(f"{'✗ 部分测试失败':^80}")

        print(f"{'=' * 80}\n")

    def save_report(self, filename: str = "test_report.json"):
        """保存测试报告"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "total": len(self.results),
            "passed": sum(1 for r in self.results if r["success"]),
            "failed": sum(1 for r in self.results if not r["success"]),
            "duration": self.end_time - self.start_time if self.end_time else 0,
            "results": self.results
        }

        report_path = Path(__file__).parent.parent / "logs" / filename
        report_path.parent.mkdir(exist_ok=True)

        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        print(f"\n测试报告已保存: {report_path}")


def main():
    """主函数"""
    runner = TestRunner()

    try:
        success = runner.run_all_tests()
        runner.save_report()
        return 0 if success else 1

    except KeyboardInterrupt:
        print("\n\n测试被中断")
        return 2

    except Exception as e:
        print(f"\n\n测试异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return 3


if __name__ == "__main__":
    sys.exit(main())
