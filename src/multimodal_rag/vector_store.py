# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import chromadb
from typing import List, Dict, Any, Optional
from chromadb.config import Settings

class ChromaStore:
    def __init__(self, path: Optional[str] = None):
        db_path = path or os.environ.get("CHROMA_DB_PATH", "./data/processed/embeddings/chroma_db")
        os.makedirs(db_path, exist_ok=True)
        self.client = chromadb.PersistentClient(path=db_path, settings=Settings(anonymized_telemetry=False))
        self._collections: Dict[str, Any] = {}

    def get_or_create(self, name: str, metadata: Optional[Dict[str, Any]] = None):
        if name not in self._collections:
            self._collections[name] = self.client.get_or_create_collection(name=name, metadata=metadata or {})
        return self._collections[name]

    def add(
        self,
        collection: str,
        ids: List[str],
        embeddings: List[List[float]] | None,
        documents: List[str] | None,
        metadatas: List[Dict[str, Any]] | None,
    ):
        coll = self.get_or_create(collection)
        coll.add(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)

    def query_by_embedding(self, collection: str, query_embeddings: List[List[float]], n_results: int = 5):
        coll = self.get_or_create(collection)
        return coll.query(query_embeddings=query_embeddings, n_results=n_results)

    def query_by_text(self, collection: str, query_texts: List[str], n_results: int = 5):
        coll = self.get_or_create(collection)
        return coll.query(query_texts=query_texts, n_results=n_results)