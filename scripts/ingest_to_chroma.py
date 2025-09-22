# -*- coding: utf-8 -*-
"""
ChromaDB Ingestion Script (Updated)

Purpose:
  Ingest image, track, and mapping metadata into persistent ChromaDB collections
  with explicit sentence-transformer embeddings for stronger semantic retrieval.

Pipeline:
  1. Load JSONL records (images / tracks / mappings).
  2. Build enriched page_content for images (already handled in document_loader patch).
  3. Generate text embeddings (all-MiniLM-L6-v2) for each document set.
  4. Clean / flatten metadata (lists -> comma strings, dicts -> JSON).
  5. Store into Chroma collections: images, tracks, mappings.
  6. Provide a quick sanity retrieval query.

Prereqs:
  - Ensure you patched `document_loader.py` with enriched page_content.
  - Install dependencies: `pip install sentence-transformers chromadb`
  - Directory layout:
        project_root/
          scripts/ingest_to_chroma.py
          src/multimodal_rag/core/document_loader.py
          data/...
  - Run from project root:
        python scripts/ingest_to_chroma.py
"""

import sys
import json
from pathlib import Path
from typing import List, Dict, Any

import chromadb
from sentence_transformers import SentenceTransformer

# -------------------------------------------------
# Path / Import Setup
# -------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
REPO_ROOT = CURRENT_FILE.parents[1]
SRC_DIR = REPO_ROOT / "src"

