import sys
import os

# 设置环境变量以便看到所有输出
os.environ['PYTHONUNBUFFERED'] = '1'

sys.path.insert(0, os.getcwd())

print("步骤1: 导入必要的库...")
try:
    import json
    print("  - json: OK")
except Exception as e:
    print(f"  - json: FAILED - {e}")
    sys.exit(1)

print("\n步骤2: 加载测试数据...")
try:
    with open("scripts/test_data_50.json", "r", encoding="utf-8") as f:
        test_cases = json.load(f)
    print(f"  - 成功加载 {len(test_cases)} 条测试数据")
except Exception as e:
    print(f"  - 加载数据失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n步骤3: 导入RAG组件...")
try:
    from app.evaluation.ragas_eval import run_evaluation
    print("  - run_evaluation: OK")
except Exception as e:
    print(f"  - run_evaluation导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n步骤4: 准备测试数据（只跑前3条）...")
questions = [tc["question"] for tc in test_cases[:3]]
ground_truths = [tc["ground_truth"] for tc in test_cases[:3]]
print(f"  - 问题数量: {len(questions)}")

print("\n步骤5: 开始评估...")
try:
    result = run_evaluation(questions, ground_truths)
    print("  - 评估完成!")
except Exception as e:
    print(f"  - 评估失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n步骤6: 保存结果...")
try:
    with open("eval_result.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)
    print("  - 结果已保存到 eval_result.json")
except Exception as e:
    print(f"  - 保存失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "="*60)
print("评估完成！以下是结果摘要：")
print("="*60)
for metric, value in result["metrics"].items():
    if isinstance(value, list):
        valid = [x for x in value if x is not None]
        if valid:
            avg = sum(valid) / len(valid)
            print(f"{metric}: {avg:.4f}")
        else:
            print(f"{metric}: N/A")
    else:
        print(f"{metric}: {value:.4f}")
