import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

print("="*60)
print("RAGAS 0.2.15 Faithfulness 测试")
print("="*60)

from app.config import get_settings
settings = get_settings()

os.environ["OPENAI_API_KEY"] = settings.llm_api_key
os.environ["OPENAI_BASE_URL"] = settings.llm_base_url

print(f"\n[1] RAGAS 版本:")
import ragas
print(f"    版本: {ragas.__version__}")

print(f"\n[2] 测试 LangchainLLMWrapper:")
from ragas.llms import LangchainLLMWrapper
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model=settings.llm_model,
    api_key=settings.llm_api_key,
    base_url=settings.llm_base_url,
    temperature=0,
)

evaluator_llm = LangchainLLMWrapper(llm)
print("    [OK] LangchainLLMWrapper 创建成功")

print(f"\n[3] 测试 RAGAS 0.2.x API:")
from ragas.metrics import faithfulness, context_precision, context_recall

print(f"    faithfulness 类型: {type(faithfulness)}")
print(f"    context_precision 类型: {type(context_precision)}")
print(f"    context_recall 类型: {type(context_recall)}")

print(f"\n[4] 测试完整评估流程:")
from ragas import evaluate
from datasets import Dataset

test_data = {
    "question": ["申学邦的线索管理是什么？"],
    "answer": ["线索管理是用于管理未签约学生的一个功能模块。"],
    "contexts": [["线索管理用于管理未签约的学生线索，支持自定义字段、顾问分配、跟进查看。"]],
    "ground_truth": ["线索管理用于管理未签约的学生线索。"]
}

dataset = Dataset.from_dict(test_data)

print("    正在运行评估（可能需要一些时间）...")

result = evaluate(
    dataset,
    metrics=[faithfulness, context_precision, context_recall],
    llm=evaluator_llm,
)

print(f"    [OK] 评估完成!")
print(f"    Faithfulness 分数: {result['faithfulness']}")
print(f"    Context Precision 分数: {result['context_precision']}")
print(f"    Context Recall 分数: {result['context_recall']}")

print("\n" + "="*60)
print("测试成功！RAGAS 0.2.15 工作正常")
print("="*60)
