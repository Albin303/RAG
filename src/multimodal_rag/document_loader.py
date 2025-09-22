# -*- coding: utf-8 -*-
from __future__ import annotations
from typing import Iterable, List, Dict, Any
import json

from langchain.schema import Document

def _read_jsonl(path: str) -> Iterable[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)

def load_image_documents(images_jsonl_path: str) -> List[Document]:
    docs: List[Document] = []
    for rec in _read_jsonl(images_jsonl_path):
        captions = rec.get("captions", {})
        caption_primary = captions.get(rec.get("primary_language", ""), "") if captions else ""
        caption_en = captions.get("en", rec.get("raw_caption_en", ""))
        caption_ml = captions.get("ml", rec.get("raw_caption_ml", ""))

        # ENRICHED page_content (only change required)
        page_content = " ".join(filter(None, [
            caption_primary or caption_en or caption_ml or "",
            rec.get("scene", ""),
            " ".join(rec.get("mood_labels", [])),
            " ".join(rec.get("tags", [])),
            rec.get("time_of_day", ""),
            rec.get("color_palette", "")
        ])).strip()

        metadata = {
            "type": "image",
            "image_id": rec["image_id"],
            "image_path": rec["image_path"],
            "scene": rec.get("scene", ""),
            "mood_labels": rec.get("mood_labels", []),
            "tags": rec.get("tags", []),
            "people_count": rec.get("people_count", 0),
            "time_of_day": rec.get("time_of_day", ""),
            "color_palette": rec.get("color_palette", ""),
            "ocr_text": rec.get("ocr_text", ""),
            "languages_available": rec.get("languages_available", []),
            "primary_language": rec.get("primary_language", ""),
            "captions": captions,
        }
        docs.append(Document(page_content=page_content, metadata=metadata))
    return docs

def load_track_documents(tracks_jsonl_path: str) -> List[Document]:
    docs: List[Document] = []
    for rec in _read_jsonl(tracks_jsonl_path):
        text_blob = " ".join([
            rec.get("title", ""),
            " ".join(rec.get("artists", [])),
            " ".join(rec.get("genres", [])),
            " ".join(rec.get("moods", [])),
            " ".join(rec.get("contexts", [])),
        ]).strip()
        metadata = {
            "type": "track",
            "track_id": rec.get("track_id", ""),
            "title": rec.get("title", ""),
            "artists": rec.get("artists", []),
            "language": rec.get("language", ""),
            "genres": rec.get("genres", []),
            "moods": rec.get("moods", []),
            "energy": rec.get("energy", None),
            "valence": rec.get("valence", None),
            "danceability": rec.get("danceability", None),
            "tempo": rec.get("tempo", None),
            "acousticness": rec.get("acousticness", None),
            "instrumentalness": rec.get("instrumentalness", None),
            "contexts": rec.get("contexts", []),
            "era": rec.get("era", ""),
            "popularity": rec.get("popularity", None),
            "spotify_id": rec.get("spotify_id", ""),
            "youtube_id": rec.get("youtube_id", ""),
        }
        docs.append(Document(page_content=text_blob, metadata=metadata))
    return docs

def load_mapping_documents(mappings_jsonl_path: str) -> List[Document]:
    docs: List[Document] = []
    for rec in _read_jsonl(mappings_jsonl_path):
        # Compose a routing text to guide retrieval
        text_blob = " ".join([
            " ".join(rec.get("scenes", [])),
            " ".join(rec.get("moods", [])),
            " ".join(rec.get("preferred_genres", [])),
        ]).strip()
        metadata = {
            "type": "mapping",
            "key": rec.get("key", ""),
            "scenes": rec.get("scenes", []),
            "moods": rec.get("moods", []),
            "preferred_genres": rec.get("preferred_genres", []),
            "candidate_track_ids": rec.get("candidate_track_ids", []),
        }
        docs.append(Document(page_content=text_blob, metadata=metadata))
    return docs