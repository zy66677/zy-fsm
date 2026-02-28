#!/usr/bin/env python3
"""
工具脚本：生成用于工作流 JSON 的 BASE64 编码 Pickle 数据

使用方法:
    python3 generate_pickle_base64.py

交互式输入数据，自动生成正确的 BASE64 编码
"""
import base64
import pickle
import json
import sys


def encode_value(value):
    """将 Python 值编码为 BASE64 字符串"""
    pickled = pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL)
    b64 = base64.b64encode(pickled).decode('ascii')
    return b64


def decode_value(b64_string):
    """从 BASE64 字符串解码为 Python 值"""
    try:
        decoded = pickle.loads(base64.b64decode(b64_string))
        return decoded, None
    except Exception as e:
        return None, str(e)


def parse_input(user_input):
    """解析用户输入为 Python 值"""
    user_input = user_input.strip()

    # 尝试作为 JSON 解析
    try:
        return json.loads(user_input)
    except json.JSONDecodeError:
        pass

    # 尝试作为 Python 字面量
    try:
        return eval(user_input, {"__builtins__": {}})
    except:
        pass

    # 作为字符串返回
    return user_input


def interactive_mode():
    """交互式模式"""
    print("=" * 60)
    print("BASE64 + Pickle 编码生成器")
    print("=" * 60)
    print("\n输入 Python 值，自动生成 BASE64 编码")
    print("支持的格式:")
    print("  - 布尔值: true, false")
    print("  - 数字: 42, 3.14")
    print("  - 字符串: hello 或 \"hello world\"")
    print("  - 列表: [1, 2, 3]")
    print("  - 字典: {\"key\": \"value\"}")
    print("\n输入 'q' 退出, 'd' 进入解码模式\n")

    while True:
        try:
            user_input = input("输入值 > ").strip()

            if user_input.lower() == 'q':
                print("退出")
                break

            if user_input.lower() == 'd':
                decode_mode()
                continue

            if not user_input:
                continue

            # 解析输入
            value = parse_input(user_input)

            # 编码
            b64 = encode_value(value)

            # 显示结果
            print(f"\n原始值: {value}")
            print(f"类型: {type(value).__name__}")
            print(f"BASE64: {b64}")

            # 验证
            decoded, error = decode_value(b64)
            if error:
                print(f"⚠️  验证失败: {error}")
            else:
                print(f"✓ 验证成功: {decoded == value}")

            # 生成 JSON 片段
            print(f'\nJSON 片段: "your_key": "{b64}"')
            print()

        except KeyboardInterrupt:
            print("\n退出")
            break
        except Exception as e:
            print(f"错误: {e}\n")


def decode_mode():
    """解码模式"""
    print("\n" + "=" * 60)
    print("BASE64 解码模式")
    print("=" * 60)
    print("输入 BASE64 字符串进行解码")
    print("输入 'q' 返回编码模式\n")

    while True:
        try:
            user_input = input("BASE64 > ").strip()

            if user_input.lower() == 'q':
                print("返回编码模式\n")
                break

            if not user_input:
                continue

            # 解码
            decoded, error = decode_value(user_input)

            if error:
                print(f"✗ 解码失败: {error}\n")
            else:
                print(f"\n解码值: {decoded}")
                print(f"类型: {type(decoded).__name__}\n")

        except KeyboardInterrupt:
            print("\n返回编码模式\n")
            break


def batch_mode(data_dict):
    """批量模式：处理字典数据"""
    print("=" * 60)
    print("批量编码模式")
    print("=" * 60)

    result = {}
    for key, value in data_dict.items():
        b64 = encode_value(value)
        result[key] = b64
        print(f'  "{key}": "{b64}"  # {type(value).__name__}: {value}')

    return result


def main():
    """主函数"""
    if len(sys.argv) > 1:
        # 命令行参数模式
        if sys.argv[1] == '--help' or sys.argv[1] == '-h':
            print(__doc__)
            return

        # 批量编码
        try:
            data = json.loads(sys.argv[1])
            if isinstance(data, dict):
                result = batch_mode(data)
                print("\n完整 JSON:")
                print(json.dumps(result, indent=2))
            else:
                value = data
                b64 = encode_value(value)
                print(f'"{b64}"')
        except Exception as e:
            print(f"错误: {e}")
            print("使用 --help 查看帮助")
    else:
        # 交互式模式
        interactive_mode()


if __name__ == "__main__":
    main()
