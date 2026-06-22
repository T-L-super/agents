"""
重建 ChromaDB 索引脚本
"""
import sys
import os
import traceback
from pathlib import Path

log_file = Path("rebuild_log.txt")
def log(msg):
    print(msg)
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

log("Starting index rebuild...")

try:
    from app.config import get_settings
    log("Loaded config")
    
    settings = get_settings()
    log(f"Chroma path: {settings.chroma_path}")
    log(f"Chunk metadata: {settings.chunk_metadata_path}")
    
    import chromadb
    log("Initializing ChromaDB...")
    chroma_client = chromadb.PersistentClient(path=settings.chroma_path)
    
    # 删除现有集合
    try:
        chroma_client.delete_collection("bestieu_docs")
        log("Deleted existing collection")
    except Exception as e:
        log(f"No existing collection to delete: {e}")
    
    # 创建新集合
    collection = chroma_client.create_collection("bestieu_docs")
    log("Created new collection 'bestieu_docs'")
    
    # 读取 metadata
    import json
    with open(settings.chunk_metadata_path, "r", encoding="utf-8") as f:
        chunk_metadata = json.load(f)
    
    log(f"Found {len(chunk_metadata)} chunks in metadata")
    
    # 测试添加一个文档
    if chunk_metadata:
        first_id = list(chunk_metadata.keys())[0]
        first_meta = chunk_metadata[first_id]
        content = first_meta.get("metadata", {}).get("content", "")
        
        log(f"\nTesting with first chunk: {first_id}")
        log(f"Content length: {len(content)}")
        
        from app.core.embeddings import get_embedding_model
        log("Loading embedding model...")
        embedding_model = get_embedding_model()
        
        log("Generating embedding...")
        embedding = embedding_model.embed_query("test")
        log(f"Embedding dimension: {len(embedding)}")
        
        log("Adding test document to collection...")
        collection.add(
            documents=[content[:100]],
            embeddings=[embedding],
            metadatas=[{"chunk_id": first_id, "title": "test"}],
            ids=[first_id],
        )
        log("Successfully added test document!")
        
        log("\nVerifying...")
        results = collection.get(ids=[first_id])
        log(f"Retrieved {len(results['ids'])} documents")
        
        log("\n=== Index rebuild complete! ===")
    
except Exception as e:
    log(f"ERROR: {e}")
    traceback.print_exc()
    with open(log_file, "a", encoding="utf-8") as f:
        traceback.print_exc(file=f)
    sys.exit(1)
