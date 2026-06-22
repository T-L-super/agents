import os
import sys
import uvicorn

os.environ["PYTHONPATH"] = "d:\\code\\rag-demo-beiyou"
sys.path.insert(0, "d:\\code\\rag-demo-beiyou")

if __name__ == "__main__":
    try:
        uvicorn.run("app.main:app", host="0.0.0.0", port=8080, reload=True)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
