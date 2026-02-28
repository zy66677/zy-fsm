# 测试文档

## 测试概述

本项目包含完整的测试套件，用于验证工作流引擎的各项功能。所有测试都通过 JSON 文件导入工作流，无需手动编写 Python 代码创建工作流。

## 测试结构

```
tests/
├── __init__.py
├── fixtures/                          # 测试用的工作流 JSON 文件
│   ├── simple_workflow.json          # 简单顺序工作流
│   ├── multi_choice_workflow.json    # 多选分支工作流
│   └── exclusive_choice_workflow.json # 互斥选择工作流
├── test_json_workflows.py            # JSON 序列化/反序列化测试
├── test_workflow_execution.py        # 工作流执行测试
├── test_operators.py                 # 运算符和条件测试
├── test_task_specs.py                # 任务规范测试
└── test_integration.py               # 集成测试
```

## 测试用例说明

### 1. JSON 工作流测试 (test_json_workflows.py)

测试从 JSON 文件加载和序列化工作流的功能。

**测试内容：**
- ✅ 加载简单顺序工作流
- ✅ 加载多选分支工作流
- ✅ 加载互斥选择工作流
- ✅ 工作流序列化和反序列化（往返测试）
- ✅ 从 JSON 创建并执行工作流
- ✅ 带运行时数据的工作流序列化

### 2. 工作流执行测试 (test_workflow_execution.py)

测试工作流的执行、状态管理和控制流程。

**测试内容：**
- ✅ 简单工作流的完整执行
- ✅ 任务状态转换（READY → COMPLETED）
- ✅ 工作流数据流传递
- ✅ 工作流取消功能
- ✅ 多选分支执行
- ✅ 工作流重置功能
- ✅ 任务树迭代

### 3. 运算符测试 (test_operators.py)

测试条件运算符和数据访问功能。

**测试内容：**
- ✅ Equal（相等）运算符
- ✅ NotEqual（不等）运算符
- ✅ GreaterThan（大于）运算符
- ✅ LessThan（小于）运算符
- ✅ Match（正则匹配）运算符
- ✅ Attrib（属性访问）
- ✅ PathAttrib（嵌套路径访问）
- ✅ Assign（赋值）运算符
- ✅ 运算符序列化

### 4. 任务规范测试 (test_task_specs.py)

测试各种任务类型的创建和连接。

**测试内容：**
- ✅ WorkflowSpec 创建
- ✅ Simple 任务规范
- ✅ 任务连接
- ✅ MultiChoice 任务规范
- ✅ ExclusiveChoice 任务规范
- ✅ Join 任务规范
- ✅ 工作流验证
- ✅ 工作流结构导出
- ✅ 任务规范序列化

### 5. 集成测试 (test_integration.py)

测试完整的工作流场景和端到端功能。

**测试内容：**
- ✅ 完整工作流生命周期（加载→执行→序列化→恢复）
- ✅ 多分支并行工作流
- ✅ 条件分支工作流
- ✅ 错误处理
- ✅ 工作流持久化（保存/加载文件）
- ✅ 多工作流实例隔离

## 运行测试

### 激活环境

```bash
# 方法1: 使用激活脚本
cd /home/zhangyan/job/emgency_fsm
source activate_env.sh

# 方法2: 手动激活
eval "$(~/miniconda3/bin/conda shell.bash hook)"
conda activate fsm_env
```

### 运行所有测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行所有测试并显示覆盖率
pytest tests/ -v --cov=src --cov-report=html

# 运行所有测试（详细输出）
pytest tests/ -vv
```

### 运行特定测试文件

```bash
# 只运行 JSON 工作流测试
pytest tests/test_json_workflows.py -v

# 只运行工作流执行测试
pytest tests/test_workflow_execution.py -v

# 只运行集成测试
pytest tests/test_integration.py -v
```

### 运行特定测试用例

```bash
# 运行特定的测试类
pytest tests/test_json_workflows.py::TestJSONSerialization -v

# 运行特定的测试方法
pytest tests/test_json_workflows.py::TestJSONSerialization::test_load_simple_workflow -v
```

### 使用 conda run（无需激活环境）

```bash
# 直接运行测试
~/miniconda3/bin/conda run -n fsm_env pytest tests/ -v

