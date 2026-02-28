"""
支付处理服务示例

独立的支付处理任务执行服务
"""
from fastapi import FastAPI
from pydantic import BaseModel, Field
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
    title="支付处理服务",
    description="独立的支付处理任务执行服务",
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
        "service": "payment_service",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/execute", response_model=TaskExecuteResponse)
async def execute_task(request: TaskExecuteRequest):
    try:
        logger.info(f"收到支付请求: {request.task_name}")

        # 提取支付参数
        amount = request.data.get('amount')
        currency = request.data.get('currency', 'USD')
        user_id = request.data.get('user_id')
        payment_method = request.data.get('payment_method', 'credit_card')

        if not amount or not user_id:
            raise ValueError("缺少必要参数: amount 或 user_id")

        # 模拟支付处理
        result = process_payment(user_id, amount, currency, payment_method)

        logger.info(f"支付处理成功: transaction_id={result['transaction_id']}")

        return TaskExecuteResponse(
            success=True,
            data=result,
            error=None
        )

    except Exception as e:
        logger.error(f"支付处理失败: {str(e)}", exc_info=True)
        return TaskExecuteResponse(
            success=False,
            data={},
            error=str(e)
        )


def process_payment(user_id: str, amount: float, currency: str, payment_method: str) -> Dict[str, Any]:
    """模拟支付处理"""
    import time
    import uuid

    logger.info(f"处理支付: user={user_id}, amount={amount} {currency}, method={payment_method}")

    # 模拟处理延迟
    time.sleep(0.2)

    # 模拟支付结果（90%成功率）
    success = random.random() > 0.1

    if not success:
        raise Exception("支付网关返回错误")

    return {
        "transaction_id": str(uuid.uuid4()),
        "user_id": user_id,
        "amount": amount,
        "currency": currency,
        "payment_method": payment_method,
        "status": "completed",
        "processed_at": datetime.now().isoformat()
    }


if __name__ == "__main__":
    logger.info("启动支付处理服务...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8002,
        log_level="info"
    )
