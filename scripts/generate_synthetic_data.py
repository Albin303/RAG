# -*- coding: utf-8 -*-
import argparse, json, random
from pathlib import Path
import yaml
from faker import Faker
import numpy as np
from tqdm import trange
from slugify import slugify

from src.synth.taxonomies import (
    SCENES, TIME_OF_DAY, COLOR_PALETTES, MOODS, TAGS_COMMON,
    LANGUAGES, DEFAULT_LANGUAGE_WEIGHTS
)
from src.synth.caption_templates import (
    build_caption, maybe_add_locale_bits_general
)

# Optional embedding (text) — if available
try:
    from sentence_transformers import SentenceTransformer
    _EMB_MODEL = SentenceTransformer("all-MiniLM-L6-v2")
except Exception:
    _EMB_MODEL = None

def ensure_dirs(out_dir: Path):
    (out_dir / "raw" / "images").mkdir(parents=True, exist_ok=True)
    (out_dir / "raw" / "music_data").mkdir(parents=True, exist_ok=True)
    (out_dir / "processed" / "documents").mkdir(parents=True, exist_ok=True)

def pick2(xs):
    a = random.choice(xs)
    b_choices = [x for x in xs if x != a]
    b = random.choice(b_choices) if b_choices else a
    return a, b

def _weighted_choice(weight_map):
    # weight_map: {lang: weight}
    items = list(weight_map.items())
    langs, weights = zip(*items)
    total = sum(weights)
    if total <= 0:
        langs, weights = zip(*DEFAULT_LANGUAGE_WEIGHTS.items())
        total = sum(weights)
    r = random.uniform(0, total)
    upto = 0.0
    for lang, w in zip(langs, weights):
        upto += w
        if upto >= r:
            return lang
    return langs[-1]

def _sample_languages(weight_map, k=2, must_include=None):
    # Return up to k distinct languages according to weights
    pool = dict(weight_map)
    out = []
    if must_include:
        out.append(must_include)
        pool.pop(must_include, None)
        k = max(0, k-1)
    if not pool or k == 0:
        return out
    # Normalize remaining
    total = sum(pool.values())
    if total <= 0:
        pool = dict(DEFAULT_LANGUAGE_WEIGHTS)
        total = sum(pool.values())
        if must_include:
            pool.pop(must_include, None)
    langs = list(pool.keys())
    weights = [pool[l]/total for l in langs]
    while k > 0 and langs:
        choice = random.choices(langs, weights=weights, k=1)[0]
        idx = langs.index(choice)
        out.append(choice)
        # remove chosen
        langs.pop(idx); weights.pop(idx)
        # renormalize
        s = sum(weights) or 1.0
        weights = [w/s for w in weights]
        k -= 1
    return out

def gen_image_record(idx, language_weights):
    scene = random.choice(SCENES)
    mood = random.choice(MOODS)
    tod = random.choice(TIME_OF_DAY)
    palette = random.choice(COLOR_PALETTES)
    people = random.randint(0, 8)
    tag1, tag2 = pick2(TAGS_COMMON)
    ocr = random.choice(["Happy Birthday","Onam 2024","Class of 2025","Best Wishes",""]) if random.random()<0.25 else ""

    # Choose primary language by weights (fallback to English)
    primary_lang = _weighted_choice(language_weights)

    # Also include 1–3 additional languages (if available)
    add_count = random.randint(1, min(3, max(0, len(language_weights)-1)))
    languages_available = [primary_lang] + _sample_languages(language_weights, k=add_count, must_include=None)
    # Deduplicate while preserving order
    seen = set()
    languages_available = [x for x in languages_available if not (x in seen or seen.add(x))]

    # Build captions per language
    captions = {}
    for lang in languages_available:
        cap = build_caption(
            lang=lang,
            scene=scene,
            time_of_day=tod,
            palette=palette,
            mood=mood,
            people=people,
            tag1=tag1, tag2=tag2
        )
        cap = maybe_add_locale_bits_general(cap, lang)
        captions[lang] = cap

    # Pick a safe filename base (prefer English caption if present)
    filename_caption = captions.get("en", captions.get(primary_lang, "photo"))
    image_path = f"data/raw/images/{scene}/{slugify(filename_caption)[:40]}_{idx}.jpg"

    # Backward-compatibility fields for old consumers
    raw_caption_en = captions.get("en")
    raw_caption_ml = captions.get("ml")

    base = {
        "image_id": f"img_{idx:05d}",
        "image_path": image_path,
        "scene": scene,
        "mood_labels": [mood],
        "tags": [tag1, tag2],
        "people_count": people,
        "time_of_day": tod,
        "color_palette": palette,
        "ocr_text": ocr,
        "languages_available": list(captions.keys()),
        "primary_language": primary_lang,
        "captions": captions
    }
    if raw_caption_en is not None:
        base["raw_caption_en"] = raw_caption_en
    if raw_caption_ml is not None:
        base["raw_caption_ml"] = raw_caption_ml
    return base