# 带覆盖率报告
~/miniconda3/bin/conda run -n fsm_env pytest tests/ -v --cov=src
```

## 测试输出示例

```
========================= test session starts ==========================
platform linux -- Python 3.10.19, pytest-9.0.2
collected 35 items

tests/test_json_workflows.py::TestJSONSerialization::test_load_simple_workflow PASSED [ 2%]
tests/test_json_workflows.py::TestJSONSerialization::test_load_multi_choice_workflow PASSED [ 5%]
tests/test_json_workflows.py::TestJSONSerialization::test_load_exclusive_choice_workflow PASSED [ 8%]
tests/test_workflow_execution.py::TestWorkflowExecution::test_simple_workflow_execution PASSED [ 11%]
tests/test_operators.py::TestOperators::test_equal_operator PASSED [ 14%]
...

========================= 35 passed in 2.45s ===========================
```

## 测试覆盖率

运行带覆盖率的测试后，会生成 HTML 报告：

```bash
pytest tests/ --cov=src --cov-report=html

# 查看报告
firefox htmlcov/index.html  # 或使用其他浏览器
```

## 工作流 JSON 文件格式

### 简单工作流示例 (simple_workflow.json)

```json
{
  "name": "simple_workflow",
  "description": "A simple sequential workflow",
  "file": null,
  "task_specs": {
    "Start": {
      "class": "src.specs.StartTask.StartTask",
      "name": "Start",
      "outputs": ["task1"],
      ...
    },
    "task1": {
      "class": "src.specs.Simple.Simple",
      "name": "task1",
      "inputs": ["Start"],
      "outputs": ["task2"],
      ...
    }
  }
}
```

### 多选分支工作流 (multi_choice_workflow.json)

包含并行分支和汇聚点的工作流。

### 互斥选择工作流 (exclusive_choice_workflow.json)

包含条件分支，只执行一个匹配的路径。

## 添加新测试

### 1. 创建新的工作流 JSON

```bash
# 在 tests/fixtures/ 目录下创建新的 JSON 文件
vim tests/fixtures/my_workflow.json
```

### 2. 编写测试用例

```python
def test_my_workflow(self, serializer, fixtures_dir):
    """Test my custom workflow"""
    json_path = os.path.join(fixtures_dir, 'my_workflow.json')

    with open(json_path, 'r') as f:
        json_data = f.read()

    spec = serializer.deserialize_workflow_spec(json_data)
    workflow = Workflow(spec)

    # 执行测试
    workflow.run_all()
    assert workflow.is_completed()
```

## 常见问题

### Q: 测试失败，提示模块导入错误
```bash
# 确保在项目根目录运行测试
cd /home/zhangyan/job/emgency_fsm
pytest tests/ -v
```

### Q: 如何调试失败的测试？
```bash
# 使用 -s 参数显示 print 输出
pytest tests/test_json_workflows.py -v -s

# 使用 --pdb 在失败时进入调试器
pytest tests/test_json_workflows.py --pdb
```

### Q: 如何只运行失败的测试？
```bash
# 第一次运行
pytest tests/ -v

# 只重新运行失败的测试
pytest tests/ --lf
```

### Q: 如何生成测试报告？
```bash
# 生成 JUnit XML 报告
pytest tests/ --junitxml=report.xml

# 生成 HTML 报告（需要安装 pytest-html）
pip install pytest-html
pytest tests/ --html=report.html
```

## 持续集成

可以将测试集成到 CI/CD 流程中：

```yaml
# .github/workflows/test.yml 示例
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: conda-incubator/setup-miniconda@v2
        with:
          environment-file: environment.yml
      - run: pytest tests/ -v --cov=src
```

## 测试最佳实践

1. **每次修改代码后运行测试**
   ```bash
   pytest tests/ -v
   ```

2. **提交代码前确保所有测试通过**
   ```bash
   pytest tests/ -v --cov=src
   ```

3. **为新功能添加测试用例**
   - 在 `tests/fixtures/` 添加新的工作流 JSON
   - 在相应的测试文件中添加测试方法

4. **保持测试独立性**
   - 每个测试应该能独立运行
   - 不依赖其他测试的执行顺序

## 更多信息

- pytest 文档: https://docs.pytest.org/
- 测试覆盖率: https://coverage.readthedocs.io/
- 项目依赖: 查看 `DEPENDENCIES_CHECK.md`
- 环境配置: 查看 `environment.yml`
