# -*- coding: utf-8 -*-
from __future__ import annotations
import torch
from PIL import Image
from typing import List, Sequence
import numpy as np
from transformers import CLIPModel, CLIPProcessor
from sentence_transformers import SentenceTransformer

class EmbeddingManager:
    def __init__(
        self,
        text_model_name: str = "all-MiniLM-L6-v2",
        clip_model_name: str = "openai/clip-vit-base-patch32",
        device: str | None = None,
    ):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")

        # Text embeddings (fast/general)
        self.text_encoder = SentenceTransformer(text_model_name, device=self.device)

        # CLIP for multimodal alignment
        self.clip_model = CLIPModel.from_pretrained(clip_model_name).to(self.device)
        self.clip_model.eval()
        self.clip_processor = CLIPProcessor.from_pretrained(clip_model_name)

    # SentenceTransformer text embeddings (good for general text search)
    def encode_texts(self, texts: Sequence[str], normalize: bool = True, batch_size: int = 64) -> np.ndarray:
        embs = self.text_encoder.encode(list(texts), batch_size=batch_size, normalize_embeddings=normalize)
        return np.asarray(embs, dtype=np.float32)

    # CLIP text embeddings (aligned to CLIP image space)
    @torch.inference_mode()
    def encode_clip_texts(self, texts: Sequence[str]) -> np.ndarray:
        inputs = self.clip_processor(text=list(texts), return_tensors="pt", padding=True, truncation=True).to(self.device)
        text_feats = self.clip_model.get_text_features(**inputs)
        text_feats = torch.nn.functional.normalize(text_feats, dim=-1)
        return text_feats.detach().cpu().numpy().astype(np.float32)

    # CLIP image embeddings
    @torch.inference_mode()
    def encode_images(self, image_paths: Sequence[str]) -> np.ndarray:
        images = [Image.open(p).convert("RGB") for p in image_paths]
        inputs = self.clip_processor(images=images, return_tensors="pt").to(self.device)
        img_feats = self.clip_model.get_image_features(**inputs)
        img_feats = torch.nn.functional.normalize(img_feats, dim=-1)
        return img_feats.detach().cpu().numpy().astype(np.float32)