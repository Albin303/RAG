# -*- coding: utf-8 -*-
"""
Multilingual Music & Caption RAG backend with embedded Groq API key management
"""

from dotenv import load_dotenv  # Import dotenv to load .env variables
load_dotenv()                   # Load environment variables from .env file

import os
import json
import numpy as np
import chromadb
from sentence_transformers import SentenceTransformer
import groq
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CHROMA_PATH = "./data/processed/embeddings/chromadb"
DATASET_JSON = "./data/processed/dataset.jsonl"

# Load Groq API key from environment variable
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    a = np.array(a)
    b = np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

def normalize_list_of_strs(val: Any) -> List[str]:
    if isinstance(val, list):
        return [str(x) for x in val]
    elif isinstance(val, str):
        return [x.strip() for x in val.split(",") if x.strip()]
    else:
        return []

class GroqPolisher:
    def __init__(self, model="llama3-8b-8192"):
        self.api_key = GROQ_API_KEY
        if not self.api_key:
            raise RuntimeError("Missing Groq API key. Set GROQ_API_KEY in your environment or .env file.")
        self.model = model
        self.client = groq.Groq(api_key=self.api_key)
        try:
            models = self.client.models.list()
            available_models = [m.id for m in models.data]
            if self.model not in available_models:
                logger.warning(f"Model {self.model} not found. Available: {available_models[:3]}")
                if available_models:
                    self.model = available_models[0]
                    logger.info(f"Using fallback model: {self.model}")
        except Exception as e:
            raise RuntimeError(f"Failed to connect to Groq API: {e}")

    def chat_completion(self, messages, max_tokens, temperature):
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Groq API call failed: {e}")
            return "Unable to generate enhanced content at this time."

    def refine_caption(self, base_caption: str, candidates: List[Dict[str, Any]], scenes: List[str], moods: List[str], target_lang: str, target_lang_name: str) -> str:
        candidate_str = "\n".join([f"[{c['lang']}] {c['text']}" for c in candidates[:8]]) or "None"
        prompt = f"""
You are an expert cultural photo caption stylist fluent in {target_lang_name}.
Scenes: {scenes}
Moods: {moods}
Base Caption: {base_caption}
Candidate Captions:
{candidate_str}
Please compose ONE vivid, authentic caption (18-28 words), with at most one culturally appropriate emoji.
Return only the caption.
"""
        caption = self.chat_completion([{"role": "user", "content": prompt}], max_tokens=130, temperature=0.6)
        if "Unable to generate" in caption:
            return base_caption
        word_count = len(caption.split())
        if word_count < 14 or word_count > 32:
            fix_prompt = f"Refine to a single sentence with 18-28 words:\n{caption}\nReturn only the refinement."
            refined = self.chat_completion([{"role": "user", "content": fix_prompt}], max_tokens=110, temperature=0.4)
            if "Unable to generate" not in refined and 16 <= len(refined.split()) <= 30:
                return refined.strip()
        return caption.strip()

    def explain_music(self, caption: str, scenes: List[str], moods: List[str], tracks: List[Dict[str, Any]], target_lang: str, lang_dist: Dict[str, int]) -> str:
        tracks_summary = "; ".join([
            f"{t['title']} ({', '.join(normalize_list_of_strs(t.get('genres', []))[:2])}) [{' / '.join(normalize_list_of_strs(t.get('moods', []))[:2])}]"
            for t in tracks[:5]
        ]) or "None"
        prompt = f"""
Language: {target_lang}
Caption: {caption}
Scenes: {scenes}
Moods: {moods}
Tracks:
{tracks_summary}
Language distribution: {lang_dist}
Compose a 45-65 words cohesive paragraph explaining the music ambience and cultural fit.
Mention multilingual diversity if applicable.
Return only the paragraph.
"""
        explanation = self.chat_completion([{"role": "user", "content": prompt}], max_tokens=180, temperature=0.62)
        if "Unable to generate" in explanation:
            return f"The selected music complements the {', '.join(moods[:2])} mood and {', '.join(scenes[:2])} atmosphere of your image, creating a culturally resonant audio-visual experience."
        wc = len(explanation.split())
        if wc < 40 or wc > 80:
            adjust_prompt = f"Adjust to 45-65 words, same meaning:\n{explanation}"
            adjusted = self.chat_completion([{"role": "user", "content": adjust_prompt}], max_tokens=160, temperature=0.44)
            if "Unable to generate" not in adjusted and 42 <= len(adjusted.split()) <= 68:
                return adjusted.strip()
        return explanation.strip()

