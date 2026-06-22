"""
简单的文件监控脚本
监控eval_result.json文件的生成和大小变化
"""

import os
import time
from pathlib import Path
from datetime import datetime

def monitor_result_file(timeout=300, check_interval=10):
    """
    监控结果文件

    Args:
        timeout: 超时时间（秒），默认300秒（5分钟）
        check_interval: 检查间隔（秒），默认10秒
    """
    result_file = Path("eval_result.json")
    last_size = 0
    start_time = time.time()

    print("开始监控 eval_result.json 文件...")
    print(f"监控超时时间: {timeout}秒")
    print(f"检查间隔: {check_interval}秒")
    print("-" * 60)

    while time.time() - start_time < timeout:
        if result_file.exists():
            current_size = result_file.stat().st_size

            if current_size != last_size:
                elapsed = time.time() - start_time
                print(f"[{elapsed:.0f}s] 文件已创建！大小: {current_size} 字节")

                # 检查文件内容
                try:
                    import json
                    with open(result_file, "r", encoding="utf-8") as f:
                        content = f.read(1000)
                        print(f"前1000字符:\n{content[:500]}...")

                    # 尝试解析JSON
                    f.seek(0)
                    data = json.load(f)

                    if "metrics" in data:
                        print("\n发现评估结果！")
                        metrics = data.get("metrics", {})
                        print(f"  - Faithfulness: {len(metrics.get('faithfulness', []))} 条记录")
                        print(f"  - Context Precision: {len(metrics.get('context_precision', []))} 条记录")
                        print(f"  - Context Recall: {len(metrics.get('context_recall', []))} 条记录")

                        # 计算平均值
                        def avg(values):
                            valid = [v for v in values if v is not None]
                            return sum(valid) / len(valid) if valid else 0

                        print("\n平均分数:")
                        print(f"  - Faithfulness: {avg(metrics.get('faithfulness', [])):.4f}")
                        print(f"  - Context Precision: {avg(metrics.get('context_precision', [])):.4f}")
                        print(f"  - Context Recall: {avg(metrics.get('context_recall', [])):.4f}")

                        print("\n" + "=" * 60)
                        print("评估完成！")
                        print("=" * 60)
                        return True

                except Exception as e:
                    print(f"读取文件出错: {e}")

                last_size = current_size
            elif current_size > 0:
                elapsed = time.time() - start_time
                print(f"[{elapsed:.0f}s] 文件大小: {current_size} 字节 (评估进行中...)")

        else:
            elapsed = time.time() - start_time
            if int(elapsed) % 30 == 0:  # 每30秒显示一次
                print(f"[{elapsed:.0f}s] 等待文件创建...")

        time.sleep(check_interval)

    print("\n监控超时！")
    print(f"已等待 {timeout} 秒，文件仍未生成或评估未完成。")

    # 显示当前进程状态
    print("\n当前Python进程:")
    try:
        import subprocess
        result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq python.exe'],
                              capture_output=True, text=True)
        print(result.stdout)
    except:
        pass

    return False

if __name__ == "__main__":
    # 监控5分钟，每10秒检查一次
    success = monitor_result_file(timeout=300, check_interval=10)

    if not success:
        print("\n提示: 评估可能需要更长时间，您可以:")
        print("  1. 等待更长时间后重新运行此脚本")
        print("  2. 检查Python进程是否仍在运行: tasklist /FI \"IMAGENAME eq python.exe\"")
        print("  3. 直接查看日志输出")
