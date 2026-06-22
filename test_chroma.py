import os
from pathlib import Path

print("测试ChromaDB连接...")

# 设置环境变量，确保使用相对路径
os.environ["CHROMA_PATH"] = "./data/chroma_db"

try:
    import chromadb
    print(f"ChromaDB版本: {chromadb.__version__}")

    # 尝试连接
    client = chromadb.PersistentClient(path="./data/chroma_db")
    print("[OK] ChromaDB客户端创建成功")

    # 尝试获取集合
    collection = client.get_collection("shenxuebang_docs")
    print(f"[OK] 获取集合成功")
    print(f"    集合名称: {collection.name}")
    print(f"    集合中的文档数: {collection.count()}")

except Exception as e:
    print(f"[ERROR] {e}")
    import traceback
    traceback.print_exc()

print("\n测试完成")