ARTISTS = [
    "A R Rahman","Benny Dayal","Shreya Ghoshal","Anirudh","Arjit Singh","Vidyasagar","KS Harisankar","Vineeth Sreenivasan",
    "Sid Sriram","Neha Kakkar","Darshan Raval","Anne-Marie","Ed Sheeran","Dua Lipa","Coldplay","Imagine Dragons"
]
TITLES_LEFT = ["Sunset","Ocean","City","Festival","Memory","Love","Neon","Rainy","Golden","Midnight","Morning","Cherry","Moon","River","Forest","Sky"]
TITLES_RIGHT = ["Lover","Drive","Dreams","Lights","Story","Rhythm","Waves","Dance","Smiles","Whispers","Beats","Vibes","Fields","Echoes","Hues"]

def rand_track_title():
    return f"{random.choice(TITLES_LEFT)} {random.choice(TITLES_RIGHT)}"

def gen_track(track_idx, music_cfg):
    lang = random.choice(music_cfg["languages"])
    genres = random.sample(music_cfg["genre_pool"], k=random.randint(1,3))
    moods = random.sample(music_cfg["mood_pool"], k=random.randint(1,2))
    contexts = random.sample(music_cfg["context_pool"], k=random.randint(1,3))
    energy = round(random.uniform(0.2, 0.95), 2)
    valence = round(random.uniform(0.2, 0.95), 2)
    dance = round(random.uniform(0.1, 0.95), 2)
    tempo = random.randint(60, 160)
    popularity = random.randint(10, 95)
    artists = random.sample(ARTISTS, k=random.randint(1,2))
    title = rand_track_title()

    return {
        "track_id": f"trk_{track_idx:05d}",
        "title": title,
        "artists": artists,
        "language": lang,
        "genres": genres,
        "moods": moods,
        "energy": energy,
        "valence": valence,
        "danceability": dance,
        "tempo": tempo,
        "acousticness": round(random.uniform(0,1),2),
        "instrumentalness": round(random.uniform(0,1),2),
        "contexts": contexts,
        "era": random.choice(["2000s","2010s","2020s"]),
        "popularity": popularity,
        "spotify_id": f"sp_{track_idx:05d}",
        "youtube_id": f"yt_{track_idx:05d}",
        "audio_preview_url": ""
    }

def gen_mapping(map_idx, scenes, mood_pool, genre_pool, track_ids):
    scene = random.choice(scenes)
    moods = random.sample(mood_pool, k=random.randint(1,2))
    pref_genres = random.sample(genre_pool, k=random.randint(2,3))
    cands = random.sample(track_ids, k=min(20, len(track_ids)))
    key = f"{scene}_{'_'.join(sorted(moods))}"
    return {
        "key": key,
        "scenes": [scene],
        "moods": moods,
        "preferred_genres": pref_genres,
        "candidate_track_ids": cands
    }

