# 工作流 JSON 结构定义文档

## 概述

工作流的 JSON 结构定义在序列化器代码中，主要涉及以下文件：

1. **`src/serializer/dict.py`** - 定义了序列化/反序列化的核心逻辑
2. **`src/serializer/json.py`** - 在 dict.py 基础上添加 JSON 格式支持
3. **`src/specs/*.py`** - 各个任务类型的 serialize/deserialize 方法

## JSON 结构层次

```
工作流 JSON
├── 工作流规范 (WorkflowSpec)
│   ├── name, description, file
│   └── task_specs (字典)
│       ├── Start (StartTask)
│       ├── task1 (Simple/MultiChoice/Join等)
│       └── task2 ...
└── 工作流实例 (Workflow) - 可选
    ├── wf_spec (工作流规范)
    ├── data (运行时数据)
    ├── success, last_task
    └── task_tree (任务树)
```

## 1. 工作流规范 JSON 结构

### 定义位置
**文件**: `src/serializer/dict.py`
**方法**: `serialize_workflow_spec()` (第432-438行)

### 代码定义
```python
def serialize_workflow_spec(self, spec, **kwargs):
    s_state = dict(
        name=spec.name,                    # 工作流名称
        description=spec.description,      # 工作流描述
        file=spec.file                     # 文件路径（可选）
    )
    s_state['task_specs'] = dict(
        (k, v.serialize(self))             # 序列化所有任务规范
        for k, v in list(spec.task_specs.items())
    )
    return s_state
```

### JSON 示例
```json
{
  "name": "my_workflow",
  "description": "工作流描述",
  "file": null,
  "task_specs": {
    "Start": { ... },
    "task1": { ... },
    "task2": { ... }
  }
}
```

## 2. 任务规范 JSON 结构

### 定义位置
**文件**: `src/serializer/dict.py`
**方法**: `serialize_task_spec()` (第149-164行)

### 代码定义
```python
def serialize_task_spec(self, spec):
    s_state = dict(
        name=spec.name,                    # 任务名称
        description=spec.description,      # 任务描述
        manual=spec.manual,                # 是否手动任务
        lookahead=spec.lookahead           # 预测深度
    )
    # 任务类型（完整类路径）
    module_name = spec.__class__.__module__
    s_state['class'] = module_name + '.' + spec.__class__.__name__

    # 任务连接
    s_state['inputs'] = spec._inputs       # 输入任务列表
    s_state['outputs'] = spec._outputs     # 输出任务列表

    # 任务数据
    s_state['data'] = self.serialize_dict(spec.data)
    s_state['defines'] = self.serialize_dict(spec.defines)
    s_state['pre_assign'] = self.serialize_list(spec.pre_assign)
    s_state['post_assign'] = self.serialize_list(spec.post_assign)

    return s_state
```

### 通用任务 JSON 结构
```json
{
  "class": "src.specs.Simple.Simple",
  "name": "task1",
  "description": "任务描述",
  "manual": false,
  "lookahead": 2,
  "inputs": ["Start"],
  "outputs": ["task2"],
  "data": {},
  "defines": {},
  "pre_assign": [],
  "post_assign": []
}
```

## 3. 特定任务类型的扩展字段

### 3.1 StartTask (开始任务)

**定义位置**: `src/serializer/dict.py` 第351-357行

**JSON 结构**:
```json
{
  "class": "src.specs.StartTask.StartTask",
  "name": "Start",
  "description": "",
  "manual": false,
  "lookahead": 2,
  "inputs": [],
  "outputs": ["task1"],
  "data": {},
  "defines": {},
  "pre_assign": [],
  "post_assign": []
}
```

### 3.2 Simple (简单任务)

**定义位置**: `src/serializer/dict.py` 第342-349行

**JSON 结构**: 使用通用任务结构

### 3.3 MultiChoice (多选分支)

**定义位置**: `src/serializer/dict.py` 第282-305行

