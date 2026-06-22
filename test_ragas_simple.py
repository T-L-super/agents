import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

print("开始RAGAS 0.2.15测试...")

from app.config import get_settings
settings = get_settings()

os.environ["OPENAI_API_KEY"] = settings.llm_api_key
os.environ["OPENAI_BASE_URL"] = settings.llm_base_url

print("测试RAGAS导入...")
from ragas import evaluate
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import faithfulness, context_precision, context_recall
from langchain_openai import ChatOpenAI
from datasets import Dataset

print("创建LLM...")
llm = ChatOpenAI(
    model=settings.llm_model,
    api_key=settings.llm_api_key,
    base_url=settings.llm_base_url,
    temperature=0,
)

print("创建评估器...")
evaluator_llm = LangchainLLMWrapper(llm)

print("创建测试数据...")
test_data = {
    "question": ["申学邦的线索管理是什么？"],
    "answer": ["线索管理是用于管理未签约学生的一个功能模块。"],
    "contexts": [["线索管理用于管理未签约的学生线索，支持自定义字段、顾问分配、跟进查看。"]],
    "ground_truth": ["线索管理用于管理未签约的学生线索。"]
}

dataset = Dataset.from_dict(test_data)

print("执行评估（这可能需要一些时间）...")
result = evaluate(
    dataset,
    metrics=[faithfulness, context_precision, context_recall],
    llm=evaluator_llm,
)

print(f"评估完成!")
print(f"Faithfulness: {result['faithfulness']}")
print(f"Context Precision: {result['context_precision']}")
print(f"Context Recall: {result['context_recall']}")
print("测试成功!")
