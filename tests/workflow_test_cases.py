"""
全流程测试用例 - 包含多路选择和二路选择的workflow

测试场景：
1. 电商订单处理流程（包含ExclusiveChoice - 二路选择）
2. 风控审核流程（包含MultiChoice - 多路选择）
3. 物流配送流程（包含ExclusiveChoice）
"""

# ==================== 测试用例1: 电商订单处理流程 ====================
# 场景：根据订单金额选择不同的审核流程
# - 金额 < 1000: 自动审核通过
# - 金额 >= 1000: 需要风控审核

WORKFLOW_1_ORDER_PROCESSING = {
    "name": "order_processing_workflow",
    "description": "电商订单处理流程",
    "file": "test_workflow_1.json",
    "task_specs": {
        "Start": {
            "class": "src.specs.StartTask.StartTask",
            "name": "Start",
            "outputs": ["create_order"]
        },

        # 创建订单
        "create_order": {
            "class": "src.specs.Simple.Simple",
            "name": "create_order",
            "data": {
                "user_id": "user_12345",
                "items": [
                    {"item_id": "item_001", "price": 299.0, "quantity": 2},
                    {"item_id": "item_002", "price": 599.0, "quantity": 1}
                ]
            },
            "outputs": ["check_amount"]
        },

        # 检查金额（二路选择）
        "check_amount": {
            "class": "src.specs.ExclusiveChoice.ExclusiveChoice",
            "name": "check_amount",
            "outputs": ["high_value_check", "auto_approve"],
            "cond_task_specs": [
                {
                    "condition": {
                        "class": "src.operators.GreaterThan",
                        "args": [
                            {"class": "src.operators.Attrib", "name": "total_amount"},
                            1000
                        ]
                    },
                    "task_spec": "high_value_check"
                }
            ],
            "default_task_spec": "auto_approve"
        },

        # 高价值订单 - 风控审核
        "high_value_check": {
            "class": "src.specs.Simple.Simple",
            "name": "risk_assessment",
            "outputs": ["merge_approval"]
        },

        # 低价值订单 - 自动通过
        "auto_approve": {
            "class": "src.specs.Simple.Simple",
            "name": "auto_approve",
            "data": {
                "approved": True,
                "approval_type": "auto"
            },
            "outputs": ["merge_approval"]
        },

        # 合并审核结果
        "merge_approval": {
            "class": "src.specs.Merge.Merge",
            "name": "merge_approval",
            "outputs": ["process_payment"]
        },

        # 处理支付
        "process_payment": {
            "class": "src.specs.Simple.Simple",
            "name": "process_payment",
            "data": {
                "payment_method": "credit_card"
            },
            "outputs": ["send_confirmation"]
        },

        # 发送确认邮件
        "send_confirmation": {
            "class": "src.specs.Simple.Simple",
            "name": "send_email",
            "data": {
                "to": "user@example.com",
                "subject": "订单确认",
                "body": "您的订单已确认"
            },
            "outputs": ["End"]
        },

        "End": {
            "class": "src.specs.Simple.Simple",
            "name": "End",
            "outputs": []
        }
    }
}


# ==================== 测试用例2: 风控审核流程（多路选择） ====================
# 场景：根据风险等级同时触发多个检查
# - 所有订单都要做欺诈检测
# - 高风险订单额外做信用检查
# - VIP用户额外发送通知

WORKFLOW_2_RISK_ASSESSMENT = {
    "name": "risk_assessment_workflow",
    "description": "风控审核流程",
    "file": "test_workflow_2.json",
    "task_specs": {
        "Start": {
            "class": "src.specs.StartTask.StartTask",
            "name": "Start",
            "outputs": ["create_order"]
        },

        # 创建订单
        "create_order": {
            "class": "src.specs.Simple.Simple",
            "name": "create_order",
            "data": {
                "user_id": "user_67890",
                "user_level": "vip",
                "items": [
                    {"item_id": "item_003", "price": 2999.0, "quantity": 1}
                ]
            },
            "outputs": ["risk_check"]
        },

        # 风险评估
        "risk_check": {
            "class": "src.specs.Simple.Simple",
            "name": "risk_assessment",
            "outputs": ["multi_check"]
        },

        # 多路选择 - 根据条件同时执行多个分支
        "multi_check": {
            "class": "src.specs.MultiChoice.MultiChoice",
            "name": "multi_check",
            "outputs": ["fraud_detection", "credit_check", "notify_vip"],
            "cond_task_specs": [
                # 所有订单都做欺诈检测（无条件）
                {
                    "condition": None,
                    "task_spec": "fraud_detection"
                },
                # 高风险做信用检查
                {
                    "condition": {
                        "class": "src.operators.Equal",
                        "args": [
                            {"class": "src.operators.Attrib", "name": "risk_level"},
                            "high"
                        ]
                    },
                    "task_spec": "credit_check"
                },
                # VIP用户发送通知
                {
                    "condition": {
                        "class": "src.operators.Equal",
                        "args": [
                            {"class": "src.operators.Attrib", "name": "user_level"},
                            "vip"
                        ]
                    },
                    "task_spec": "notify_vip"
                }
            ]
        },

        # 欺诈检测
        "fraud_detection": {
            "class": "src.specs.Simple.Simple",
            "name": "fraud_detection",
            "outputs": ["join_checks"]
        },

        # 信用检查
        "credit_check": {
            "class": "src.specs.Simple.Simple",
            "name": "credit_check",
            "outputs": ["join_checks"]
        },

        # VIP通知
        "notify_vip": {
            "class": "src.specs.Simple.Simple",
            "name": "notify_user",
            "data": {
                "user_ids": ["user_67890"],
                "message": "VIP订单已创建",
                "type": "push"
            },
            "outputs": ["join_checks"]
        },

        # 汇聚所有检查
        "join_checks": {
            "class": "src.specs.Join.Join",
            "name": "join_checks",
            "outputs": ["End"]
        },

        "End": {
            "class": "src.specs.Simple.Simple",
            "name": "End",
            "outputs": []
        }
    }
}


