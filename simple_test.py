import sys
print("Python版本:", sys.version)
print("开始测试...")

try:
    import ragas
    print("RAGAS版本:", ragas.__version__)
    print("RAGAS导入成功")
except Exception as e:
    print("RAGAS导入失败:", e)

try:
    from ragas import evaluate
    print("evaluate函数导入成功")
except Exception as e:
    print("evaluate导入失败:", e)

try:
    from ragas.metrics import faithfulness
    print("faithfulness导入成功")
except Exception as e:
    print("faithfulness导入失败:", e)
    import traceback
    traceback.print_exc()
