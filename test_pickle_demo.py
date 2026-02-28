#!/usr/bin/env python3
"""
演示为什么使用 BASE64 + Pickle 以及常见错误
"""
import base64
import pickle
import json


def demo_why_use_pickle():
    """演示为什么需要使用 pickle"""
    print("=" * 60)
    print("为什么使用 BASE64 + Pickle？")
    print("=" * 60)

    # 1. JSON 的限制
    print("\n1. JSON 只能存储基本类型:")
    json_compatible = {
        "string": "hello",
        "number": 42,
        "boolean": True,
        "null": None,
        "list": [1, 2, 3],
        "dict": {"key": "value"}
    }
    print(f"   可以: {json.dumps(json_compatible)}")

    # 2. Pickle 可以序列化任意 Python 对象
    print("\n2. Pickle 可以序列化复杂对象:")

    complex_objects = {
        "set": {1, 2, 3},
        "tuple": (1, 2, 3),
        "bytes": b"binary data",
    }

    for name, obj in complex_objects.items():
        try:
            json.dumps(obj)
            print(f"   ✓ {name}: JSON 可以序列化")
        except (TypeError, ValueError) as e:
            print(f"   ✗ {name}: JSON 不能序列化 - {type(e).__name__}")
            # 但 pickle 可以
            try:
                pickled = pickle.dumps(obj)
                print(f"      但 Pickle 可以: {len(pickled)} 字节")
            except Exception as pe:
                print(f"      Pickle 也失败: {type(pe).__name__}")


def demo_correct_encoding():
    """演示如何正确生成 BASE64 编码"""
    print("\n" + "=" * 60)
    print("如何正确生成 BASE64 编码的 Pickle 数据")
    print("=" * 60)

    test_data = {
        "is_valid": True,
        "priority": "high",
        "count": 42,
        "tags": ["urgent", "important"],
        "metadata": {"author": "system", "version": 1}
    }

    print("\n生成的 BASE64 编码:")
    for key, value in test_data.items():
        # 正确的步骤
        pickled = pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL)
        b64 = base64.b64encode(pickled).decode('ascii')
        print(f'  "{key}": "{b64}"')

        # 验证可以解码回来
        decoded = pickle.loads(base64.b64decode(b64))
        assert decoded == value, f"解码失败: {decoded} != {value}"


def demo_common_errors():
    """演示常见错误"""
    print("\n" + "=" * 60)
    print("常见错误示例")
    print("=" * 60)

    # 错误 1: 直接 BASE64 编码字符串
    print("\n错误 1: 直接 BASE64 编码字符串 (没有 pickle)")
    wrong_b64 = base64.b64encode("high".encode()).decode()
    print(f'  生成: "{wrong_b64}"')
    try:
        pickle.loads(base64.b64decode(wrong_b64))
        print("  ✓ 可以解码")
    except Exception as e:
        print(f"  ✗ 解码失败: {type(e).__name__}: {e}")

    # 错误 2: 直接使用原始值
    print("\n错误 2: 直接在 JSON 中使用原始值")
    print('  "is_valid": true  ← 这是 JSON 布尔值，不是 pickle')
    print('  应该是: "is_valid": "gAWILg=="  ← BASE64 编码的 pickle')

    # 错误 3: 使用错误的 pickle 协议
    print("\n错误 3: 不同 Python 版本的 pickle 协议")
    value = "test"
    for protocol in [0, 1, 2, 3, 4, 5]:
        try:
            pickled = pickle.dumps(value, protocol=protocol)
            b64 = base64.b64encode(pickled).decode()
            print(f"  协议 {protocol}: {b64} ({len(b64)} 字符)")
        except ValueError as e:
            print(f"  协议 {protocol}: 不支持 - {e}")


def demo_security_risk():
    """演示安全风险"""
    print("\n" + "=" * 60)
    print("⚠️  安全风险演示")
    print("=" * 60)

    print("\nPickle 可以执行任意代码!")
    print("恶意的 pickle 数据可以:")
    print("  - 执行系统命令")
    print("  - 读取/删除文件")
    print("  - 窃取数据")
    print("  - 安装后门")

    print("\n因此:")
    print("  ✓ 只在可信环境中使用")
    print("  ✓ 不要反序列化来自外部的数据")
    print("  ✓ 考虑使用 JSON 等更安全的格式")


def generate_workflow_json():
    """生成一个完整的工作流 JSON 示例"""
    print("\n" + "=" * 60)
    print("生成完整的工作流 JSON 示例")
    print("=" * 60)

    # 准备数据
    defines_data = {
        "is_valid": True,
        "max_retries": 3,
        "timeout": 30.0
    }

    task_data = {
        "priority": "high",
        "tags": ["urgent", "critical"],
        "metadata": {"created_by": "system"}
    }

    # 生成 BASE64 编码
    defines_encoded = {}
    for key, value in defines_data.items():
        pickled = pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL)
        defines_encoded[key] = base64.b64encode(pickled).decode('ascii')

    data_encoded = {}
    for key, value in task_data.items():
        pickled = pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL)
        data_encoded[key] = base64.b64encode(pickled).decode('ascii')

    # 构建工作流
    workflow = {
        "name": "example_workflow",
        "task_specs": {
            "my_task": {
                "class": "src.specs.Simple.Simple",
                "name": "my_task",
                "defines": defines_encoded,
                "data": data_encoded
            }
        }
    }

    print("\n生成的 JSON:")
    print(json.dumps(workflow, indent=2))


if __name__ == "__main__":
    demo_why_use_pickle()
    demo_correct_encoding()
    demo_common_errors()
    demo_security_risk()
    generate_workflow_json()

    print("\n" + "=" * 60)
    print("总结")
    print("=" * 60)
    print("""
为什么使用 BASE64 + Pickle:
1. Pickle 可以序列化任意 Python 对象 (JSON 只能基本类型)
2. BASE64 将二进制数据转为文本，可以存储在 JSON 中
3. 适合保存和恢复完整的工作流状态

为什么会报错:
1. 直接使用原始值 (如 true, "high") 而不是 BASE64 编码
2. BASE64 编码了字符串但没有先 pickle
3. 使用了错误的 pickle 协议或数据损坏

如何正确生成:
```python
import base64
import pickle

value = "your_value"
pickled = pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL)
b64 = base64.b64encode(pickled).decode('ascii')
# 在 JSON 中使用: "key": "gAWVCAAAAAAAAACMBGhpZ2iULg=="
```
    """)
