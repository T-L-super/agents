import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

print("Testing data access...")

# Test 1: Check .env file
print("\n1. Testing .env configuration:")
from app.config import get_settings
settings = get_settings()
print(f"   CHROMA_PATH: {settings.chroma_path}")
print(f"   DATA_DIR: {settings.data_dir}")
print(f"   BM25_PATH: {settings.bm25_path}")
print(f"   CHUNK_METADATA_PATH: {settings.chunk_metadata_path}")

# Test 2: Check if files exist
print("\n2. Checking if data files exist:")
from pathlib import Path
files_to_check = [
    settings.chroma_path,
    settings.bm25_path,
    settings.chunk_metadata_path,
    settings.enriched_dir
]

for file_path in files_to_check:
    p = Path(file_path)
    if p.exists():
        print(f"   [OK] {file_path}")
    else:
        print(f"   [MISSING] {file_path}")

# Test 3: Try to load BM25 index
print("\n3. Testing BM25 index loading:")
try:
    import pickle
    with open(settings.bm25_path, "rb") as f:
        bm25_data = pickle.load(f)
    print(f"   [OK] BM25 loaded: {len(bm25_data['chunk_ids'])} chunks")
except Exception as e:
    print(f"   [ERROR] Failed to load BM25: {e}")

# Test 4: Try to load chunk metadata
print("\n4. Testing chunk metadata loading:")
try:
    import json
    with open(settings.chunk_metadata_path, "r", encoding="utf-8") as f:
        chunk_metadata = json.load(f)
    print(f"   [OK] Chunk metadata loaded: {len(chunk_metadata)} chunks")
except Exception as e:
    print(f"   [ERROR] Failed to load chunk metadata: {e}")

print("\n5. Testing ChromaDB connection:")
try:
    import chromadb
    client = chromadb.PersistentClient(path=settings.chroma_path)
    collection = client.get_collection("shenxuebang_docs")
    count = collection.count()
    print(f"   [OK] ChromaDB connected: {count} documents in collection")
except Exception as e:
    print(f"   [ERROR] Failed to connect to ChromaDB: {e}")

print("\n" + "="*60)
print("All tests completed!")
print("="*60)
