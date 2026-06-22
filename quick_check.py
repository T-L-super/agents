"""
快速检查评估状态
"""

import os
import json
from pathlib import Path

print("=" * 70)
print("评估状态快速检查")
print("=" * 70)

# 1. 检查结果文件
result_file = Path("eval_result.json")

if result_file.exists():
    print("\n[OK] eval_result.json 文件存在")
    size = result_file.stat().st_size
    print(f"    文件大小: {size} 字节")

    if size > 100:
        try:
            with open(result_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            print(f"\n[结果]")
            print(f"  - 问题数量: {data.get('num_questions', 'N/A')}")
            print(f"  - 生成回答数量: {len(data.get('generated_answers', []))}")

            metrics = data.get("metrics", {})

            # 计算平均分
            def avg(values):
                if not values:
                    return 0
                valid = [v for v in values if v is not None and v == v]  # 过滤None和NaN
                return sum(valid) / len(valid) if valid else 0

            print(f"\n[平均分数]")
            print(f"  - Faithfulness:       {avg(metrics.get('faithfulness', [])):.4f}")
            print(f"  - Context Precision:  {avg(metrics.get('context_precision', [])):.4f}")
            print(f"  - Context Recall:      {avg(metrics.get('context_recall', [])):.4f}")

            # 检查是否有details
            if "details" in data:
                print(f"\n[详细结果]")
                print(f"  - 已评估问题数: {len(data['details'])}")
                if len(data['details']) > 0:
                    print("\n  前3条结果预览:")
                    for i, detail in enumerate(data['details'][:3], 1):
                        print(f"\n  {i}. 问题: {detail.get('question', '')[:50]}...")
                        print(f"     Faithfulness: {detail.get('metrics', {}).get('faithfulness', 'N/A')}")
                        print(f"     Context Recall: {detail.get('metrics', {}).get('context_recall', 'N/A')}")

        except Exception as e:
            print(f"\n[ERROR] 读取JSON失败: {e}")

else:
    print("\n[INFO] eval_result.json 文件尚未生成")
    print("    评估可能还在进行中...")

# 2. 检查Python进程
print("\n" + "=" * 70)
print("Python 进程状态")
print("=" * 70)

try:
    import subprocess
    result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq python.exe', '/FO', 'TABLE'],
                          capture_output=True, text=True, timeout=5)
    print(result.stdout)
except Exception as e:
    print(f"检查进程失败: {e}")

# 3. 检查日志文件
print("\n" + "=" * 70)
print("日志文件")
print("=" * 70)

log_files = list(Path(".").glob("*.log"))
if log_files:
    for log_file in log_files:
        if "eval" in log_file.name.lower() or "ragas" in log_file.name.lower():
            size = log_file.stat().st_size
            print(f"  - {log_file.name}: {size} 字节")

            if size > 0:
                print(f"\n    最后100行:")
                try:
                    with open(log_file, "r", encoding="utf-8", errors="ignore") as f:
                        lines = f.readlines()
                        for line in lines[-100:]:
                            print(f"      {line.rstrip()}")
                except Exception as e:
                    print(f"      读取失败: {e}")
else:
    print("  未找到相关日志文件")

print("\n" + "=" * 70)
