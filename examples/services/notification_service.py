"""
通知服务示例

独立的用户通知任务执行服务
"""
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import logging
import uvicorn
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="通知服务",
    description="独立的用户通知任务执行服务",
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
        "service": "notification_service",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/execute", response_model=TaskExecuteResponse)
async def execute_task(request: TaskExecuteRequest):
    try:
        logger.info(f"收到通知请求: {request.task_name}")

        # 提取通知参数
        user_ids = request.data.get('user_ids', [])
        message = request.data.get('message')
        notification_type = request.data.get('type', 'push')

        if not user_ids or not message:
            raise ValueError("缺少必要参数: user_ids 或 message")

        # 发送通知
        result = send_notifications(user_ids, message, notification_type)

        logger.info(f"通知发送成功: {len(result['sent'])} 条")

        return TaskExecuteResponse(
            success=True,
            data=result,
            error=None
        )

    except Exception as e:
        logger.error(f"通知发送失败: {str(e)}", exc_info=True)
        return TaskExecuteResponse(
            success=False,
            data={},
            error=str(e)
        )


def send_notifications(user_ids: List[str], message: str, notification_type: str) -> Dict[str, Any]:
    """模拟发送通知"""
    import time

    logger.info(f"发送通知: type={notification_type}, users={len(user_ids)}")

    # 模拟发送延迟
    time.sleep(0.05 * len(user_ids))

    sent = []
    for user_id in user_ids:
        sent.append({
            "user_id": user_id,
            "type": notification_type,
            "sent_at": datetime.now().isoformat()
        })

    return {
        "sent": sent,
        "total": len(user_ids),
        "message": message,
        "type": notification_type
    }


if __name__ == "__main__":
    logger.info("启动通知服务...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8003,
        log_level="info"
    )
