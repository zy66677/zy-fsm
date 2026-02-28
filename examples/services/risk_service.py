"""
风控审核服务

处理风险评估、信用检查、反欺诈等任务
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
    title="风控审核服务",
    description="处理风险评估和审核任务",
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
        "service": "risk_service",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/execute", response_model=TaskExecuteResponse)
async def execute_task(request: TaskExecuteRequest):
    try:
        logger.info(f"收到风控任务: {request.task_name}")

        task_name = request.task_name
        data = request.data

        if task_name == "risk_assessment":
            result = risk_assessment(data)
        elif task_name == "credit_check":
            result = credit_check(data)
        elif task_name == "fraud_detection":
            result = fraud_detection(data)
        else:
            result = {"message": f"Unknown task: {task_name}"}

        logger.info(f"风控任务完成: {task_name}")

        return TaskExecuteResponse(
            success=True,
            data=result,
            error=None
        )

    except Exception as e:
        logger.error(f"风控任务失败: {str(e)}", exc_info=True)
        return TaskExecuteResponse(
            success=False,
            data={},
            error=str(e)
        )


def risk_assessment(data: Dict[str, Any]) -> Dict[str, Any]:
    """风险评估"""
    import time

    user_id = data.get('user_id')
    total_amount = data.get('total_amount', 0)

    logger.info(f"风险评估: user={user_id}, amount={total_amount}")

    time.sleep(0.15)

    # 计算风险分数（0-100，越高越危险）
    risk_score = random.randint(0, 100)

    # 风险等级
    if risk_score < 30:
        risk_level = "low"
        approved = True
    elif risk_score < 70:
        risk_level = "medium"
        approved = True
    else:
        risk_level = "high"
        approved = False

    return {
        "user_id": user_id,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "approved": approved,
        "assessed_at": datetime.now().isoformat()
    }


def credit_check(data: Dict[str, Any]) -> Dict[str, Any]:
    """信用检查"""
    import time

    user_id = data.get('user_id')

    logger.info(f"信用检查: user={user_id}")

    time.sleep(0.12)

    # 模拟信用分数（300-850）
    credit_score = random.randint(300, 850)

    # 信用等级
    if credit_score >= 750:
        credit_grade = "excellent"
    elif credit_score >= 700:
        credit_grade = "good"
    elif credit_score >= 650:
        credit_grade = "fair"
    else:
        credit_grade = "poor"

    return {
        "user_id": user_id,
        "credit_score": credit_score,
        "credit_grade": credit_grade,
        "checked_at": datetime.now().isoformat()
    }


def fraud_detection(data: Dict[str, Any]) -> Dict[str, Any]:
    """反欺诈检测"""
    import time

    user_id = data.get('user_id')
    order_id = data.get('order_id')

    logger.info(f"反欺诈检测: user={user_id}, order={order_id}")

    time.sleep(0.1)

    # 模拟欺诈检测（5%概率检测到欺诈）
    is_fraud = random.random() < 0.05

    fraud_indicators = []
    if is_fraud:
        fraud_indicators = [
            "异常IP地址",
            "频繁下单",
            "可疑支付方式"
        ]

    return {
        "user_id": user_id,
        "order_id": order_id,
        "is_fraud": is_fraud,
        "fraud_indicators": fraud_indicators,
        "confidence": random.uniform(0.7, 0.99) if is_fraud else random.uniform(0.01, 0.3),
        "detected_at": datetime.now().isoformat()
    }


if __name__ == "__main__":
    logger.info("启动风控审核服务...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8005,
        log_level="info"
    )
