"""
简化的测试用例 - 使用正确的JSON格式

不包含复杂的条件和选择，先测试基本流程
"""

# 测试用例1: 简单的订单处理流程
WORKFLOW_1_SIMPLE_ORDER = {
    "name": "simple_order_workflow",
    "description": "简单订单处理流程",
    "file": None,
    "task_specs": {
        "Start": {
            "class": "src.specs.StartTask.StartTask",
            "name": "Start",
            "description": "",
            "manual": False,
            "lookahead": 2,
            "inputs": [],
            "outputs": ["create_order"],
            "data": {},
            "defines": {},
            "pre_assign": [],
            "post_assign": []
        },
        "create_order": {
            "class": "src.specs.Simple.Simple",
            "name": "create_order",
            "description": "创建订单",
            "manual": False,
            "lookahead": 2,
            "inputs": ["Start"],
            "outputs": ["process_payment"],
            "data": {},
            "defines": {},
            "pre_assign": [],
            "post_assign": []
        },
        "process_payment": {
            "class": "src.specs.Simple.Simple",
            "name": "process_payment",
            "description": "处理支付",
            "manual": False,
            "lookahead": 2,
            "inputs": ["create_order"],
            "outputs": ["send_email"],
            "data": {},
            "defines": {},
            "pre_assign": [],
            "post_assign": []
        },
        "send_email": {
            "class": "src.specs.Simple.Simple",
            "name": "send_email",
            "description": "发送确认邮件",
            "manual": False,
            "lookahead": 2,
            "inputs": ["process_payment"],
            "outputs": ["End"],
            "data": {},
            "defines": {},
            "pre_assign": [],
            "post_assign": []
        },
        "End": {
            "class": "src.specs.Simple.Simple",
            "name": "End",
            "description": "",
            "manual": False,
            "lookahead": 2,
            "inputs": ["send_email"],
            "outputs": [],
            "data": {},
            "defines": {},
            "pre_assign": [],
            "post_assign": []
        }
    }
}

# 所有测试用例
ALL_TEST_WORKFLOWS = [
    {
        "workflow_id": "test_simple_order",
        "name": "简单订单处理流程",
        "workflow_data": WORKFLOW_1_SIMPLE_ORDER,
        "description": "测试基本的远程服务调用"
    }
]
