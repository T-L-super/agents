import sys
import os

print("=" * 70)
print("RAGAS 50条测试 - 直接运行")
print("=" * 70)

try:
    print("\n[1] 导入必要的模块...")
    from app.config import get_settings
    from app.evaluation.ragas_eval import run_evaluation
    import json

    print("[OK] 模块导入成功")

    print("\n[2] 加载测试数据...")
    with open("scripts/test_data_50.json", "r", encoding="utf-8") as f:
        test_data = json.load(f)

    questions = [item["question"] for item in test_data]
    ground_truths = [item["ground_truth"] for item in test_data]

    print(f"[OK] 加载了 {len(questions)} 条测试数据")

    print("\n[3] 开始评估...")
    print("这可能需要几分钟，请耐心等待...")

    result = run_evaluation(questions, ground_truths)

    print("\n[OK] 评估完成！")

    print("\n" + "=" * 70)
    print("评估结果")
    print("=" * 70)

    # 显示结果摘要
    metrics = result.get("metrics", {})

    def calc_avg(values):
        if not values:
            return 0
        valid = [v for v in values if v is not None]
        return sum(valid) / len(valid) if valid else 0

    print(f"\n平均分数:")
    print(f"  - Faithfulness:       {calc_avg(metrics.get('faithfulness', [])):.4f}")
    print(f"  - Context Precision:  {calc_avg(metrics.get('context_precision', [])):.4f}")
    print(f"  - Context Recall:      {calc_avg(metrics.get('context_recall', [])):.4f}")

    print("\n" + "=" * 70)
    print(f"结果已保存到: eval_result.json")
    print("=" * 70)

except Exception as e:
    print(f"\n[ERROR] {e}")
    import traceback
    traceback.print_exc()
