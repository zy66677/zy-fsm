#!/bin/bash
# 停止所有服务

echo "=========================================="
echo "停止所有服务"
echo "=========================================="

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# 定义所有服务
SERVICES=(
    "engine:Workflow引擎"
    "email_service:邮件服务"
    "payment_service:支付服务"
    "notification_service:通知服务"
    "order_service:订单服务"
    "risk_service:风控服务"
    "logistics_service:物流服务"
)

echo ""
echo "停止服务进程..."
echo "----------------------------------------"

# 停止所有服务
for service in "${SERVICES[@]}"; do
    IFS=':' read -r pid_name display_name <<< "$service"

    if [ -f "logs/${pid_name}.pid" ]; then
        PID=$(cat "logs/${pid_name}.pid")
        echo "  停止 ${display_name} (PID: $PID)..."
        kill $PID 2>/dev/null && echo "    ✓ 已停止" || echo "    - 进程不存在"
        rm "logs/${pid_name}.pid"
    fi
done

echo ""
echo "清理残留进程..."
echo "----------------------------------------"

# 清理可能残留的进程（通过进程名）
pkill -f "email_service.py" 2>/dev/null && echo "  ✓ 清理 email_service.py"
pkill -f "payment_service.py" 2>/dev/null && echo "  ✓ 清理 payment_service.py"
pkill -f "notification_service.py" 2>/dev/null && echo "  ✓ 清理 notification_service.py"
pkill -f "order_service.py" 2>/dev/null && echo "  ✓ 清理 order_service.py"
pkill -f "risk_service.py" 2>/dev/null && echo "  ✓ 清理 risk_service.py"
pkill -f "logistics_service.py" 2>/dev/null && echo "  ✓ 清理 logistics_service.py"
pkill -f "src.server.main" 2>/dev/null && echo "  ✓ 清理 workflow引擎"

echo ""
echo "=========================================="
echo "所有服务已停止"
echo "=========================================="
