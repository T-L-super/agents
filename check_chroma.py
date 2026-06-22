import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

print("Checking ChromaDB collections...")

from app.config import get_settings
settings = get_settings()

import chromadb
client = chromadb.PersistentClient(path=settings.chroma_path)

print("\nAvailable collections:")
collections = client.list_collections()
for col in collections:
    print(f"  - {col.name}")

if not collections:
    print("  (no collections found)")

print("\nChromaDB directory contents:")
import os
for root, dirs, files in os.walk(settings.chroma_path):
    level = root.replace(settings.chroma_path, '').count(os.sep)
    indent = ' ' * 2 * level
    print(f'{indent}{os.path.basename(root)}/')
    subindent = ' ' * 2 * (level + 1)
    for file in files:
        print(f'{subindent}{file}')
