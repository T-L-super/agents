import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

print("="*60)
print("RAGAS 环境检查")
print("="*60)

# 检查RAGAS版本
try:
    import ragas
    print(f"\n[1] RAGAS 版本: {ragas.__version__}")
except Exception as e:
    print(f"\n[ERROR] 无法导入RAGAS: {e}")

# 检查相关依赖
print(f"\n[2] 检查关键依赖:")
dependencies = [
    "langchain",
    "langchain_openai",
    "langchain_community",
    "datasets",
    "openai"
]

for dep in dependencies:
    try:
        __import__(dep)
        print(f"    [OK] {dep}")
    except ImportError:
        print(f"    [MISSING] {dep}")

# 检查ChatOpenAI
print(f"\n[3] 测试 ChatOpenAI 配置:")
try:
    from langchain_openai import ChatOpenAI

    print("    测试不同的配置方式...")

    # 方式1: 标准配置
    try:
        llm1 = ChatOpenAI(
            model="deepseek-chat",
            api_key="sk-7399c32563014ddda2250def91094046",
            base_url="https://api.deepseek.com",
            timeout=30,
            max_retries=2
        )
        resp1 = llm1.invoke("说'测试1'")
        print(f"    [OK] 方式1 (timeout=30): {resp1.content}")
    except Exception as e:
        print(f"    [ERROR] 方式1失败: {e}")

    # 方式2: 使用http_client
    try:
        from langchain_openai import OpenAI
        import httpx

        http_client = httpx.Client(timeout=30.0)
        llm2 = OpenAI(
            model="deepseek-chat",
            api_key="sk-7399c32563014ddda2250def91094046",
            base_url="https://api.deepseek.com",
            http_client=http_client
        )
        resp2 = llm2.invoke("说'测试2'")
        print(f"    [OK] 方式2 (http_client): {resp2.content}")
    except Exception as e:
        print(f"    [ERROR] 方式2失败: {e}")

except Exception as e:
    print(f"    [ERROR] {e}")
    import traceback
    traceback.print_exc()

# 检查RAGAS evaluate函数签名
print(f"\n[4] RAGAS evaluate 函数签名:")
try:
    from ragas import evaluate
    import inspect
    sig = inspect.signature(evaluate)
    print(f"    参数: {list(sig.parameters.keys())}")
except Exception as e:
    print(f"    [ERROR] {e}")

# 检查Faithfulness metric
print(f"\n[5] RAGAS Metrics 配置:")
try:
    from ragas.metrics import faithfulness
    print(f"    faithfulness 类型: {type(faithfulness)}")

    # 检查是否有初始化参数
    import inspect
    if hasattr(faithfulness, '__init__'):
        sig = inspect.signature(faithfulness.__init__)
        print(f"    初始化参数: {list(sig.parameters.keys())}")
except Exception as e:
    print(f"    [ERROR] {e}")

print("\n" + "="*60)
print("环境检查完成")
print("="*60)
