import sys
sys.path.insert(0, '.')
import asyncio

print("Testing retriever initialization...")
try:
    from app.core.retriever import get_retriever
    print("Getting retriever...")
    retriever = get_retriever()
    print("Retriever initialized!")
    
    print("\nTesting retrieval...")
    results = asyncio.run(retriever.retrieve_async("你好", 3))
    print(f"Retrieved {len(results)} results")
    for i, r in enumerate(results):
        print(f"{i+1}. {r.title} ({r.source})")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
