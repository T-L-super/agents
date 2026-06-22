"""RAGAS 评估脚本：用语义改写问题测试 RAG 回答质量

用法:
    python scripts/run_eval.py                    # 使用 test_data_100.json (100条)
    python scripts/run_eval.py --data my_data.json # 使用自定义数据文件
    python scripts/run_eval.py --limit 10          # 只跑前10条
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.evaluation.ragas_eval import run_evaluation


def main():
    parser = argparse.ArgumentParser(description="RAGAS 评估")
    parser.add_argument("--data", default="scripts/test_data_100.json", help="测试数据 JSON 文件路径")
    parser.add_argument("--limit", type=int, default=0, help="只跑前 N 条（0=全部）")
    parser.add_argument("--output", default="eval_result.json", help="结果输出文件")
    args = parser.parse_args()

    with open(args.data, "r", encoding="utf-8") as f:
        test_cases = json.load(f)

    if args.limit > 0:
        test_cases = test_cases[: args.limit]

    questions = [c["question"] for c in test_cases]
    ground_truths = [c["ground_truth"] for c in test_cases]

    print("=" * 60)
    print(f"RAGAS 评估：{len(test_cases)} 条语义改写问题")
    print(f"数据文件：{args.data}")
    print("=" * 60)

    for i, q in enumerate(questions, 1):
        print(f"\n  [{i}] {q[:60]}...")

    print(f"\n{'=' * 60}")
    print("开始评估...\n")

    result = run_evaluation(questions, ground_truths)

    print("=" * 60)
    print("评估结果：")
    print("=" * 60)
    for metric, value in result["metrics"].items():
        if isinstance(value, list):
            valid = [x for x in value if x is not None]
            if valid:
                avg = sum(valid) / len(valid)
                print(f"  {metric}: {avg:.4f} (avg of {len(valid)}/{len(value)} valid)")
            else:
                print(f"  {metric}: N/A (all None)")
        else:
            print(f"  {metric}: {value:.4f}")

    # 保存详细结果
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)
    print(f"\n详细结果已保存到 {args.output}")

    # 汇总每题分数
    print(f"\n{'=' * 60}")
    print("逐题分数：")
    print(f"{'#':<4} {'faith':>8} {'recall':>8} {'question':<40}")
    print("-" * 64)
    details = result["details"]
    for i, d in enumerate(details):
        q = d.get("question", "")[:38]
        f = d.get("faithfulness", "")
        r = d.get("context_recall", "")
        f_str = f"{f:.2f}" if isinstance(f, (int, float)) else "N/A"
        r_str = f"{r:.2f}" if isinstance(r, (int, float)) else "N/A"
        print(f"{i+1:<4} {f_str:>8} {r_str:>8} {q}")


if __name__ == "__main__":
    main()
