"""FastAPI服务端 - 接收和处理workflow JSON推送"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
import logging
import uvicorn
from datetime import datetime
import asyncio
from pathlib import Path

from .storage import get_storage
from .executor import get_executor
from ..executors.config_loader import ExecutorConfigLoader

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="Workflow监测服务",
    description="接收和存储A推送的workflow JSON数据",
    version="1.0.0"
)


# 数据模型
class WorkflowPushRequest(BaseModel):
    """Workflow推送请求"""
    workflow_id: str = Field(..., description="Workflow唯一标识")
    workflow_data: Dict[str, Any] = Field(..., description="Workflow JSON数据")
    execute: bool = Field(default=True, description="是否立即执行workflow")

    class Config:
        json_schema_extra = {
            "example": {
                "workflow_id": "wf_12345",
                "workflow_data": {
                    "name": "emergency_workflow",
                    "tasks": [],
                    "status": "running"
                },
                "execute": True
            }
        }


class WorkflowResponse(BaseModel):
    """标准响应"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None


# 获取存储和执行器实例
storage = get_storage()

# 加载执行器配置
config_path = Path(__file__).parent.parent.parent / "config" / "executors.yaml"
if config_path.exists():
    logger.info(f"加载执行器配置: {config_path}")
    executor_registry = ExecutorConfigLoader.load_from_yaml(str(config_path))
    logger.info(f"已注册的任务类型: {executor_registry.get_all_task_types()}")
else:
    logger.warning(f"执行器配置文件不存在: {config_path}，使用空注册中心")
    from ..executors.registry import ExecutorRegistry
    executor_registry = ExecutorRegistry()

executor = get_executor()
executor.executor_registry = executor_registry


@app.get("/", response_model=WorkflowResponse)
async def root():
    """健康检查"""
    return WorkflowResponse(
        success=True,
        message="Workflow监测服务运行中",
        data={"timestamp": datetime.now().isoformat()}
    )


@app.post("/workflow/push", response_model=WorkflowResponse)
async def push_workflow(request: WorkflowPushRequest):
    """
    接收A推送的workflow数据并可选执行

    - **workflow_id**: workflow唯一标识
    - **workflow_data**: workflow完整JSON数据
    - **execute**: 是否立即执行workflow（默认True）
    """
    try:
        execution_result = None

        # 如果需要执行workflow
        if request.execute:
            logger.info(f"开始执行workflow: {request.workflow_id}")
            execution_result = executor.execute_from_dict(request.workflow_data)

            # 如果执行失败，返回错误
            if not execution_result['success']:
                return WorkflowResponse(
                    success=False,
                    message=f"Workflow执行失败: {execution_result['error']}",
                    data=execution_result
                )

        # 存储workflow和执行结果
        success = storage.add(request.workflow_id, request.workflow_data, execution_result)

        if success:
            message = f"Workflow {request.workflow_id} 接收成功"
            if request.execute:
                message += f"，执行完成（耗时{execution_result['duration_ms']}ms）"

            return WorkflowResponse(
                success=True,
                message=message,
                data=execution_result if request.execute else None
            )
        else:
            raise HTTPException(status_code=500, detail="存储失败")

    except Exception as e:
        logger.error(f"处理workflow推送失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/workflow/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(workflow_id: str):
    """获取指定workflow数据"""
    data = storage.get(workflow_id)
    if data is None:
        raise HTTPException(status_code=404, detail=f"Workflow {workflow_id} 不存在")

    return WorkflowResponse(
        success=True,
        message="查询成功",
        data=data
    )


@app.get("/workflow", response_model=WorkflowResponse)
async def list_workflows(limit: int = 100, offset: int = 0):
    """
    获取所有workflow列表

    - **limit**: 返回数量限制
    - **offset**: 偏移量
    """
    all_workflows = storage.get_all()
    total = len(all_workflows)
    workflows = all_workflows[offset:offset + limit]

    return WorkflowResponse(
        success=True,
        message=f"查询成功，共{total}条数据",
        data={
            "total": total,
            "limit": limit,
            "offset": offset,
            "workflows": workflows
        }
    )


@app.delete("/workflow/{workflow_id}", response_model=WorkflowResponse)
async def delete_workflow(workflow_id: str):
    """删除指定workflow"""
    success = storage.delete(workflow_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Workflow {workflow_id} 不存在")

    return WorkflowResponse(
        success=True,
        message=f"Workflow {workflow_id} 删除成功"
    )


@app.post("/workflow/clear", response_model=WorkflowResponse)
async def clear_workflows():
    """清空所有workflow数据"""
    count = storage.clear()
    return WorkflowResponse(
        success=True,
        message=f"已清空{count}条数据"
    )


@app.get("/stats", response_model=WorkflowResponse)
async def get_stats():
    """获取统计信息"""
    stats = storage.get_stats()

    # 添加执行器健康状态
    executor_health = executor.executor_registry.health_check_all()
    stats['executor_health'] = executor_health
    stats['registered_executors'] = executor.executor_registry.get_all_task_types()

    return WorkflowResponse(
        success=True,
        message="统计信息",
        data=stats
    )


@app.post("/workflow/search", response_model=WorkflowResponse)
async def search_workflows(filters: Dict[str, Any]):
    """
    根据条件搜索workflow

    请求体示例:
    ```json
    {
        "status": "running",
        "name": "emergency_workflow"
    }
    ```
    """
    results = storage.search(**filters)
    return WorkflowResponse(
        success=True,
        message=f"找到{len(results)}条匹配数据",
        data={"results": results}
    )


@app.post("/workflow/push/batch", response_model=WorkflowResponse)
async def push_workflows_batch(workflows: List[WorkflowPushRequest]):
    """
    批量接收并并发执行多个workflow

    - **workflows**: workflow列表，每个包含workflow_id、workflow_data和execute标志

    返回每个workflow的执行结果
    """
    import concurrent.futures
    from functools import partial

    start_time = datetime.now()

    def process_single_workflow(wf_request: WorkflowPushRequest) -> Dict[str, Any]:
        """处理单个workflow"""
        try:
            execution_result = None

            if wf_request.execute:
                execution_result = executor.execute_from_dict(wf_request.workflow_data)

            # 存储
            storage.add(wf_request.workflow_id, wf_request.workflow_data, execution_result)

            return {
                'workflow_id': wf_request.workflow_id,
                'success': execution_result['success'] if execution_result else True,
                'execution_result': execution_result
            }
        except Exception as e:
            logger.error(f"处理workflow {wf_request.workflow_id} 失败: {str(e)}", exc_info=True)
            return {
                'workflow_id': wf_request.workflow_id,
                'success': False,
                'error': str(e),
                'execution_result': None
            }

    # 使用线程池并发执行
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor_pool:
        results = list(executor_pool.map(process_single_workflow, workflows))

    end_time = datetime.now()
    duration_ms = int((end_time - start_time).total_seconds() * 1000)

    # 统计结果
    success_count = sum(1 for r in results if r['success'])
    failed_count = len(results) - success_count

    return WorkflowResponse(
        success=True,
        message=f"批量处理完成: 成功{success_count}个, 失败{failed_count}个, 总耗时{duration_ms}ms",
        data={
            'total': len(workflows),
            'success_count': success_count,
            'failed_count': failed_count,
            'duration_ms': duration_ms,
            'results': results
        }
    )


if __name__ == "__main__":
    # 启动服务
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # 禁用reload避免不断重启
        log_level="info"
    )
