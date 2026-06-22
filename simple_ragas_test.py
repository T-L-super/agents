import os
os.environ["OPENAI_API_KEY"] = "sk-7399c32563014ddda2250def91094046"
os.environ["OPENAI_BASE_URL"] = "https://api.deepseek.com"

from langchain_openai import ChatOpenAI
from ragas.llms import LangchainLLMWrapper
from ragas import evaluate
from ragas.metrics import faithfulness
from datasets import Dataset

print("开始测试...")

llm = ChatOpenAI(
    model="deepseek-chat",
    api_key="sk-7399c32563014ddda2250def91094046",
    base_url="https://api.deepseek.com",
    temperature=0,
)

evaluator_llm = LangchainLLMWrapper(llm)

dataset = Dataset.from_dict({
    "question": ["什么是线索管理？"],
    "answer": ["线索管理是管理潜在客户的系统。"],
    "contexts": [["线索管理用于管理潜在客户信息。"]],
    "ground_truth": ["线索管理是管理潜在客户的工具。"]
})

print("执行评估...")

result = evaluate(
    dataset,
    metrics=[faithfulness],
    llm=evaluator_llm,
)

print(f"成功!Faithfulness: {result['faithfulness']}")