# ==================== 测试用例3: 物流配送流程（二路选择） ====================
# 场景：根据订单金额选择配送方式
# - 金额 >= 500: 加急配送
# - 金额 < 500: 普通配送

WORKFLOW_3_LOGISTICS = {
    "name": "logistics_workflow",
    "description": "物流配送流程",
    "file": "test_workflow_3.json",
    "task_specs": {
        "Start": {
            "class": "src.specs.StartTask.StartTask",
            "name": "Start",
            "outputs": ["create_order"]
        },

        # 创建订单
        "create_order": {
            "class": "src.specs.Simple.Simple",
            "name": "create_order",
            "data": {
                "user_id": "user_11111",
                "items": [
                    {"item_id": "item_004", "price": 199.0, "quantity": 3}
                ]
            },
            "outputs": ["check_inventory"]
        },

        # 检查库存
        "check_inventory": {
            "class": "src.specs.Simple.Simple",
            "name": "check_inventory",
            "outputs": ["choose_delivery"]
        },

        # 选择配送方式（二路选择）
        "choose_delivery": {
            "class": "src.specs.ExclusiveChoice.ExclusiveChoice",
            "name": "choose_delivery",
            "outputs": ["express_delivery", "standard_delivery"],
            "cond_task_specs": [
                {
                    "condition": {
                        "class": "src.operators.GreaterThan",
                        "args": [
                            {"class": "src.operators.Attrib", "name": "final_amount"},
                            500
                        ]
                    },
                    "task_spec": "express_delivery"
                }
            ],
            "default_task_spec": "standard_delivery"
        },

        # 加急配送
        "express_delivery": {
            "class": "src.specs.Simple.Simple",
            "name": "express_delivery",
            "data": {
                "address": "北京市朝阳区xxx"
            },
            "outputs": ["merge_delivery"]
        },

        # 普通配送
        "standard_delivery": {
            "class": "src.specs.Simple.Simple",
            "name": "arrange_delivery",
            "data": {
                "address": "北京市朝阳区xxx"
            },
            "outputs": ["merge_delivery"]
        },

        # 合并配送
        "merge_delivery": {
            "class": "src.specs.Merge.Merge",
            "name": "merge_delivery",
            "outputs": ["warehouse_pickup"]
        },

        # 仓库拣货
        "warehouse_pickup": {
            "class": "src.specs.Simple.Simple",
            "name": "warehouse_pickup",
            "outputs": ["notify_shipped"]
        },

        # 发货通知
        "notify_shipped": {
            "class": "src.specs.Simple.Simple",
            "name": "notify_user",
            "data": {
                "user_ids": ["user_11111"],
                "message": "您的订单已发货",
                "type": "sms"
            },
            "outputs": ["End"]
        },

        "End": {
            "class": "src.specs.Simple.Simple",
            "name": "End",
            "outputs": []
        }
    }
}


# ==================== 测试用例4: 复杂订单流程（混合选择） ====================
# 场景：完整的订单处理流程，包含多个选择点

