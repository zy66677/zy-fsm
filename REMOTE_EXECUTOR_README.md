# 分布式任务执行架构

## 概述

本项目实现了一个分布式任务执行架构，允许workflow中的任务由独立的远程服务执行。每个任务执行服务可以独立部署、扩展和维护。

## 架构设计

```
┌─────────────────────────────────────────────────────────────┐
│                    Workflow Engine                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           Workflow Executor                          │  │
│  │  ┌────────────────────────────────────────────────┐ │  │
│  │  │      Executor Registry                         │ │  │
│  │  │  ┌──────────┐  ┌──────────┐  ┌──────────┐    │ │  │
│  │  │  │ Local    │  │ Remote   │  │ Remote   │    │ │  │
│  │  │  │ Executor │  │ Executor │  │ Executor │    │ │  │
│  │  │  └──────────┘  └──────────┘  └──────────┘    │ │  │
│  │  └────────────────────────────────────────────────┘ │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                          │
                          │ HTTP/REST
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
        ▼                 ▼                 ▼
┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│ Email Service │ │Payment Service│ │Notify Service │
│   (Port 8001) │ │   (Port 8002) │ │   (Port 8003) │
└───────────────┘ └───────────────┘ └───────────────┘
```

## 核心组件

### 1. TaskExecutor (执行器基类)
所有执行器的抽象基类，定义标准接口：
- `execute(task_name, task_data)`: 执行任务
- `health_check()`: 健康检查

### 2. LocalExecutor (本地执行器)
在当前进程中执行任务，适用于简单任务或测试场景。

### 3. RemoteServiceExecutor (远程服务执行器)
通过HTTP调用远程服务执行任务，支持：
- 自动重试机制
- 超时控制
- 连接池管理

### 4. ExecutorRegistry (执行器注册中心)
管理任务类型与执行器的映射关系：
- 注册/注销执行器
- 任务路由
- 默认执行器
- 健康检查

### 5. ExecutorConfigLoader (配置加载器)
从YAML配置文件加载执行器配置。

## 使用指南

### 1. 配置执行器

编辑 `config/executors.yaml`:

```yaml
executors:
  - task_type: "send_email"
    executor_type: "remote"
    service_url: "http://localhost:8001"
    timeout: 30
    max_retries: 3

  - task_type: "process_payment"
    executor_type: "remote"
    service_url: "http://localhost:8002"
    timeout: 60

default_executor:
  executor_type: "local"
```

### 2. 创建独立服务

每个服务需要实现标准接口：

```python
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, Any

app = FastAPI()

class TaskExecuteRequest(BaseModel):
    task_name: str
    data: Dict[str, Any]

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post("/execute")
async def execute_task(request: TaskExecuteRequest):
    # 执行业务逻辑
    result = do_something(request.data)

    return {
        "success": True,
        "data": result,
        "error": None
    }
```

### 3. 启动服务

```bash
# 启动所有示例服务
python examples/start_services.py

# 或单独启动
python examples/services/email_service.py
python examples/services/payment_service.py
python examples/services/notification_service.py
```

### 4. 使用执行器

```python
from src.server.executor import WorkflowExecutor
from src.executors.config_loader import ExecutorConfigLoader

# 加载配置
registry = ExecutorConfigLoader.load_from_yaml("config/executors.yaml")

# 创建执行器
executor = WorkflowExecutor(executor_registry=registry)

# 执行workflow
workflow_data = {
    "task_specs": {
        "Start": {
            "class": "StartTask",
            "name": "Start",
            "outputs": ["send_email"]
        },
        "send_email": {
            "class": "Simple",
            "name": "send_email",
            "data": {
                "to": "user@example.com",
                "subject": "Hello",
                "body": "Test email"
            },
            "outputs": ["End"]
        },
        "End": {
            "class": "Simple",
            "name": "End",
            "outputs": []
        }
    }
}

result = executor.execute_from_dict(workflow_data)
```

## 示例

### 运行完整示例

```bash
# 1. 启动所有服务
python examples/start_services.py

# 2. 在另一个终端运行示例
python examples/remote_executor_example.py
```

### 运行测试

```bash
# 运行执行器测试
pytest tests/test_executors.py -v

# 运行所有测试
pytest tests/ -v
```

## 服务接口规范

### 健康检查接口
```
GET /health

Response:
{
    "status": "ok",
    "service": "service_name",
    "timestamp": "2024-01-01T00:00:00"
}
```

### 任务执行接口
```
POST /execute

Request:
{
    "task_name": "task_name",
    "data": {
        "key": "value"
    }
}

Response:
{
    "success": true,
    "data": {
        "result": "value"
    },
    "error": null
}
```

## 特性

- ✅ 任务类型与执行服务解耦
- ✅ 支持本地和远程执行
- ✅ 自动重试和超时控制
- ✅ 健康检查机制
- ✅ 配置文件驱动
- ✅ 默认执行器支持
- ✅ 完整的测试覆盖

## 扩展

### 添加新的执行服务

1. 创建服务文件 `services/my_service.py`
2. 实现 `/health` 和 `/execute` 接口
3. 在 `config/executors.yaml` 中注册
4. 启动服务

### 自定义执行器

继承 `TaskExecutor` 基类：

```python
from src.executors.base import TaskExecutor

class MyCustomExecutor(TaskExecutor):
    def execute(self, task_name, task_data):
        # 自定义执行逻辑
        pass

    def health_check(self):
        # 自定义健康检查
        pass
```

## 依赖

- FastAPI: Web框架
- requests: HTTP客户端
- PyYAML: 配置文件解析
- uvicorn: ASGI服务器

安装依赖：
```bash
pip install fastapi requests pyyaml uvicorn
```

## 注意事项

1. 确保远程服务在执行workflow前已启动
2. 配置合理的超时时间和重试次数
3. 实现服务的错误处理和日志记录
4. 考虑服务的负载均衡和高可用
5. 生产环境建议使用服务发现和配置中心
