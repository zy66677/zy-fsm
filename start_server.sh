#!/bin/bash
# Workflow监测服务启动脚本

# 设置工作目录
cd "$(dirname "$0")"

# 激活虚拟环境（如果存在）
if [ -d "venv" ]; then
    source venv/bin/activate
elif [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# 启动服务
echo "启动Workflow监测服务..."
echo "服务地址: http://0.0.0.0:8000"
echo "API文档: http://0.0.0.0:8000/docs"
echo ""

python -m uvicorn src.server.main:app --host 0.0.0.0 --port 8000 --reload