class MultilingualMusicRAG:
    LANGUAGES = {
        "en": "English",
        "ml": "Malayalam",
        "hi": "Hindi",
        "ta": "Tamil",
        "te": "Telugu",
        "kn": "Kannada",
        "bn": "Bengali",
        "sa": "Sanskrit"
    }

    def __init__(self, chroma_path=CHROMA_PATH, preferred_lang="en", groq_model="llama3-8b-8192", dataset_jsonl=None):
        self.preferred_lang = preferred_lang if preferred_lang in self.LANGUAGES else "en"
        try:
            self.groq_polisher = GroqPolisher(model=groq_model)
            logger.info(f"Initialized Groq with model: {self.groq_polisher.model}")
        except Exception as e:
            logger.error(f"Failed to initialize Groq: {e}")
            raise RuntimeError(f"Groq initialization failed: {e}")
        try:
            self.embedder = SentenceTransformer("all-MiniLM-L6-v2")
            logger.info("Sentence transformer initialized")
        except Exception as e:
            logger.error(f"Failed to initialize sentence transformer: {e}")
            raise RuntimeError(f"Sentence transformer initialization failed: {e}")
        try:
            os.makedirs(chroma_path, exist_ok=True)
            self.client = chromadb.PersistentClient(path=chroma_path)
            self.collections = {}
            for name in ["images", "tracks", "mappings"]:
                try:
                    self.collections[name] = self.client.get_collection(name)
                    logger.info(f"Loaded existing collection: {name}")
                except Exception:
                    self.collections[name] = self.client.create_collection(name)
                    logger.info(f"Created new collection: {name}")
            logger.info("ChromaDB initialized successfully")
        except Exception as e:
            logger.error(f"ChromaDB initialization failed: {e}")
            raise RuntimeError(f"ChromaDB initialization failed: {e}")
        self.index = {}
        if dataset_jsonl and Path(dataset_jsonl).exists():
            try:
                with open(dataset_jsonl, "r", encoding="utf8") as f:
                    for line_num, line in enumerate(f, 1):
                        try:
                            rec = json.loads(line)
                            img_id = rec.get("image_id")
                            if img_id:
                                self.index[img_id] = rec
                        except json.JSONDecodeError as e:
                            logger.warning(f"Invalid JSON on line {line_num}: {e}")
                logger.info(f"Loaded {len(self.index)} records from dataset")
            except Exception as e:
                logger.warning(f"Failed to load dataset: {e}")
        else:
            logger.warning(f"Dataset file not found: {dataset_jsonl}")

    def prepare_caption(self, image_id=None, caption=None):
        if caption:
            return dict(mode="direct_caption", image_id=None, base_caption=caption, metadata={})
        if not image_id:
            raise ValueError("Either caption or image_id must be provided")
        meta = self.index.get(image_id)
        if not meta and "images" in self.collections:
            try:
                query_result = self.collections["images"].query(query_texts=[image_id], n_results=1)
                docs = query_result.get("metadatas", [[]])[0]
                if docs:
                    meta = docs[0]
            except Exception:
                pass
        if not meta:
            raise ValueError(f"Image ID {image_id} not found")
        caps = meta.get("captions")
        if isinstance(caps, dict):
            lang = meta.get("primary_language", "en")
            caption = caps.get(lang) or caps.get("en") or ""
        elif isinstance(caps, str):
            caption = caps
        else:
            caption = meta.get("raw_caption", "a moment")
        return dict(mode="image_caption", image_id=image_id, base_caption=caption, metadata=meta)

    def run(self, image_id=None, caption=None, top_k: int = 5):
        """
        Full RAG pipeline:
        1. Prepare caption (from image_id or direct text)
        2. Refine caption via Groq
        3. Retrieve top tracks from ChromaDB
        4. Generate explanation
        """
        try:
            # Step 1: Prepare base caption
            base_info = self.prepare_caption(image_id=image_id, caption=caption)
            base_caption = base_info["base_caption"]
            meta = base_info.get("metadata", {})
            scenes = meta.get("scenes", [])
            moods = meta.get("moods", [])
            candidates = []
            if isinstance(meta.get("captions"), dict):
                candidates = [{"lang": k, "text": v} for k, v in meta["captions"].items()]

            # Step 2: Refine caption via Groq
            enhanced_caption = self.groq_polisher.refine_caption(
                base_caption=base_caption,
                candidates=candidates,
                scenes=scenes,
                moods=moods,
                target_lang=self.preferred_lang,
                target_lang_name=self.LANGUAGES[self.preferred_lang],
            )

            # Step 3: Retrieve music from ChromaDB
            query_embedding = self.embedder.encode(enhanced_caption).tolist()
            music_results = self.collections["tracks"].query(
                query_embeddings=[query_embedding],
                n_results=top_k,
            )

            retrieved_tracks = []
            if music_results and "documents" in music_results:
                for doc, meta in zip(
                    music_results.get("documents", [[]])[0],
                    music_results.get("metadatas", [[]])[0],
                ):
                    retrieved_tracks.append({
                        "title": doc,
                        "genres": normalize_list_of_strs(meta.get("genres", [])),
                        "moods": normalize_list_of_strs(meta.get("moods", [])),
                        "lang": meta.get("lang", "unknown")
                    })

            # Step 4: Explanation
            lang_dist = {}
            for t in retrieved_tracks:
                lang_dist[t["lang"]] = lang_dist.get(t["lang"], 0) + 1

            explanation = self.groq_polisher.explain_music(
                caption=enhanced_caption,
                scenes=scenes,
                moods=moods,
                tracks=retrieved_tracks,
                target_lang=self.preferred_lang,
                lang_dist=lang_dist,
            )

            # Step 5: Return structured JSON
            return {
                "basic_caption": base_caption,
                "enhanced_caption": enhanced_caption,
                "candidate_captions": candidates,
                "recommended_music": retrieved_tracks,
                "natural_explanation": explanation,
                "search_successful": bool(retrieved_tracks),
                "total_found": len(retrieved_tracks),
            }

        except Exception as e:
            logger.error(f"RAG pipeline failed: {e}")
            return {
                "basic_caption": caption or "",
                "enhanced_caption": caption or "",
                "candidate_captions": [],
                "recommended_music": [],
                "natural_explanation": f"Error occurred: {e}",
                "search_successful": False,
                "total_found": 0,
            }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run Multilingual Music RAG CLI")
    parser.add_argument("--caption", type=str, help="Caption text")
    parser.add_argument("--image-id", type=str, help="Image ID")
    parser.add_argument("--model", type=str, default="llama3-8b-8192", help="Groq model")
    parser.add_argument('--lang', type=str, default='en', help='Preferred language code')

    args = parser.parse_args()

    try:
        rag = MultilingualMusicRAG(
            preferred_lang=args.lang,
            chroma_path=CHROMA_PATH,
            groq_model=args.model,
            dataset_jsonl=DATASET_JSON
        )
        if args.caption:
            result = rag.run(caption=args.caption)
            print(json.dumps(result, indent=2))
        elif args.image_id:
            result = rag.run(image_id=args.image_id)
            print(json.dumps(result, indent=2))
        else:
            print("Please provide either --caption or --image-id")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