def embed_texts(texts):
    if _EMB_MODEL is None:
        return None
    return _EMB_MODEL.encode(texts, show_progress_bar=False, normalize_embeddings=True).tolist()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/synthetic.yaml")
    parser.add_argument("--images", type=int)
    parser.add_argument("--tracks", type=int)
    parser.add_argument("--mappings", type=int)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--outdir", default="data")
    args = parser.parse_args()

    cfg = yaml.safe_load(open(args.config))

    # Backward-compatibility: allow old 'lang_distribution' with only en/ml
    language_weights = cfg.get("language_distribution") or cfg.get("lang_distribution") or DEFAULT_LANGUAGE_WEIGHTS
    # Validate only supported langs; normalize weights
    language_weights = {k: float(v) for k, v in language_weights.items() if k in LANGUAGES}
    total_w = sum(language_weights.values())
    if total_w <= 0:
        language_weights = dict(DEFAULT_LANGUAGE_WEIGHTS)

    if args.images is not None:
        cfg["sizes"]["images"] = args.images
    if args.tracks is not None:
        cfg["sizes"]["tracks"] = args.tracks
    if args.mappings is not None:
        cfg["sizes"]["mappings"] = args.mappings
    if args.seed is not None:
        cfg["random_seed"] = args.seed

    random.seed(cfg["random_seed"]); np.random.seed(cfg["random_seed"])
    Faker.seed(cfg["random_seed"]); fake = Faker()

    out_dir = Path(args.outdir)
    ensure_dirs(out_dir)

    # Generate images (metadata)
    img_path = out_dir / "processed" / "documents" / "images.synthetic.jsonl"
    with open(img_path, "w", encoding="utf-8") as f:
        for i in trange(cfg["sizes"]["images"], desc="Images"):
            rec = gen_image_record(i, language_weights)
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # Generate tracks
    trk_path = out_dir / "raw" / "music_data" / "tracks.synthetic.jsonl"
    tracks = []
    with open(trk_path, "w", encoding="utf-8") as f:
        for i in trange(cfg["sizes"]["tracks"], desc="Tracks"):
            rec = gen_track(i, cfg["music"])
            tracks.append(rec)
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # Generate mappings
    map_path = out_dir / "processed" / "documents" / "mappings.synthetic.jsonl"
    track_ids = [t["track_id"] for t in tracks]
    with open(map_path, "w", encoding="utf-8") as f:
        for i in trange(cfg["sizes"]["mappings"], desc="Mappings"):
            rec = gen_mapping(i, SCENES, MOODS, cfg["music"]["genre_pool"], track_ids)
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # Optional: quick text embeddings (captions + track text blob)
    captions = []
    with open(img_path, "r", encoding="utf-8") as f:
        for line in f:
            j = json.loads(line)
            # Prefer primary language caption if present, else English, else any one
            primary = j.get("primary_language")
            if primary and "captions" in j and primary in j["captions"]:
                captions.append(j["captions"][primary])
            elif "captions" in j and "en" in j["captions"]:
                captions.append(j["captions"]["en"])
            else:
                # fallback: old fields or first available
                captions.append(j.get("raw_caption_en") or j.get("raw_caption_ml") or "")

    track_texts = [
        f'{t["title"]} {" ".join(t["artists"])} {" ".join(t["genres"])} '
        f'{" ".join(t["moods"])} {" ".join(t["contexts"])}'
        for t in tracks
    ]

    cap_emb = embed_texts(captions)
    trk_emb = embed_texts(track_texts)

    if cap_emb is not None:
        np.save(out_dir / "processed" / "documents" / "images.caption_embeddings.npy", np.array(cap_emb, dtype=np.float32))
    if trk_emb is not None:
        np.save(out_dir / "processed" / "documents" / "tracks.text_embeddings.npy", np.array(trk_emb, dtype=np.float32))

    print("Done. Synthetic datasets written to:", out_dir.resolve())

if __name__ == "__main__":
    main()