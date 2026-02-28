"""
订单处理服务

处理订单创建、验证、库存检查等任务
"""
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, Any, Optional
import logging
import uvicorn
from datetime import datetime
import random

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="订单处理服务",
    description="处理订单相关任务",
    version="1.0.0"
)


class TaskExecuteRequest(BaseModel):
    task_name: str
    data: Dict[str, Any]


class TaskExecuteResponse(BaseModel):
    success: bool
    data: Dict[str, Any]
    error: Optional[str] = None


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "order_service",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/execute", response_model=TaskExecuteResponse)
async def execute_task(request: TaskExecuteRequest):
    try:
        logger.info(f"收到订单任务: {request.task_name}")

        task_name = request.task_name
        data = request.data

        # 根据任务类型执行不同逻辑
        if task_name == "create_order":
            result = create_order(data)
        elif task_name == "validate_order":
            result = validate_order(data)
        elif task_name == "check_inventory":
            result = check_inventory(data)
        elif task_name == "calculate_price":
            result = calculate_price(data)
        else:
            result = {"message": f"Unknown task: {task_name}"}

        logger.info(f"订单任务完成: {task_name}")

        return TaskExecuteResponse(
            success=True,
            data=result,
            error=None
        )

    except Exception as e:
        logger.error(f"订单任务失败: {str(e)}", exc_info=True)
        return TaskExecuteResponse(
            success=False,
            data={},
            error=str(e)
        )


def create_order(data: Dict[str, Any]) -> Dict[str, Any]:
    """创建订单"""
    import uuid
    import time

    user_id = data.get('user_id')
    items = data.get('items', [])

    logger.info(f"创建订单: user={user_id}, items={len(items)}")

    time.sleep(0.1)

    order_id = str(uuid.uuid4())
    total_amount = sum(item.get('price', 0) * item.get('quantity', 1) for item in items)

    return {
        "order_id": order_id,
        "user_id": user_id,
        "items": items,
        "total_amount": total_amount,
        "status": "created",
        "created_at": datetime.now().isoformat()
    }


def validate_order(data: Dict[str, Any]) -> Dict[str, Any]:
    """验证订单"""
    import time

    order_id = data.get('order_id')
    total_amount = data.get('total_amount', 0)

    logger.info(f"验证订单: order_id={order_id}, amount={total_amount}")

    time.sleep(0.05)

    # 验证规则
    is_valid = True
    errors = []

    if total_amount <= 0:
        is_valid = False
        errors.append("订单金额必须大于0")

    if total_amount > 100000:
        is_valid = False
        errors.append("订单金额超过限额")

    return {
        "order_id": order_id,
        "is_valid": is_valid,
        "errors": errors,
        "validated_at": datetime.now().isoformat()
    }


def check_inventory(data: Dict[str, Any]) -> Dict[str, Any]:
    """检查库存"""
    import time

    items = data.get('items', [])

    logger.info(f"检查库存: {len(items)} 个商品")

    time.sleep(0.08)

    # 模拟库存检查（80%有货）
    inventory_results = []
    all_available = True

    for item in items:
        available = random.random() > 0.2
        inventory_results.append({
            "item_id": item.get('item_id'),
            "requested_quantity": item.get('quantity', 1),
            "available": available,
            "stock": random.randint(0, 100) if available else 0
        })
        if not available:
            all_available = False

    return {
        "all_available": all_available,
        "inventory_results": inventory_results,
        "checked_at": datetime.now().isoformat()
    }


def calculate_price(data: Dict[str, Any]) -> Dict[str, Any]:
    """计算价格（含折扣、税费等）"""
    import time

    total_amount = data.get('total_amount', 0)
    user_level = data.get('user_level', 'normal')

    logger.info(f"计算价格: amount={total_amount}, level={user_level}")

    time.sleep(0.05)

    # 根据用户等级计算折扣
    discount_rate = {
        'vip': 0.9,
        'gold': 0.85,
        'normal': 1.0
    }.get(user_level, 1.0)

    discounted_amount = total_amount * discount_rate
    tax = discounted_amount * 0.1  # 10%税
    final_amount = discounted_amount + tax

    return {
        "original_amount": total_amount,
        "discount_rate": discount_rate,
        "discounted_amount": discounted_amount,
        "tax": tax,
        "final_amount": final_amount,
        "calculated_at": datetime.now().isoformat()
    }


if __name__ == "__main__":
    logger.info("启动订单处理服务...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8004,
        log_level="info"
    )
