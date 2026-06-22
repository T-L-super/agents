import os

from langchain_openai import ChatOpenAI
from ragas import evaluate
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import faithfulness, answer_relevancy, context_precision, context_recall
from datasets import Dataset

from app.config import get_settings
from app.core.retriever import get_retriever
from app.core.generator import generate_answer


def run_evaluation(questions: list[str], ground_truths: list[str]) -> dict:
    settings = get_settings()

    # 配置 RAGAS 使用 DeepSeek 作为评估 LLM
    os.environ["OPENAI_API_KEY"] = settings.llm_api_key
    os.environ["OPENAI_BASE_URL"] = settings.llm_base_url

    evaluator_llm = LangchainLLMWrapper(ChatOpenAI(
        model=settings.llm_model,
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
        temperature=0,
    ))

    retriever = get_retriever()

    answers = []
    contexts_list = []

    for question in questions:
        results = retriever.retrieve(question)
        answer = generate_answer(question, results)
        answers.append(answer)
        contexts_list.append([r.content for r in results])

    dataset = Dataset.from_dict({
        "question": questions,
        "answer": answers,
        "contexts": contexts_list,
        "ground_truth": ground_truths,
    })

    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy, context_precision, context_recall],
        llm=evaluator_llm,
    )

    return {
        "metrics": {
            "faithfulness": result["faithfulness"],
            "answer_relevancy": result["answer_relevancy"],
            "context_precision": result["context_precision"],
            "context_recall": result["context_recall"],
        },
        "details": result.to_pandas().to_dict(orient="records"),
    }
