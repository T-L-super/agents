import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

print("开始加载测试数据...")
with open("scripts/test_data_50.json", "r", encoding="utf-8") as f:
    test_cases = json.load(f)

print(f"加载了 {len(test_cases)} 条测试数据")
print("\n前3个问题:")
for i, tc in enumerate(test_cases[:3], 1):
    print(f"{i}. {tc['question']}")
    print(f"   答案: {tc['ground_truth'][:50]}...")
    print()

print("="*60)
print("开始导入RAG组件...")
try:
    from app.evaluation.ragas_eval import run_evaluation
    print("[OK] 导入成功")
except Exception as e:
    print(f"[ERROR] 导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n开始评估（只跑前3条）...")
questions = [tc["question"] for tc in test_cases[:3]]
ground_truths = [tc["ground_truth"] for tc in test_cases[:3]]

try:
    result = run_evaluation(questions, ground_truths)
    print("\n[OK] 评估完成!")

    print("\n评估结果:")
    for metric, value in result["metrics"].items():
        if isinstance(value, list):
            valid = [x for x in value if x is not None]
            if valid:
                avg = sum(valid) / len(valid)
                print(f"  {metric}: {avg:.4f}")
            else:
                print(f"  {metric}: N/A")
        else:
            print(f"  {metric}: {value:.4f}")

    print("\n保存结果到 eval_result.json...")
    with open("eval_result.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)
    print("[OK] 结果已保存")

except Exception as e:
    print(f"[ERROR] 评估失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
