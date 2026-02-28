# Workflow 批量推送测试

## 测试文件说明

### 1. `test_batch_push.py` - 基础批量测试
测试批量推送 `simple_workflow.json` 和 `structured_workflow.json` 两个工作流。

**运行方式：**
```bash
python3 tests/test_batch_push.py [服务地址]
```

**示例：**
```bash
# 使用默认地址 http://localhost:8000
python3 tests/test_batch_push.py

# 指定服务地址
python3 tests/test_batch_push.py http://192.168.1.100:8000
```

**输出示例：**
```
============================================================
批量推送测试
============================================================

发送 2 个workflow到: http://localhost:8000/workflow/push/batch
  1. simple_wf_1772194998 - simple_workflow
  2. structured_wf_1772194998 - structured_workflow

请求耗时: 4.18ms
HTTP状态码: 200

✓ 批量推送成功!
  消息: 批量处理完成: 成功2个, 失败0个, 总耗时1ms

统计信息:
  总数: 2
  成功: 2
  失败: 0
  服务端处理耗时: 1ms

详细结果:
  ✓ 1. simple_wf_1772194998
      执行成功 - 耗时: 0ms
      任务数: 3, 完成: True
  ✓ 2. structured_wf_1772194998
      执行成功 - 耗时: 0ms
      任务数: 3, 完成: True
```

---

### 2. `test_stress.py` - 压力测试
批量发送大量 workflow 进行压力测试，支持自定义批次数和每批数量。

**运行方式：**
```bash
python3 tests/test_stress.py [服务地址] [每批数量] [批次数]
```

**参数说明：**
- `服务地址`: 可选，默认 `http://localhost:8000`
- `每批数量`: 可选，默认 `10`
- `批次数`: 可选，默认 `5`

**示例：**
```bash
# 使用默认参数：5批次 × 10个 = 50个workflow
python3 tests/test_stress.py

# 自定义：10批次 × 20个 = 200个workflow
python3 tests/test_stress.py http://localhost:8000 20 10

# 大规模测试：20批次 × 50个 = 1000个workflow
python3 tests/test_stress.py http://localhost:8000 50 20
```

**输出示例：**
```
======================================================================
压力测试: 5 批次 × 10 个workflow = 50 个
======================================================================

批次 1/5: 发送 10 个workflow...
  ✓ 成功: 10, 失败: 0
  客户端耗时: 18.31ms, 服务端耗时: 12ms

批次 2/5: 发送 10 个workflow...
  ✓ 成功: 10, 失败: 0
  客户端耗时: 31.52ms, 服务端耗时: 26ms

...

======================================================================
测试结果汇总
======================================================================
总请求数: 50
成功: 50 (100.0%)
失败: 0 (0.0%)

客户端请求耗时统计:
  平均: 30.22ms
  中位数: 31.77ms
  最小: 18.31ms
  最大: 36.92ms

服务端处理耗时统计:
  平均: 24.00ms
  中位数: 26.00ms
  最小: 12.00ms
  最大: 30.00ms

吞吐量: 330.93 workflows/秒
```

---

## Workflow 文件说明

### `simple_workflow.json`
简单的顺序工作流，包含：
- Start → task1 → task2
- 3个任务节点
- 无条件分支

### `structured_workflow.json`
带条件分支的复杂工作流，包含：
- Start → decision_node → (task_a | task_b)
- ExclusiveChoice 节点（基于 `category` 属性判断）
- 包含 Base64 编码的 Pickle 序列化数据：
  - `defines.is_valid`: `True` (布尔值)
  - `data.priority`: `"high"` (字符串)

---

## API 接口说明

### 批量推送接口
**端点:** `POST /workflow/push/batch`

**请求体:**
```json
[
  {
    "workflow_id": "wf_001",
    "workflow_data": { /* WorkflowSpec JSON */ },
    "execute": true
  },
  {
    "workflow_id": "wf_002",
    "workflow_data": { /* WorkflowSpec JSON */ },
    "execute": true
  }
]
```

**响应:**
```json
{
  "success": true,
  "message": "批量处理完成: 成功2个, 失败0个, 总耗时5ms",
  "data": {
    "total": 2,
    "success_count": 2,
    "failed_count": 0,
    "duration_ms": 5,
    "results": [
      {
        "workflow_id": "wf_001",
        "success": true,
        "execution_result": {
          "success": true,
          "workflow_name": "simple_workflow",
          "duration_ms": 2,
          "task_count": 3,
          "completed": true
        }
      }
    ]
  }
}
```

---

## Base64 编码的 Pickle 数据

在 `structured_workflow.json` 中，某些字段使用了 Base64 编码的 Pickle 序列化：

### 为什么使用这种格式？
1. **支持任意 Python 对象**: 可以序列化复杂对象（类实例、函数等）
2. **JSON 兼容**: Base64 将二进制数据转为字符串，可存储在 JSON 中
3. **工作流状态持久化**: 完整保存和恢复工作流状态

### 如何生成 Base64 编码数据？
```python
import base64
import pickle

# 要序列化的数据
data = {"is_valid": True, "priority": "high"}

# 生成 Base64 编码
for key, value in data.items():
    pickled = pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL)
    b64 = base64.b64encode(pickled).decode('ascii')
    print(f'{key}: {b64}')
```

### 安全注意事项
⚠️ **Pickle 反序列化存在安全风险**：
- 不要反序列化不可信来源的数据
- Pickle 可以执行任意代码
- 仅在可信环境中使用

---

## 性能测试结果

基于本地测试（单机环境）：

| 测试场景 | 总数 | 成功率 | 平均耗时 | 吞吐量 |
|---------|------|--------|----------|--------|
| 基础测试 | 2 | 100% | ~4ms | - |
| 压力测试 (50个) | 50 | 100% | ~30ms | 330 wf/s |
| 压力测试 (100个) | 100 | 100% | ~35ms | 285 wf/s |

**说明：**
- 测试环境：本地开发机器
- 并发执行：使用线程池（max_workers=10）
- 网络延迟：本地回环（localhost）

---

## 故障排查

### 1. 连接失败
```
✗ 连接失败: 无法连接到 http://localhost:8000
```
**解决方案：** 确保服务已启动
```bash
python3 -m src.server.main
```

### 2. Pickle 反序列化错误
```
✗ 执行失败: could not find MARK
```
**原因：** Base64 编码的 Pickle 数据损坏或格式错误

**解决方案：** 重新生成正确的 Base64 数据
```python
import base64, pickle
b64 = base64.b64encode(pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL)).decode('ascii')
```

### 3. 超时错误
```
✗ 请求超时
```
**解决方案：**
- 减少批次大小
- 增加超时时间（修改脚本中的 `timeout` 参数）
- 检查服务器负载

---

## 依赖要求

```bash
pip install requests
```

Python 标准库：
- `json`
- `time`
- `pathlib`
- `statistics`
- `base64`
- `pickle`
