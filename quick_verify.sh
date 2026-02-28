#!/bin/bash
# 快速验证脚本 - 验证所有组件是否正常工作

echo "=========================================="
echo "快速验证测试"
echo "=========================================="

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到python3"
    exit 1
fi

echo "✓ Python环境正常"

# 验证执行器模块
echo ""
echo "1. 验证执行器模块..."
python3 verify_executors.py
if [ $? -ne 0 ]; then
    echo "❌ 执行器模块验证失败"
    exit 1
fi

echo ""
echo "=========================================="
echo "✓ 所有验证通过!"
echo "=========================================="
echo ""
echo "下一步:"
echo "  1. 启动服务: ./start_all.sh"
echo "  2. 运行测试: python3 test_full_workflow.py"
echo "=========================================="