# Insert repo root & src so that package imports resolve
for p in (REPO_ROOT, SRC_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
        

# Import loaders (package style: ensure __init__.py files exist)
try:
    from src.multimodal_rag.document_loader import (
        load_image_documents,
        load_track_documents,
        load_mapping_documents
    )
except ModuleNotFoundError as e:
    print("❌ Failed to import document loaders. Ensure package structure & __init__.py files exist.")
    raise e

# -------------------------------------------------
# Configuration
# -------------------------------------------------
DATA_DIR = REPO_ROOT / "data"
IMAGES_JSONL = DATA_DIR / "processed" / "documents" / "images.synthetic.jsonl"
TRACKS_JSONL = DATA_DIR / "raw" / "music_data" / "tracks.synthetic.jsonl"
MAPPINGS_JSONL = DATA_DIR / "processed" / "documents" / "mappings.synthetic.jsonl"
CHROMA_PATH = DATA_DIR / "processed" / "embeddings" / "chromadb"

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"   # Already in requirements
BATCH_SIZE = 64


# -------------------------------------------------
# Metadata Cleaning
# -------------------------------------------------
def clean_metadata(metadata: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert metadata values to Chroma-compatible primitives.
    - Lists -> comma-separated string
    - Dicts -> JSON string
    - Everything else to str if not primitive
    Also flattens primary caption into 'caption' key for easier direct retrieval.
    """
    cleaned: Dict[str, Any] = {}
    for k, v in metadata.items():
        if v is None:
            cleaned[k] = None
        elif isinstance(v, (str, int, float, bool)):
            cleaned[k] = v
        elif isinstance(v, list):
            cleaned[k] = ", ".join(str(x) for x in v)
        elif isinstance(v, dict):
            cleaned[k] = json.dumps(v, ensure_ascii=False)
        else:
            cleaned[k] = str(v)

    # Flatten primary caption if captions dict present
    try:
        if "captions" in metadata and "primary_language" in metadata:
            caps = metadata["captions"]
            if isinstance(caps, dict):
                prim = metadata.get("primary_language")
                if prim and prim in caps:
                    cleaned.setdefault("caption", caps[prim])
    except Exception:
        pass

    return cleaned


# -------------------------------------------------
# Batch Adder
# -------------------------------------------------
def add_in_batches(collection, ids: List[str], docs: List[str], metas: List[Dict[str, Any]],
                   embs: List[List[float]], batch_size: int, label: str):
    total = len(ids)
    for i in range(0, total, batch_size):
        sl = slice(i, i + batch_size)
        collection.add(
            ids=ids[sl],
            documents=docs[sl],
            metadatas=metas[sl],
            embeddings=embs[sl]
        )
        print(f"  ✅ Added {label} batch {i // batch_size + 1} ({len(ids[sl])} items)")


# -------------------------------------------------
# Main Ingestion
# -------------------------------------------------
def main():
    print("🚀 Starting ingestion with explicit embeddings")

    # Validate input files
    for f in (IMAGES_JSONL, TRACKS_JSONL, MAPPINGS_JSONL):
        if not f.exists():
            print(f"⚠️ Missing expected file: {f}")

    # Prepare Chroma path
    CHROMA_PATH.mkdir(parents=True, exist_ok=True)
    print(f"📁 Chroma path: {CHROMA_PATH}")

    # Load documents
    print("📖 Loading JSONL documents...")
    images = load_image_documents(str(IMAGES_JSONL)) if IMAGES_JSONL.exists() else []
    tracks = load_track_documents(str(TRACKS_JSONL)) if TRACKS_JSONL.exists() else []
    mappings = load_mapping_documents(str(MAPPINGS_JSONL)) if MAPPINGS_JSONL.exists() else []

    print(f"📊 Loaded counts -> images: {len(images)} | tracks: {len(tracks)} | mappings: {len(mappings)}")

    # Initialize embedding model
    print(f"🧠 Loading embedding model: {EMBED_MODEL_NAME}")
    model = SentenceTransformer(EMBED_MODEL_NAME)

    # Initialize Chroma client
    client = chromadb.PersistentClient(path=str(CHROMA_PATH))

    # Clear any existing collections
    existing = client.list_collections()
    if existing:
        print("🗑️ Clearing old collections:", [c.name for c in existing])
        for c in existing:
            client.delete_collection(c.name)

    col_images = client.get_or_create_collection("images")
    col_tracks = client.get_or_create_collection("tracks")
    col_mappings = client.get_or_create_collection("mappings")

    # ----- Ingest Images -----
    if images:
        print("📸 Embedding & ingesting images...")
        img_docs = [d.page_content for d in images]
        img_embs = model.encode(img_docs, normalize_embeddings=True).tolist()
        img_meta = [clean_metadata(d.metadata) for d in images]
        img_ids = [f"img_{i:06d}" for i in range(len(images))]
        add_in_batches(col_images, img_ids, img_docs, img_meta, img_embs, BATCH_SIZE, "image")
        print("✅ Images stored:", col_images.count())
    else:
        print("⚠️ No image documents to ingest.")

    # ----- Ingest Tracks -----
    if tracks:
        print("🎵 Embedding & ingesting tracks...")
        trk_docs = [d.page_content for d in tracks]
        trk_embs = model.encode(trk_docs, normalize_embeddings=True).tolist()
        trk_meta = [clean_metadata(d.metadata) for d in tracks]
        trk_ids = [f"trk_{i:06d}" for i in range(len(tracks))]
        add_in_batches(col_tracks, trk_ids, trk_docs, trk_meta, trk_embs, BATCH_SIZE, "track")
        print("✅ Tracks stored:", col_tracks.count())
    else:
        print("⚠️ No track documents to ingest.")

    # ----- Ingest Mappings (low volume; one shot) -----
    if mappings:
        print("🔗 Embedding & ingesting mappings...")
        map_docs = [d.page_content for d in mappings]
        map_embs = model.encode(map_docs, normalize_embeddings=True).tolist()
        map_meta = [clean_metadata(d.metadata) for d in mappings]
        map_ids = [f"map_{i:06d}" for i in range(len(mappings))]
        col_mappings.add(ids=map_ids, documents=map_docs, metadatas=map_meta, embeddings=map_embs)
        print("✅ Mappings stored:", col_mappings.count())
    else:
        print("⚠️ No mapping documents to ingest.")

    # ----- Sanity Queries -----
    try:
        if col_images.count():
            q_img = col_images.query(query_texts=["festival happy evening family"], n_results=2)
            print("🧪 Sample image docs:", q_img.get("documents", [[]])[0])
        if col_tracks.count():
            q_trk = col_tracks.query(query_texts=["festive energetic"], n_results=2)
            print("🧪 Sample track docs:", q_trk.get("documents", [[]])[0])
    except Exception as e:
        print("⚠️ Sanity query failed:", e)

    total_docs = col_images.count() + col_tracks.count() + col_mappings.count()
    print(f"🎉 Ingestion complete. Total stored documents: {total_docs}")


if __name__ == "__main__":
    main()