#!/bin/bash
# 快速启动脚本 - 启动workflow引擎和所有示例服务

echo "=========================================="
echo "启动 Workflow 引擎和所有服务"
echo "=========================================="

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python3"
    exit 1
fi

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# 创建日志目录
mkdir -p logs

# 清理旧的PID文件
rm -f logs/*.pid

echo ""
echo "启动所有服务..."
echo "----------------------------------------"

# 启动邮件服务 (8001)
echo "  [1/7] 启动邮件服务 (8001)..."
python3 examples/services/email_service.py > logs/email_service.log 2>&1 &
echo $! > logs/email_service.pid
sleep 0.5

# 启动支付服务 (8002)
echo "  [2/7] 启动支付服务 (8002)..."
python3 examples/services/payment_service.py > logs/payment_service.log 2>&1 &
echo $! > logs/payment_service.pid
sleep 0.5

# 启动通知服务 (8003)
echo "  [3/7] 启动通知服务 (8003)..."
python3 examples/services/notification_service.py > logs/notification_service.log 2>&1 &
echo $! > logs/notification_service.pid
sleep 0.5

# 启动订单服务 (8004)
echo "  [4/7] 启动订单服务 (8004)..."
python3 examples/services/order_service.py > logs/order_service.log 2>&1 &
echo $! > logs/order_service.pid
sleep 0.5

# 启动风控服务 (8005)
echo "  [5/7] 启动风控服务 (8005)..."
python3 examples/services/risk_service.py > logs/risk_service.log 2>&1 &
echo $! > logs/risk_service.pid
sleep 0.5

# 启动物流服务 (8006)
echo "  [6/7] 启动物流服务 (8006)..."
python3 examples/services/logistics_service.py > logs/logistics_service.log 2>&1 &
echo $! > logs/logistics_service.pid
sleep 0.5

# 启动 Workflow 引擎 (8000)
echo "  [7/7] 启动 Workflow 引擎 (8000)..."
python -m uvicorn src.server.main:app --host 0.0.0.0 --port 8000 > logs/engine.log 2>&1 &
echo $! > logs/engine.pid
sleep 2

echo ""
echo "=========================================="
echo "所有服务已启动!"
echo "=========================================="
echo ""
echo "服务地址:"
echo "  - Workflow 引擎: http://localhost:8000"
echo "  - 邮件服务:      http://localhost:8001"
echo "  - 支付服务:      http://localhost:8002"
echo "  - 通知服务:      http://localhost:8003"
echo "  - 订单服务:      http://localhost:8004"
echo "  - 风控服务:      http://localhost:8005"
echo "  - 物流服务:      http://localhost:8006"
echo ""
echo "日志文件:"
echo "  - 引擎日志:   logs/engine.log"
echo "  - 邮件日志:   logs/email_service.log"
echo "  - 支付日志:   logs/payment_service.log"
echo "  - 通知日志:   logs/notification_service.log"
echo "  - 订单日志:   logs/order_service.log"
echo "  - 风控日志:   logs/risk_service.log"
echo "  - 物流日志:   logs/logistics_service.log"
echo ""
echo "停止所有服务: ./stop_all.sh"
echo "查看日志: tail -f logs/engine.log"
echo "=========================================="
