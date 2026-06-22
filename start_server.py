"""申学邦 RAG 服务启动脚本"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8180,
        log_level="info",
    )