WORKFLOW_4_COMPLEX_ORDER = {
    "name": "complex_order_workflow",
    "description": "复杂订单流程",
    "file": "test_workflow_4.json",
    "task_specs": {
        "Start": {
            "class": "src.specs.StartTask.StartTask",
            "name": "Start",
            "outputs": ["create_order"]
        },

        # 1. 创建订单
        "create_order": {
            "class": "src.specs.Simple.Simple",
            "name": "create_order",
            "data": {
                "user_id": "user_99999",
                "user_level": "gold",
                "items": [
                    {"item_id": "item_005", "price": 1299.0, "quantity": 1},
                    {"item_id": "item_006", "price": 399.0, "quantity": 2}
                ]
            },
            "outputs": ["validate_order"]
        },

        # 2. 验证订单
        "validate_order": {
            "class": "src.specs.Simple.Simple",
            "name": "validate_order",
            "outputs": ["calculate_price"]
        },

        # 3. 计算价格
        "calculate_price": {
            "class": "src.specs.Simple.Simple",
            "name": "calculate_price",
            "outputs": ["risk_assessment"]
        },

        # 4. 风险评估
        "risk_assessment": {
            "class": "src.specs.Simple.Simple",
            "name": "risk_assessment",
            "outputs": ["check_risk_level"]
        },

        # 5. 检查风险等级（二路选择）
        "check_risk_level": {
            "class": "src.specs.ExclusiveChoice.ExclusiveChoice",
            "name": "check_risk_level",
            "outputs": ["reject_order", "continue_processing"],
            "cond_task_specs": [
                {
                    "condition": {
                        "class": "src.operators.Equal",
                        "args": [
                            {"class": "src.operators.Attrib", "name": "approved"},
                            False
                        ]
                    },
                    "task_spec": "reject_order"
                }
            ],
            "default_task_spec": "continue_processing"
        },

        # 6a. 拒绝订单
        "reject_order": {
            "class": "src.specs.Simple.Simple",
            "name": "send_email",
            "data": {
                "to": "user@example.com",
                "subject": "订单被拒绝",
                "body": "抱歉，您的订单未通过风控审核"
            },
            "outputs": ["End"]
        },

        # 6b. 继续处理
        "continue_processing": {
            "class": "src.specs.Simple.Simple",
            "name": "continue_processing",
            "data": {
                "status": "approved"
            },
            "outputs": ["multi_actions"]
        },

        # 7. 多路选择 - 并行执行多个动作
        "multi_actions": {
            "class": "src.specs.MultiChoice.MultiChoice",
            "name": "multi_actions",
            "outputs": ["process_payment", "check_inventory", "send_notification"],
            "cond_task_specs": [
                # 所有订单都要支付
                {
                    "condition": None,
                    "task_spec": "process_payment"
                },
                # 所有订单都要检查库存
                {
                    "condition": None,
                    "task_spec": "check_inventory"
                },
                # Gold及以上用户发送通知
                {
                    "condition": {
                        "class": "src.operators.NotEqual",
                        "args": [
                            {"class": "src.operators.Attrib", "name": "user_level"},
                            "normal"
                        ]
                    },
                    "task_spec": "send_notification"
                }
            ]
        },

        # 8a. 处理支付
        "process_payment": {
            "class": "src.specs.Simple.Simple",
            "name": "process_payment",
            "data": {
                "payment_method": "alipay"
            },
            "outputs": ["join_actions"]
        },

        # 8b. 检查库存
        "check_inventory": {
            "class": "src.specs.Simple.Simple",
            "name": "check_inventory",
            "outputs": ["join_actions"]
        },

        # 8c. 发送通知
        "send_notification": {
            "class": "src.specs.Simple.Simple",
            "name": "notify_user",
            "data": {
                "user_ids": ["user_99999"],
                "message": "订单处理中",
                "type": "push"
            },
            "outputs": ["join_actions"]
        },

        # 9. 汇聚
        "join_actions": {
            "class": "src.specs.Join.Join",
            "name": "join_actions",
            "outputs": ["arrange_delivery"]
        },

        # 10. 安排配送
        "arrange_delivery": {
            "class": "src.specs.Simple.Simple",
            "name": "arrange_delivery",
            "data": {
                "address": "上海市浦东新区xxx"
            },
            "outputs": ["End"]
        },

        "End": {
            "class": "src.specs.Simple.Simple",
            "name": "End",
            "outputs": []
        }
    }
}


# 所有测试用例
ALL_TEST_WORKFLOWS = [
    {
        "workflow_id": "test_order_processing",
        "name": "电商订单处理流程（二路选择）",
        "workflow_data": WORKFLOW_1_ORDER_PROCESSING,
        "description": "根据订单金额选择审核流程"
    },
    {
        "workflow_id": "test_risk_assessment",
        "name": "风控审核流程（多路选择）",
        "workflow_data": WORKFLOW_2_RISK_ASSESSMENT,
        "description": "根据风险等级同时触发多个检查"
    },
    {
        "workflow_id": "test_logistics",
        "name": "物流配送流程（二路选择）",
        "workflow_data": WORKFLOW_3_LOGISTICS,
        "description": "根据订单金额选择配送方式"
    },
    {
        "workflow_id": "test_complex_order",
        "name": "复杂订单流程（混合选择）",
        "workflow_data": WORKFLOW_4_COMPLEX_ORDER,
        "description": "完整订单流程，包含多个选择点"
    }
]
