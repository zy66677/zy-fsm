"""
邮件发送服务示例

这是一个独立的任务执行服务，实现标准的执行器接口
可以独立部署，通过HTTP接口接收任务执行请求
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import logging
import uvicorn
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="邮件发送服务",
    description="独立的邮件发送任务执行服务",
    version="1.0.0"
)


# 请求模型
class TaskExecuteRequest(BaseModel):
    """任务执行请求"""
    task_name: str = Field(..., description="任务名称")
    data: Dict[str, Any] = Field(..., description="任务数据")

    class Config:
        json_schema_extra = {
            "example": {
                "task_name": "send_email",
                "data": {
                    "to": "user@example.com",
                    "subject": "Test Email",
                    "body": "This is a test email"
                }
            }
        }


class TaskExecuteResponse(BaseModel):
    """任务执行响应"""
    success: bool
    data: Dict[str, Any]
    error: Optional[str] = None


@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {
        "status": "ok",
        "service": "email_service",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/execute", response_model=TaskExecuteResponse)
async def execute_task(request: TaskExecuteRequest):
    """
    执行任务接口

    接收任务执行请求，执行业务逻辑，返回结果
    """
    try:
        logger.info(f"收到任务执行请求: {request.task_name}")
        logger.debug(f"任务数据: {request.data}")

        # 提取邮件参数
        to = request.data.get('to')
        subject = request.data.get('subject', 'No Subject')
        body = request.data.get('body', '')

        if not to:
            raise ValueError("缺少收件人地址 (to)")

        # 模拟发送邮件
        result = send_email(to, subject, body)

        logger.info(f"任务执行成功: {request.task_name}")

        return TaskExecuteResponse(
            success=True,
            data={
                "message_id": result['message_id'],
                "sent_at": result['sent_at'],
                "to": to,
                "subject": subject
            },
            error=None
        )

    except Exception as e:
        logger.error(f"任务执行失败: {request.task_name} - {str(e)}", exc_info=True)
        return TaskExecuteResponse(
            success=False,
            data={},
            error=str(e)
        )


def send_email(to: str, subject: str, body: str) -> Dict[str, Any]:
    """
    发送邮件的业务逻辑

    在实际应用中，这里会调用SMTP服务器或第三方邮件API
    """
    logger.info(f"发送邮件: to={to}, subject={subject}")

    # 模拟邮件发送
    # 实际实现中可以使用 smtplib, sendgrid, mailgun 等
    import uuid
    message_id = str(uuid.uuid4())

    # 模拟发送延迟
    import time
    time.sleep(0.1)

    return {
        "message_id": message_id,
        "sent_at": datetime.now().isoformat(),
        "status": "sent"
    }


if __name__ == "__main__":
    # 启动服务
    logger.info("启动邮件发送服务...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8001,
        log_level="info"
    )
