# -*- coding: utf-8 -*-
import random
from typing import Dict, List, Optional

from .taxonomies import (
    SCENE_LOCALIZED, TIME_LOCALIZED, PALETTE_LOCALIZED, MOOD_LOCALIZED,
    CAPTION_BITS, ENTITIES, LANGUAGES, get_localized
)

TEMPLATES: Dict[str, List[str]] = {
    "en": [
        "Friends enjoying a vibrant {scene} at {time}, bright {tag1} and {tag2}.",
        "A heartfelt family moment at the {scene}; {people} people, {palette} tones.",
        "Smiles and {tag1} at the {scene} — a {mood} vibe.",
        "{scene_cap} memories with {people} friends under {time} lights.",
        "Calm {scene} scene; {palette} colors and gentle {tag1}."
    ],
    "ml": [
        "സുഹൃത്തുക്കളോടൊപ്പം {scene} — {time} നിമിഷങ്ങൾ.",
        "കുടുംബത്തോട് കൂടി {scene}; {people} പേർ, {palette} നിറങ്ങൾ.",
        "ചിരികളോടെ {scene}, {mood} സ്പർശം.",
        "{time} വെളിച്ചത്തിൽ {scene} ഓർമ്മകൾ.",
        "ശാന്തമായ {scene}; {palette} നിറങ്ങളുടെ ലാളിത്യം."
    ],
    "hi": [
        "दोस्तों के संग {scene} — {time} की यादें।",
        "परिवार के साथ {scene}; {people} लोग, {palette} रंगत।",
        "{scene} में मुस्कानें, {mood} एहसास।",
        "{time} रोशनी में {scene} की तस्वीरें।",
        "सुकूनभरा {scene}; {palette} रंगों की नरमी।"
    ],
    "ta": [
        "நண்பர்களுடன் {scene} — {time} நினைவுகள்.",
        "குடումբத்துடன் {scene}; {people} பேர், {palette} நிறங்கள்.",
        "{scene} சிரிப்புகள், {mood} உணர்வு.",
        "{time} வெளிச்சத்தில் {scene} நினைவுகள்.",
        "அமைதியான {scene}; {palette} நிறங்களின் மென்மை."
    ],
    "te": [
        "స్నేహితులతో {scene} — {time} జ్ఞాపకాలు.",
        "కుటుంబంతో {scene}; {people} మంది, {palette} రంగులు.",
        "{scene} లో నవ్వులు, {mood} స్పర్శ.",
        "{time} వెలుతురులో {scene} స్మృతులు.",
        "శాంతిమయమైన {scene}; {palette} రంగుల మృదుత్వం."
    ],
    "kn": [
        "ಸ್ನೇಹಿತರೊಂದಿಗೆ {scene} — {time} ನೆನಪುಗಳು.",
        "ಕುಟುಂಬದ ಜೊತೆ {scene}; {people} ಜನ, {palette} ಬಣ್ಣಗಳು.",
        "{scene}ಲಿ ನಗುಗಳು, {mood} ಸ್ಪರ್ಶ.",
        "{time} ಬೆಳಕಿನಲ್ಲಿ {scene} ನೆನಪುಗಳು.",
        "ಶಾಂತ {scene}; {palette} ಬಣ್ಣಗಳ ಮೃದುವು."
    ],
    "bn": [
        "বন্ধুদের সাথে {scene} — {time} স্মৃতি।",
        "পরিবারের সাথে {scene}; {people} জন, {palette} রঙ।",
        "{scene}-এ হাসি, {mood} ছোঁয়া।",
        "{time} আলোয় {scene}-এর ছবি।",
        "শান্ত {scene}; {palette} রঙের কোমলতা।"
    ]
}

ENT_WITH: Dict[str, str] = {
    "en": "with", "ml": "കൂടെ", "hi": "के साथ", "ta": "உடன்",
    "te": "తో", "kn": "ಜೊತೆ", "bn": "সাথে"
}

def _localize(lang: str, scene: str, time_of_day: str, palette: str, mood: str) -> Dict[str, str]:
    return {
        "scene": get_localized(SCENE_LOCALIZED, lang, scene),
        "time": get_localized(TIME_LOCALIZED, lang, time_of_day),
        "palette": get_localized(PALETTE_LOCALIZED, lang, palette),
        "mood": get_localized(MOOD_LOCALIZED, lang, mood)
    }

def get_templates(lang: str) -> List[str]:
    return TEMPLATES.get(lang, TEMPLATES["en"])

def build_caption(lang: str,
                  scene: str,
                  time_of_day: str,
                  palette: str,
                  mood: str,
                  people: int,
                  tag1: Optional[str] = None,
                  tag2: Optional[str] = None) -> str:
    lang = lang if lang in LANGUAGES else "en"
    loc = _localize(lang, scene, time_of_day, palette, mood)
    tmpl = random.choice(get_templates(lang))
    values = {
        "scene": loc["scene"],
        "scene_cap": loc["scene"].capitalize() if isinstance(loc["scene"], str) else loc["scene"],
        "time": loc["time"],
        "palette": loc["palette"],
        "mood": loc["mood"],
        "people": people,
        "tag1": tag1 or "",
        "tag2": tag2 or ""
    }
    if lang != "en":
        values["tag1"], values["tag2"] = "", ""
    cap = tmpl.format(**values)
    cap = " ".join(cap.split())
    return cap.strip()

def maybe_add_locale_bits_general(caption: str, lang: str,
                                  add_bit_prob: float = 0.40,
                                  add_entity_prob: float = 0.20) -> str:
    out = caption
    bits = CAPTION_BITS.get(lang, CAPTION_BITS["en"])
    if random.random() < add_bit_prob and bits:
        out = f"{out} — {random.choice(bits)}."
    ents = ENTITIES.get(lang, ENTITIES["en"])
    if random.random() < add_entity_prob and ents:
        word_with = ENT_WITH.get(lang, ENT_WITH["en"])
        entity = random.choice(ents)
        if lang == "en":
            out = f"{out} (with {entity})."
        elif lang == "ml":
            out = f"{out} ({entity} {word_with})."
        else:
            out = f"{out} ({entity} {word_with})."
    return out.strip()

# Backward-compatible wrappers
def build_en_caption(scene, time_of_day, palette, mood, people, tag1, tag2):
    return build_caption("en", scene, time_of_day, palette, mood, people, tag1, tag2)

def build_ml_caption(scene, time_of_day, palette, mood, people):
    return build_caption("ml", scene, time_of_day, palette, mood, people)

def maybe_add_locale_bits(caption_ml: str) -> str:
    return maybe_add_locale_bits_general(caption_ml, "ml")