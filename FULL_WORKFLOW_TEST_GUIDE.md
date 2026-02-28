# 全流程测试指南

## 测试概述

本测试包含4个完整的workflow测试用例，涵盖：
- ✅ ExclusiveChoice（二路选择）
- ✅ MultiChoice（多路选择）
- ✅ 远程服务执行
- ✅ 条件判断（Equal, NotEqual, GreaterThan）
- ✅ 分支合并（Merge, Join）

## 测试用例

### 1. 电商订单处理流程（二路选择）
**场景**: 根据订单金额选择审核流程
- 金额 < 1000: 自动审核通过
- 金额 >= 1000: 需要风控审核

**涉及服务**:
- 订单服务 (create_order)
- 风控服务 (risk_assessment)
- 支付服务 (process_payment)
- 邮件服务 (send_email)

**流程图**:
```
Start → create_order → check_amount (ExclusiveChoice)
                            ├─> high_value_check (risk_assessment)
                            └─> auto_approve
                                    ↓
                            merge_approval (Merge)
                                    ↓
                            process_payment → send_email → End
```

### 2. 风控审核流程（多路选择）
**场景**: 根据风险等级同时触发多个检查
- 所有订单: 欺诈检测
- 高风险订单: 额外信用检查
- VIP用户: 额外发送通知

**涉及服务**:
- 订单服务 (create_order)
- 风控服务 (risk_assessment, fraud_detection, credit_check)
- 通知服务 (notify_user)

**流程图**:
```
Start → create_order → risk_check → multi_check (MultiChoice)
                                        ├─> fraud_detection
                                        ├─> credit_check (条件)
                                        └─> notify_vip (条件)
                                              ↓
                                        join_checks (Join) → End
```

### 3. 物流配送流程（二路选择）
**场景**: 根据订单金额选择配送方式
- 金额 >= 500: 加急配送
- 金额 < 500: 普通配送

**涉及服务**:
- 订单服务 (create_order, check_inventory)
- 物流服务 (express_delivery, arrange_delivery, warehouse_pickup)
- 通知服务 (notify_user)

**流程图**:
```
Start → create_order → check_inventory → choose_delivery (ExclusiveChoice)
                                              ├─> express_delivery
                                              └─> standard_delivery
                                                      ↓
                                              merge_delivery (Merge)
                                                      ↓
                                        warehouse_pickup → notify_shipped → End
```

### 4. 复杂订单流程（混合选择）
**场景**: 完整订单流程，包含多个选择点
- 风险检查 → 二路选择（通过/拒绝）
- 通过后 → 多路选择（支付+库存+通知）

**涉及服务**: 所有6个服务

**流程图**:
```
Start → create_order → validate_order → calculate_price
            ↓
    risk_assessment → check_risk_level (ExclusiveChoice)
            ├─> reject_order (send_email) → End
            └─> continue_processing → multi_actions (MultiChoice)
                                          ├─> process_payment
                                          ├─> check_inventory
                                          └─> send_notification (条件)
                                                  ↓
                                          join_actions (Join)
                                                  ↓
                                          arrange_delivery → End
```

## 快速开始

### 1. 启动所有服务

```bash
# 方式1: 使用启动脚本（推荐）
./start_all.sh

# 方式2: 手动启动
# 终端1: 启动示例服务
python3 examples/start_services.py

# 终端2: 启动workflow引擎
python3 -m src.server.main
```

### 2. 运行测试

```bash
# 运行全流程测试
python3 test_full_workflow.py
```

### 3. 查看结果

测试会输出：
- 服务健康检查结果
- 每个测试用例的执行情况
- 详细的执行数据
- 测试汇总报告

测试报告保存在: `logs/test_report.json`

## 预期输出

