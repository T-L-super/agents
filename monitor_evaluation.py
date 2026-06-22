"""
RAGAS 评估进度监控脚本

功能：
1. 实时监控评估进度
2. 显示已完成的评估数量
3. 每30秒检查一次结果文件
4. 评估完成后自动显示结果摘要
"""

import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime

def clear_screen():
    """清屏"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    """打印表头"""
    print("=" * 70)
    print("RAGAS 50条测试 - 进度监控")
    print("=" * 70)
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

def check_result_file():
    """检查结果文件"""
    result_file = Path("eval_result.json")

    if not result_file.exists():
        return None

    try:
        with open(result_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 检查是否有评估结果
        if "metrics" not in data:
            return None

        return data
    except Exception as e:
        print(f"读取结果文件时出错: {e}")
        return None

def get_progress_info():
    """获取进度信息"""
    result_file = Path("eval_result.json")

    if not result_file.exists():
        return {
            "status": "waiting",
            "total": 50,
            "completed": 0,
            "metrics": None
        }

    try:
        # 检查文件大小来判断是否有进展
        size = result_file.stat().st_size

        if size < 100:
            return {
                "status": "processing",
                "total": 50,
                "completed": 0,
                "metrics": None
            }

        with open(result_file, "r", encoding="utf-8") as f:
            content = f.read()

        if "metrics" in content and '"faithfulness"' in content:
            data = json.loads(content)

            if "details" in data:
                completed = len(data["details"])
                return {
                    "status": "completed" if completed == 50 else "processing",
                    "total": 50,
                    "completed": completed,
                    "metrics": data.get("metrics", {})
                }

        return {
            "status": "processing",
            "total": 50,
            "completed": 0,
            "metrics": None
        }

    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }

def print_progress(info):
    """打印进度信息"""
    clear_screen()
    print_header()

    if info["status"] == "waiting":
        print("\n[*] 等待评估开始...")
        print("\n请确保评估脚本正在运行中。")

    elif info["status"] == "processing":
        completed = info["completed"]
        total = info["total"]
        percentage = (completed / total) * 100 if total > 0 else 0

        print(f"\n[*] 评估进行中...")
        print(f"\n进度: {completed}/{total} ({percentage:.1f}%)")

        # 进度条
        bar_length = 50
        filled = int(bar_length * completed / total) if total > 0 else 0
        bar = '=' * filled + '-' * (bar_length - filled)
        print(f"\n[{bar}]")

        print(f"\n预计剩余时间: 约 {(total - completed) * 0.5:.0f} 分钟")
        print("\n正在评估，请稍候...")

    elif info["status"] == "completed":
        print("\n[OK] 评估完成！")
        print("\n" + "=" * 70)
        print("评估结果摘要")
        print("=" * 70)

        metrics = info.get("metrics", {})

        # 计算平均值
        def calc_avg(values):
            if not values:
                return 0
            valid = [v for v in values if v is not None and not (isinstance(v, float) and v != v)]  # 过滤NaN
            return sum(valid) / len(valid) if valid else 0

        faithfulness_scores = metrics.get("faithfulness", [])
        precision_scores = metrics.get("context_precision", [])
        recall_scores = metrics.get("context_recall", [])

        print(f"\n[评分]")
        print(f"  * Faithfulness（忠诚度）:      {calc_avg(faithfulness_scores):.4f}")
        print(f"  * Context Precision（精确度）: {calc_avg(precision_scores):.4f}")
        print(f"  * Context Recall（召回率）:    {calc_avg(recall_scores):.4f}")

        print(f"\n[统计]")
        print(f"  * 总测试数:     {len(faithfulness_scores)}")
        print(f"  * 有效Faithfulness: {len([x for x in faithfulness_scores if x and x == x])} 条")
        print(f"  * 有效Precision:     {len([x for x in precision_scores if x and x == x])} 条")
        print(f"  * 有效Recall:        {len([x for x in recall_scores if x and x == x])} 条")

        print("\n" + "=" * 70)
        print(f"结果文件: eval_result.json")
        print(f"完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70)

        return True  # 返回True表示完成

    elif info["status"] == "error":
        print(f"\n[ERROR] 出错: {info.get('error', '未知错误')}")

    return False

def main():
    """主函数"""
    print("\n开始监控 RAGAS 评估进度...")
    print("按 Ctrl+C 可随时停止监控")
    print()

    check_count = 0
    completed = False

    try:
        while not completed:
            info = get_progress_info()
            completed = print_progress(info)

            if not completed:
                time.sleep(10)  # 每10秒检查一次
                check_count += 1

                if check_count % 6 == 0:  # 每分钟显示一次提示
                    print(f"\n[信息] 继续监控中... ({check_count * 10}秒)")

    except KeyboardInterrupt:
        print("\n\n监控已停止。")
        print(f"已检查 {check_count} 次。")

        # 显示当前结果
        result_file = Path("eval_result.json")
        if result_file.exists():
            print("\n当前已有结果:")
            print(f"文件大小: {result_file.stat().st_size} 字节")

            if result_file.stat().st_size > 100:
                try:
                    with open(result_file, "r", encoding="utf-8") as f:
                        data = json.load(f)

                    if "metrics" in data:
                        print("\n部分结果:")
                        for metric, values in data["metrics"].items():
                            if isinstance(values, list):
                                valid = [v for v in values if v is not None and v == v]
                                if valid:
                                    print(f"  • {metric}: {sum(valid)/len(valid):.4f} (基于 {len(valid)}/{len(values)} 条)")
                except:
                    pass

if __name__ == "__main__":
    main()
