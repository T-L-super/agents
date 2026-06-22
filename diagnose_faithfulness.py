import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

print("="*60)
print("RAGAS Faithfulness 诊断测试")
print("="*60)

from app.config import get_settings
settings = get_settings()

# 配置环境变量
os.environ["OPENAI_API_KEY"] = settings.llm_api_key
os.environ["OPENAI_BASE_URL"] = settings.llm_base_url

print(f"\n[1] LLM 配置:")
print(f"    模型: {settings.llm_model}")
print(f"    API URL: {settings.llm_base_url}")
print(f"    API Key: {settings.llm_api_key[:10]}...")

print(f"\n[2] 测试 LLM 连接:")
try:
    from langchain_openai import ChatOpenAI
    from ragas.llms import LangchainLLMWrapper

    llm = ChatOpenAI(
        model=settings.llm_model,
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
        temperature=0,
    )

    # 测试LLM调用
    test_prompt = "你好，请回复'测试成功'"
    response = llm.invoke(test_prompt)
    print(f"    [OK] LLM 连接成功")
    print(f"    响应: {response.content}")

except Exception as e:
    print(f"    [ERROR] LLM 连接失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print(f"\n[3] 测试 RAGAS Faithfulness 指标:")

try:
    from ragas import evaluate
    from ragas.metrics import faithfulness, context_precision, context_recall
    from datasets import Dataset

    # 创建测试数据
    test_data = {
        "question": ["申学邦的线索管理是什么？"],
        "answer": ["线索管理是用于管理未签约学生的一个功能模块。"],
        "contexts": [["线索管理用于管理未签约的学生线索，支持自定义字段、顾问分配、跟进查看，并可设置自动转为学生管理的规则。"]],
        "ground_truth": ["线索管理用于管理未签约的学生线索，支持自定义字段、顾问分配、跟进查看。"]
    }

    dataset = Dataset.from_dict(test_data)

    # 创建评估器
    evaluator_llm = LangchainLLMWrapper(llm, bypass_n=True)

    print("    正在运行Faithfulness评估...")

    # 只测试faithfulness
    result = evaluate(
        dataset,
        metrics=[faithfulness],
        llm=evaluator_llm,
    )

    print(f"    [OK] Faithfulness 计算成功!")
    print(f"    分数: {result['faithfulness']}")

except Exception as e:
    print(f"    [ERROR] Faithfulness 计算失败: {e}")
    import traceback
    traceback.print_exc()

    print("\n    可能的原因:")
    print("    1. LLM API 调用失败")
    print("    2. 返回格式不符合RAGAS预期")
    print("    3. 网络连接问题")
    print("    4. bypass_n=True 可能导致某些问题")

    # 尝试不使用bypass_n
    print("\n    [4] 尝试不使用 bypass_n 参数:")
    try:
        evaluator_llm_no_bypass = LangchainLLMWrapper(llm)

        result = evaluate(
            dataset,
            metrics=[faithfulness],
            llm=evaluator_llm_no_bypass,
        )

        print(f"    [OK] 成功! 分数: {result['faithfulness']}")
    except Exception as e2:
        print(f"    [ERROR] 仍然失败: {e2}")

print("\n" + "="*60)
print("诊断完成")
print("="*60)