**额外字段**:
```python
s_state['cond_task_specs'] = []  # 条件-任务对列表
s_state['choice'] = spec.choice  # 选择的任务（可选）
```

**JSON 结构**:
```json
{
  "class": "src.specs.MultiChoice.MultiChoice",
  "name": "choice",
  "cond_task_specs": [
    [["Attrib", "condition_a"], "branch_a"],
    [["Attrib", "condition_b"], "branch_b"]
  ],
  "choice": null,
  ...
}
```

### 3.4 ExclusiveChoice (互斥选择)

**定义位置**: `src/serializer/dict.py` 第230-239行

**额外字段**:
```python
s_state['default_task_spec'] = spec.default_task_spec  # 默认任务
```

**JSON 结构**:
```json
{
  "class": "src.specs.ExclusiveChoice.ExclusiveChoice",
  "name": "decision",
  "cond_task_specs": [
    [["Attrib", "go_left"], "left_path"],
    [["Attrib", "go_right"], "right_path"]
  ],
  "default_task_spec": "default_path",
  "choice": null,
  ...
}
```

### 3.5 Join (汇聚任务)

**定义位置**: `src/serializer/dict.py` 第261-280行

**额外字段**:
```python
s_state['split_task'] = spec.split_task          # 分支任务名称
s_state['threshold'] = b64encode(pickle.dumps(  # 阈值（pickle编码）
    spec.threshold, protocol=pickle.HIGHEST_PROTOCOL))
s_state['cancel_remaining'] = spec.cancel_remaining  # 是否取消剩余分支
```

**JSON 结构**:
```json
{
  "class": "src.specs.Join.Join",
  "name": "join",
  "split_task": "choice",
  "threshold": {"__bytes__": "gAWLAi4="},
  "cancel_remaining": false,
  ...
}
```

### 3.6 Merge (合并任务)

**定义位置**: `src/serializer/dict.py` 第411-414行

**JSON 结构**: 继承自 Join，使用相同结构

## 4. 运算符 JSON 结构

### 定义位置
**文件**: `src/serializer/dict.py` 第123-147行

### 运算符序列化
```python
def serialize_arg(self, arg):
    if isinstance(arg, Attrib):
        return 'Attrib', self.serialize_attrib(arg)
    elif isinstance(arg, PathAttrib):
        return 'PathAttrib', self.serialize_pathattrib(arg)
    elif isinstance(arg, Operator):
        module = arg.__class__.__module__
        arg_type = module + '.' + arg.__class__.__name__
        return arg_type, arg.serialize(self)
    return 'value', arg
```

### 运算符 JSON 示例

#### Attrib (属性)
```json
["Attrib", "field_name"]
```

#### PathAttrib (路径属性)
```json
["PathAttrib", "user/profile/name"]
```

#### Equal (相等)
```json
["src.operators.Equal", [
  ["Attrib", "status"],
  ["value", "active"]
]]
```

#### GreaterThan (大于)
```json
["src.operators.GreaterThan", [
  ["Attrib", "count"],
  ["value", 10]
]]
```

## 5. 工作流实例 JSON 结构

### 定义位置
**文件**: `src/serializer/dict.py` 第462-475行

### 代码定义
```python
def serialize_workflow(self, workflow, include_spec=True, **kwargs):
    s_state = dict()
    if include_spec:
        s_state['wf_spec'] = self.serialize_workflow_spec(
            workflow.spec, **kwargs)

    s_state['data'] = self.serialize_dict(workflow.data)
    value = workflow.last_task
    s_state['last_task'] = value.id if value is not None else None
    s_state['success'] = workflow.success
    s_state['task_tree'] = self.serialize_task(workflow.task_tree)

    return s_state
```

### JSON 结构
```json
{
  "wf_spec": {
    "name": "my_workflow",
    "task_specs": { ... }
  },
  "data": {
    "user_id": "...",
    "status": "..."
  },
  "last_task": "task-uuid",
  "success": true,
  "task_tree": {
    "id": "...",
    "state": 32,
    "children": [ ... ]
  }
}
```

