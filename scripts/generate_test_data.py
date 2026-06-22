"""批量生成 RAGAS 测试数据：从 chunk 中选 100 条，用 LLM 生成改写问题和标准答案"""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import get_settings
from app.core.generator import get_llm

PROMPT_TEMPLATE = """你是一个测试数据生成专家。根据以下文档内容，生成 1 个语义改写问题和对应的标准答案。

要求：
1. 问题要用口语化的表达，不能和文档标题或原始问题完全一样，但语义要一致
2. 标准答案要基于文档内容，简洁准确，50-150字
3. 输出 JSON 格式：{{"question": "...", "ground_truth": "..."}}

文档标题：{title}
文档内容：
{content}

只输出 JSON，不要其他内容："""


def main():
    with open("test_all_candidates.json", "r", encoding="utf-8") as f:
        candidates = json.load(f)

    # 选 100 条：按内容长度均匀采样，覆盖不同主题
    step = max(1, len(candidates) // 100)
    selected = candidates[::step][:100]

    print(f"总共 {len(candidates)} 个候选，选取 {len(selected)} 个")

    llm = get_llm()
    test_cases = []

    for i, cand in enumerate(selected):
        title = cand["title"]
        content = cand["content"][:1500]  # 截断避免过长

        prompt = PROMPT_TEMPLATE.format(title=title, content=content)

        try:
            resp = llm.invoke(prompt)
            text = resp.content.strip()
            # 提取 JSON
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
                text = text.strip()
            result = json.loads(text)
            test_cases.append({
                "question": result["question"],
                "ground_truth": result["ground_truth"],
                "source_chunk_id": cand["chunk_id"],
                "source_title": title,
            })
        except Exception as e:
            print(f"  [{i+1}] 跳过: {title[:30]}... 错误: {e}")
            continue

        if (i + 1) % 10 == 0:
            print(f"  已处理 {i+1}/{len(selected)}")

    # 保存
    output_path = "scripts/test_data_100.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(test_cases, f, ensure_ascii=False, indent=2)

    print(f"\n完成！共生成 {len(test_cases)} 条测试数据 -> {output_path}")


if __name__ == "__main__":
    main()