```
================================================================================
                              全流程集成测试
================================================================================

────────────────────────────────────────────────────────────────────────────────
  步骤 1: 检查服务状态
────────────────────────────────────────────────────────────────────────────────
  ✓ Workflow引擎          - 运行正常
  ✓ 邮件服务              - 运行正常
  ✓ 支付服务              - 运行正常
  ✓ 通知服务              - 运行正常
  ✓ 订单服务              - 运行正常
  ✓ 风控服务              - 运行正常
  ✓ 物流服务              - 运行正常

✓ 所有服务运行正常

────────────────────────────────────────────────────────────────────────────────
  步骤 2: 执行测试用例
────────────────────────────────────────────────────────────────────────────────

[1/4]
================================================================================
测试用例: 电商订单处理流程（二路选择）
ID: test_order_processing
描述: 根据订单金额选择审核流程
================================================================================

执行workflow...

✓ 测试通过
  - 完成状态: True
  - 任务数量: 8
  - 执行耗时: 523ms
  - 总耗时: 1.25s

  关键数据:
    - order_id: xxx-xxx-xxx
    - total_amount: 1197.0
    - approved: True
    - risk_score: 45
    - transaction_id: xxx-xxx-xxx

[2/4] ...
[3/4] ...
[4/4] ...

────────────────────────────────────────────────────────────────────────────────
  步骤 3: 测试汇总
────────────────────────────────────────────────────────────────────────────────

总测试数: 4
通过: 4 ✓
失败: 0 ✗
总耗时: 5.23s

测试用例                                     状态        耗时
────────────────────────────────────────────────────────────────────────────────
电商订单处理流程（二路选择）                  ✓ 通过      1.25s
风控审核流程（多路选择）                      ✓ 通过      1.18s
物流配送流程（二路选择）                      ✓ 通过      1.42s
复杂订单流程（混合选择）                      ✓ 通过      1.38s

================================================================================
                                ✓ 所有测试通过!
================================================================================

测试报告已保存: logs/test_report.json
```

## 服务端口

| 服务 | 端口 | 任务类型 |
|------|------|----------|
| Workflow引擎 | 8000 | - |
| 邮件服务 | 8001 | send_email |
| 支付服务 | 8002 | process_payment |
| 通知服务 | 8003 | notify_user |
| 订单服务 | 8004 | create_order, validate_order, check_inventory, calculate_price |
| 风控服务 | 8005 | risk_assessment, credit_check, fraud_detection |
| 物流服务 | 8006 | arrange_delivery, warehouse_pickup, express_delivery |

## 停止服务

```bash
./stop_all.sh
```

## 故障排查

### 服务未启动
```bash
# 检查端口占用
lsof -i :8000
lsof -i :8001-8006

# 查看日志
tail -f logs/engine.log
tail -f logs/services.log
```

### 测试失败
1. 确认所有服务都在运行
2. 检查配置文件 `config/executors.yaml`
3. 查看详细错误信息
4. 检查测试报告 `logs/test_report.json`

## 自定义测试

编辑 `tests/workflow_test_cases.py` 添加新的测试用例：

```python
WORKFLOW_5_CUSTOM = {
    "task_specs": {
        "Start": {
            "class": "StartTask",
            "name": "Start",
            "outputs": ["your_task"]
        },
        # ... 定义你的workflow
    }
}

# 添加到测试列表
ALL_TEST_WORKFLOWS.append({
    "workflow_id": "test_custom",
    "name": "自定义测试",
    "workflow_data": WORKFLOW_5_CUSTOM,
    "description": "测试描述"
})
```

## 条件语法参考

### Equal（相等）
```python
{
    "class": "Equal",
    "args": [
        {"class": "Attrib", "name": "status"},
        "approved"
    ]
}
```

### NotEqual（不等）
```python
{
    "class": "NotEqual",
    "args": [
        {"class": "Attrib", "name": "user_level"},
        "normal"
    ]
}
```

### GreaterThan（大于）
```python
{
    "class": "GreaterThan",
    "args": [
        {"class": "Attrib", "name": "amount"},
        1000
    ]
}
```

### LessThan（小于）
```python
{
    "class": "LessThan",
    "args": [
        {"class": "Attrib", "name": "age"},
        18
    ]
}
```

## 注意事项

1. **条件判断基于任务数据**: 条件中的 `Attrib` 引用的是任务执行后的数据
2. **远程服务返回数据**: 远程服务返回的 `data` 字段会合并到任务数据中
3. **分支合并**: Merge等待一个分支，Join等待所有分支
4. **无条件分支**: `condition: None` 表示无条件执行
5. **默认分支**: ExclusiveChoice必须指定 `default_task_spec`
