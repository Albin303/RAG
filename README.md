# Multimodal RAG: Dataset & Retrieval Pipeline

## Overview

This project implements a Retrieval-Augmented Generation (RAG) system for cultural image-to-music and caption recommendations. It uses a synthetic, locale-aware dataset and integrates ChromaDB for semantic search, Sentence-Transformers for embeddings, and Groq LLMs for advanced captioning and explanations.

---

## Features

- **Image Upload or Caption Input:** Users can upload a photo or enter a caption.
- **Semantic Embedding:** Captions and metadata are embedded using `all-MiniLM-L6-v2`.
- **ChromaDB Collections:** Images, tracks, and mappings are stored for fast retrieval.
- **Groq LLM Integration:** Generates enhanced captions and music explanations (Malayalam/English).
- **Configurable Language & Model:** Choose preferred language and Groq model in the UI.
- **No Manual API Key Entry:** Groq API key is hardcoded or loaded from `.env` for seamless initialization.

---

## Dataset Structure

- **Images:**  
  `data/processed/documents/images.synthetic.jsonl`  
  Fields: `caption_en`, `caption_ml`, `tags`, `scene`, `mood_labels`, `people_count`, `time_of_day`, `color_palette`, `ocr_text`, etc.

- **Tracks:**  
  `data/raw/music_data/tracks.synthetic.jsonl`  
  Fields: `title`, `artists`, `language`, `genres`, `moods`, `energy`, `valence`, `danceability`, `tempo`, `popularity`, `contexts`, `ids`

- **Mappings:**  
  `data/processed/documents/mappings.synthetic.jsonl`  
  Scene/mood-to-genre and track routing.

- **Schemas:**  
  JSON schemas for validation in `data/schemas/`

---

## Directory Layout

```
RAGGY/
├── config/
├── data/
│   ├── processed/
│   │   └── documents/
│   │       ├── images.synthetic.jsonl
│   │       ├── mappings.synthetic.jsonl
│   │       └── users.synthetic.jsonl (optional)
│   ├── raw/
│   │   └── music_data/
│   │       ├── tracks.synthetic.jsonl
│   │       └── tracks.sample.json
│   └── schemas/
│       ├── images.schema.json
│       ├── mappings.schemas.json
│       └── tracks.schema.json
├── scripts/
│   ├── ingest_to_chroma.py
│   └── generate_synthetic_data.py
├── src/
│   └── multimodal_rag/
│       ├── core/
│       │   └── document_loader.py
│       └── image_processor.py
├── app.py
├── main_rag.py
└── README.md
```

---

## Quickstart

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

pip install -r requirements.txt

# Generate synthetic data
python scripts/generate_synthetic_data.py

# Ingest data into ChromaDB
python scripts/ingest_to_chroma.py

# Run the Streamlit app
streamlit run app.py
```

---

## Usage

- **Streamlit UI:**  
  - Upload an image or enter a caption.
  - Select language and Groq model.
  - Click "Generate Caption & Music" for recommendations.

- **CLI:**  
  ```bash
  python main_rag.py --caption "A family at Onam festival" --lang ml
  python main_rag.py --image-id IMG_12345 --lang en
  ```

---

## Configuration

- **Groq API Key:**  
  - Set in `.env` as `GROQ_API_KEY=your_key_here`  
  - Or hardcode in `main_rag.py` for local use.

- **ChromaDB Path:**  
  - Default: `data/processed/embeddings/chromadb`

- **Dataset Path:**  
  - Images: `data/processed/documents/images.synthetic.jsonl`
  - Tracks: `data/raw/music_data/tracks.synthetic.jsonl`
  - Mappings: `data/processed/documents/mappings.synthetic.jsonl`

---

## Advanced

- **Embeddings:**  
  Uses `sentence-transformers` (`all-MiniLM-L6-v2`) for semantic search.

- **LLM Generation:**  
  Uses Groq models (e.g., `llama3-8b-8192`, `llama3-70b-8192`, `mixtral-8x7b-32768`) for caption and explanation generation.

- **Extensible:**  
  Add more languages, genres, or templates via config and schema files.

---

## Next Steps

- Add reranking for music tracks (semantic + numeric features).
- Expand caption templates and cultural entities.
- Integrate user preferences for personalized recommendations.

---

## Credits

- Synthetic data generator, schemas, and templates by project authors.
- Powered by ChromaDB, Sentence-Transformers, and Groq LLMs.