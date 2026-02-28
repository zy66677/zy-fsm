"""
启动所有示例服务的脚本

同时启动邮件、支付和通知服务
"""
import subprocess
import sys
import time
import signal
from pathlib import Path

# 服务配置
SERVICES = [
    {
        "name": "邮件服务",
        "script": "examples/services/email_service.py",
        "port": 8001
    },
    {
        "name": "支付服务",
        "script": "examples/services/payment_service.py",
        "port": 8002
    },
    {
        "name": "通知服务",
        "script": "examples/services/notification_service.py",
        "port": 8003
    },
    {
        "name": "订单服务",
        "script": "examples/services/order_service.py",
        "port": 8004
    },
    {
        "name": "风控服务",
        "script": "examples/services/risk_service.py",
        "port": 8005
    },
    {
        "name": "物流服务",
        "script": "examples/services/logistics_service.py",
        "port": 8006
    }
]

processes = []


def start_services():
    """启动所有服务"""
    print("=" * 60)
    print("启动示例服务...")
    print("=" * 60)

    project_root = Path(__file__).parent.parent

    for service in SERVICES:
        script_path = project_root / service["script"]
        print(f"\n启动 {service['name']} (端口 {service['port']})...")

        process = subprocess.Popen(
            [sys.executable, str(script_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        processes.append({
            "name": service["name"],
            "process": process,
            "port": service["port"]
        })

        time.sleep(1)

    print("\n" + "=" * 60)
    print("所有服务已启动!")
    print("=" * 60)
    print("\n服务地址:")
    for service in SERVICES:
        print(f"  - {service['name']}: http://localhost:{service['port']}")

    print("\n按 Ctrl+C 停止所有服务")
    print("=" * 60)


def stop_services():
    """停止所有服务"""
    print("\n\n停止所有服务...")

    for service_info in processes:
        print(f"停止 {service_info['name']}...")
        service_info["process"].terminate()

    # 等待进程结束
    for service_info in processes:
        service_info["process"].wait(timeout=5)

    print("所有服务已停止")


def signal_handler(sig, frame):
    """处理Ctrl+C信号"""
    stop_services()
    sys.exit(0)


if __name__ == "__main__":
    # 注册信号处理器
    signal.signal(signal.SIGINT, signal_handler)

    try:
        start_services()

        # 保持运行
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        stop_services()