## 6. 任务实例 JSON 结构

### 定义位置
**文件**: `src/serializer/dict.py` 第502-519行

### JSON 结构
```json
{
  "id": "uuid-string",
  "parent": "parent-uuid",
  "children": [ ... ],
  "state": 32,
  "triggered": false,
  "task_spec": "task1",
  "last_state_change": 1234567890.123,
  "data": { ... },
  "internal_data": { ... }
}
```

## 7. JSON 与 Python 对象的转换流程

### 序列化流程 (Python → JSON)

```
WorkflowSpec 对象
    ↓ serialize_workflow_spec()
字典结构
    ↓ json.dumps() (在 JSONSerializer 中)
JSON 字符串
```

### 反序列化流程 (JSON → Python)

```
JSON 字符串
    ↓ json.loads() (在 JSONSerializer 中)
字典结构
    ↓ deserialize_workflow_spec()
WorkflowSpec 对象
```

## 8. 关键代码位置总结

| 功能 | 文件 | 方法 | 行号 |
|------|------|------|------|
| 工作流规范序列化 | dict.py | serialize_workflow_spec | 432-438 |
| 工作流规范反序列化 | dict.py | deserialize_workflow_spec | 440-460 |
| 任务规范序列化 | dict.py | serialize_task_spec | 149-164 |
| 任务规范反序列化 | dict.py | deserialize_task_spec | 166-176 |
| MultiChoice 序列化 | dict.py | serialize_multi_choice | 282-292 |
| ExclusiveChoice 序列化 | dict.py | serialize_exclusive_choice | 230-233 |
| Join 序列化 | dict.py | serialize_join | 261-267 |
| 运算符序列化 | dict.py | serialize_arg | 123-132 |
| JSON 包装 | json.py | serialize_workflow_spec | 25-27 |

## 9. 自定义 JSON 结构

如果需要修改 JSON 结构，需要修改以下位置：

1. **修改工作流结构**: 编辑 `serialize_workflow_spec()` 和 `deserialize_workflow_spec()`
2. **修改任务结构**: 编辑 `serialize_task_spec()` 和 `deserialize_task_spec()`
3. **添加新任务类型**: 在 `dict.py` 中添加 `serialize_xxx()` 和 `deserialize_xxx()` 方法
4. **修改运算符格式**: 编辑 `serialize_arg()` 和 `deserialize_arg()`

## 10. 示例：完整的工作流 JSON

```json
{
  "name": "approval_workflow",
  "description": "审批工作流",
  "file": null,
  "task_specs": {
    "Start": {
      "class": "src.specs.StartTask.StartTask",
      "name": "Start",
      "outputs": ["submit"],
      ...
    },
    "submit": {
      "class": "src.specs.Simple.Simple",
      "name": "submit",
      "description": "提交申请",
      "inputs": ["Start"],
      "outputs": ["review"],
      ...
    },
    "review": {
      "class": "src.specs.ExclusiveChoice.ExclusiveChoice",
      "name": "review",
      "description": "审批决策",
      "inputs": ["submit"],
      "outputs": ["approved", "rejected"],
      "cond_task_specs": [
        [["Attrib", "approved"], "approved"]
      ],
      "default_task_spec": "rejected",
      ...
    },
    "approved": {
      "class": "src.specs.Simple.Simple",
      "name": "approved",
      "description": "批准",
      "inputs": ["review"],
      "outputs": [],
      ...
    },
    "rejected": {
      "class": "src.specs.Simple.Simple",
      "name": "rejected",
      "description": "拒绝",
      "inputs": ["review"],
      "outputs": [],
      ...
    }
  }
}
```

## 参考

- 序列化器基类: `src/serializer/base.py`
- 字典序列化器: `src/serializer/dict.py`
- JSON 序列化器: `src/serializer/json.py`
- 任务规范基类: `src/specs/base.py`
