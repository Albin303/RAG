# -*- coding: utf-8 -*-
import torch
from PIL import Image
from transformers import BlipProcessor, BlipForConditionalGeneration

class ImageCaptioner:
    def __init__(self, model_name="blip-image-captioning-base", device="auto"):
        try:
            from transformers import BlipProcessor, BlipForConditionalGeneration
            
            # Add use_fast=True to suppress the warning
            self.processor = BlipProcessor.from_pretrained(
                f"Salesforce/{model_name}",
                use_fast=True  # Add this line
            )
            self.model = BlipForConditionalGeneration.from_pretrained(
                f"Salesforce/{model_name}"
            )
              # Set device
            if device == "auto":
                import torch
                self.device = "cuda" if torch.cuda.is_available() else "cpu"
            else:
                self.device = device
                
            self.model = self.model.to(self.device)
            
        except Exception as e:
            print(f"Failed to initialize image captioner: {e}")
            raise

    @torch.inference_mode()
    def caption(self, image_path: str, max_new_tokens: int = 40) -> str:
        image = Image.open(image_path).convert("RGB")
        inputs = self.processor(images=image, return_tensors="pt").to(self.device)
        output_ids = self.model.generate(**inputs, max_new_tokens=max_new_tokens)
        caption = self.processor.decode(output_ids[0], skip_special_tokens=True)
        return caption.strip()