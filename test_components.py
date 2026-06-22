import sys
import os
os.system('chcp 65001')  # Set UTF-8 code page
sys.path.insert(0, "d:\\code\\rag-demo-beiyou")

print("Step 1: Importing app...")
try:
    from app.main import app
    print("[OK] App imported successfully")
except Exception as e:
    print(f"[ERROR] Error importing app: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\nStep 2: Testing retriever initialization...")
try:
    from app.core.retriever import get_retriever
    retriever = get_retriever()
    print("[OK] Retriever initialized successfully")
except Exception as e:
    print(f"[ERROR] Error initializing retriever: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\nStep 3: Testing LLM initialization...")
try:
    from app.core.generator import get_llm
    llm = get_llm()
    print("[OK] LLM initialized successfully")
except Exception as e:
    print(f"[ERROR] Error initializing LLM: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\nAll components initialized successfully!")
