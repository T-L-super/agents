import ragas
print(f"RAGAS当前版本: {ragas.__version__}")

# 检查RAGAS 0.2版本的特征
print("\n检查0.2版本API...")

# 尝试导入0.2版本的API
try:
    from ragas.metrics import faithfulness, context_precision, context_recall
    print("[OK] 0.2版本metrics API正常")

    # 检查是否有evaluate函数
    from ragas import evaluate
    print("[OK] evaluate函数正常")

    # 检查LangchainLLMWrapper
    from ragas.llms import LangchainLLMWrapper
    print("[OK] LangchainLLMWrapper正常")

except Exception as e:
    print(f"[ERROR] {e}")

print("\n准备测试Faithfulness...")
