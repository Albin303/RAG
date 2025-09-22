# -*- coding: utf-8 -*-
from dataclasses import dataclass
from typing import List, Dict, Optional

# Core taxonomies (expanded)
SCENES = [
    # Core
    "festival", "wedding", "church", "temple", "beach", "city", "nature", "home", "school", "office",
    "birthday", "trip", "concert", "market",
    # Expanded
    "college", "campus", "cafe", "park", "museum", "street", "backwaters", "houseboat",
    "waterfall", "mountains", "forest", "lake", "river", "rain", "train", "airport",
    "library", "sports_ground", "stadium", "fair", "procession", "holi", "onam_sadya",
    "eid_prayer", "christmas_mass", "new_year", "anniversary", "engagement", "baby_shower",
    "graduation", "farewell", "reunion", "roadtrip", "sunset_point", "viewpoint",
]

TIME_OF_DAY = [
    "dawn", "morning", "noon", "afternoon", "golden_hour", "sunset", "dusk", "blue_hour", "night", "indoor", "rainy"
]

COLOR_PALETTES = [
    "warm", "cool", "vibrant", "pastel", "neutral",
    "earthy", "neon", "monochrome", "high_contrast", "muted"
]

MOODS = [
    # Original
    "happy", "energetic", "party", "romantic", "peaceful", "nostalgic", "melancholic", "motivational",
    # Expanded
    "festive", "spiritual", "serene", "cozy", "cinematic", "adventurous", "playful", "aesthetic",
    "dreamy", "uplifting", "chill", "intense", "dramatic", "celebratory", "reflective"
]

TAGS_COMMON = [
    # Original + expanded general tags
    "friends", "family", "selfie", "crowd", "lights", "flowers", "tradition", "dance", "smile", "food",
    "rain", "boat", "bridge", "mountains", "neon", "puja", "church-bells", "paddy", "umbrella", "lantern",
    "beach-waves", "coconut-trees", "onam", "vishu", "saree", "mundu", "pookalam",
    # Expanded lifestyle/scene objects
    "tea", "coffee", "rickshaw", "bus", "train", "metro", "fireworks", "garland", "rangoli", "kolam",
    "diyas", "candles", "lanterns", "balloons", "cake", "gift", "stage", "microphone", "guitar",
    "drums", "dj", "neon-signs", "market-stalls", "street-food", "bangles", "mehndi", "turmeric",
    "banana-leaf", "sadya", "houseboat", "net", "ferry", "backwaters", "nettipattam", "chenda",
    "thurible", "thurible-smoke", "incense", "scripture", "cross", "crescent", "star", "masjid",
    "church", "temple-flag", "procession-elephant", "tusker", "parade", "confetti", "spotlight",
    "stage-lights", "spotlight-beams", "city-skyline", "skyscraper", "street-art", "graffiti",
]

# Locale-aware mentions (Malayalam retained)
KERALA_ENTITIES = ["appachan", "ammachi", "pappa", "amma", "chechi", "chettan", "kutty"]

# Additional locale entity lists
ENGLISH_ENTITIES = ["grandpa", "grandma", "dad", "mom", "brother", "sister", "uncle", "aunt", "cousin", "kiddo"]
HINDI_ENTITIES = ["दादा", "दादी", "पापा", "मम्मी", "भैया", "दीदी", "चाचा", "चाची", "मामा", "मामी", "बेटा", "बेटी"]
TAMIL_ENTITIES = ["தாத்தா", "பாட்டி", "அப்பா", "அம்மா", "அண்ணன்", "அக்கா", "மாமா", "மாமி", "மகன்", "மகள்"]
TELUGU_ENTITIES = ["తాత", "అమ్మమ్మ", "నాన్న", "అమ్మ", "అన్న", "అక్క", "మామ", "మామీ", "కొడుకు", "కుమార్తె"]
KANNADA_ENTITIES = ["ಅಜ್ಜ", "ಅಜ್ಜಿ", "ಅಪ್ಪ", "ಅಮ್ಮ", "ಅಣ್ಣ", "ಅಕ್ಕ", "ಮಾಮ", "ಮಾಮಿ", "ಮಗ", "ಮಗಳು"]
BENGALI_ENTITIES = ["দাদু", "দিদা", "বাবা", "মা", "দাদা", "দিদি", "কাকা", "কাকিমা", "মামা", "মামী", "ছেলে", "মেয়ে"]

# Caption microbits per language
MALAYALAM_CAPTION_BITS = [
    "സന്തോഷ നിമിഷം", "കുടുംബത്തോട് കൂടി", "സുഹൃത്തുക്കളോടൊപ്പം", "ഉത്സവ രാത്രിയിൽ", "ഓർമകളെ നിറച്ച്", "സ്നേഹത്തോടെ",
    "കടൽ കാറ്റിൽ", "ആത്മീയ നിമിഷം", "ചിരികളോട് കൂടി", "വെളിച്ചങ്ങളുടെ തിരശ്ശീലയിൽ", "തിരമാലകൾക്കൊപ്പം",
    "ഓണം സന്തോഷം", "വിവാഹ വേളയിൽ", "സന്ധ്യയുടെ മൃദുതാളത്തിൽ", "മഴവില്ലിന് താഴെ"
]
ENGLISH_CAPTION_BITS = [
    "small joys", "with family", "with friends", "festival glow", "memories in the making",
    "with love", "ocean breeze", "spiritual calm", "smiles all around", "under city lights",
    "waves and whispers", "golden moments", "celebration mode", "soaked in nostalgia",
    "starry night vibes", "cozy corners", "rain-kissed evening"
]
HINDI_CAPTION_BITS = [
    "खुशियों के पल", "परिवार संग", "दोस्तों के साथ", "उत्सव की रौनक", "यादों से भरा",
    "प्यार के साथ", "समंदर की ठंडी हवा", "आध्यात्मिक शांति", "मुस्कानें बिखरीं",
    "शहर की रोशनी", "लहरों की फुसफुसाहट", "सोने सी शाम", "जश्न का माहौल"
]
TAMIL_CAPTION_BITS = [
    "மகிழ்ச்சி தருணம்", "குடும்பத்துடன்", "நண்பர்களுடன்", "திருவிழா ஒளியில்", "நினைவுகள் நிரம்பி",
    "அன்புடன்", "கடற்காற்றில்", "ஆன்மீக அமைதி", "சிரிப்புகள் சுற்றி", "நகர ஒளியில்",
    "அலைகள் இசையில்", "தங்கமாலையாலை", "கொண்டாட்ட தருணம்"
]
TELUGU_CAPTION_BITS = [
    "సంతోష క్షణాలు", "కుటుంబంతో", "స్నేహితులతో", "పండుగ వెలుగుల్లో", "నెమరులు నిండిన",
    "ప్రేమతో", "సముద్ర గాలిలో", "ఆధ్యాత్మిక శాంతి", "నవ్వుల హారం", "నగర దీపాలు",
    "అలల మురళి", "బంగారు సాయంత్రం", "సెలబ్రేషన్ మూడ్"
]
KANNADA_CAPTION_BITS = [
    "ಸಂತೋಷ ಕ್ಷಣ", "ಕುಟುಂಬದ ಜೊತೆ", "ಸ್ನೇಹಿತರೊಂದಿಗೆ", "ಹಬ್ಬದ ಬೆಳಕು", "ಸ್ಮೃತಿಗಳಲಿ ತುಂಬಿ",
    "ಪ್ರೇಮದಿಂದ", "ಸಮುದ್ರ ಗಾಳಿ", "ಆಧ್ಯಾತ್ಮಿಕ ಶಾಂತಿ", "ನಗುವಿನ ನಾದ", "ನಗರದ ದೀಪಗಳು",
    "ಅಲೆಗಳ ನಿಸ್ವನ", "ಚಿನ್ನದ ಸಂಜೆ", "ಸಂಭ್ರಮ ಕ್ಷಣ"
]
BENGALI_CAPTION_BITS = [
    "আনন্দের মুহূর্ত", "পরিবারের সাথে", "বন্ধুদের সাথে", "উৎসবের আলো", "স্মৃতিভরা",
    "ভালবাসার ছুঁয়ে", "সমুদ্রের হাওয়া", "আধ্যাত্মিক শান্তি", "হাসির ঝর্ঝর", "শহরের আলো",
    "তরঙ্গের ফিসফাস", "সোনালি বিকেল", "উৎসবের মেজাজ"
]

# Unified language registry
LANGUAGES = ["en", "ml", "hi", "ta", "te", "kn", "bn"]

CAPTION_BITS: Dict[str, List[str]] = {
    "en": ENGLISH_CAPTION_BITS,
    "ml": MALAYALAM_CAPTION_BITS,
    "hi": HINDI_CAPTION_BITS,
    "ta": TAMIL_CAPTION_BITS,
    "te": TELUGU_CAPTION_BITS,
    "kn": KANNADA_CAPTION_BITS,
    "bn": BENGALI_CAPTION_BITS,
}

ENTITIES: Dict[str, List[str]] = {
    "en": ENGLISH_ENTITIES,
    "ml": KERALA_ENTITIES,
    "hi": HINDI_ENTITIES,
    "ta": TAMIL_ENTITIES,
    "te": TELUGU_ENTITIES,
    "kn": KANNADA_ENTITIES,
    "bn": BENGALI_ENTITIES,
}

# Localized label maps
SCENE_LOCALIZED: Dict[str, Dict[str, str]] = {
    "ml": {
        "festival": "ഉത്സവം", "wedding": "വിവാഹം", "church": "പള്ളി", "temple": "ക്ഷേത്രം", "beach": "കടൽക്കര",
        "city": "നഗരം", "nature": "പ്രകൃതി", "home": "വീട്", "school": "സ്കൂൾ", "office": "ഓഫീസ്",
        "birthday": "ജന്മദിനം", "trip": "യാത്ര", "concert": "ഗാനവിരുന്ന്", "market": "ചന്ത",
        "backwaters": "കായൽ", "houseboat": "കെട്ടുവള്ളം", "waterfall": "വെള്ളച്ചാട്ടം", "rain": "മഴ",
        "sunset_point": "സൂര്യാസ്തമാണ സ്ഥലത്ത്"
    },
    "hi": {
        "festival": "उत्सव", "wedding": "शादी", "church": "चर्च", "temple": "मंदिर", "beach": "समुद्र तट",
        "city": "शहर", "nature": "प्रकृति", "home": "घर", "school": "स्कूल", "office": "ऑफिस",
        "birthday": "जन्मदिन", "trip": "यात्रा", "concert": "संगीत समारोह", "market": "बाज़ार",
        "waterfall": "झरना", "rain": "बारिश"
    },
    "ta": {
        "festival": "திருவிழா", "wedding": "திருமணம்", "church": "தேவாலயம்", "temple": "கோவில்", "beach": "கடற்கரை",
        "city": "நகரம்", "nature": "இயற்கை", "home": "வീട്", "school": "பள்ளி", "office": "அலுவலகம்",
        "birthday": "பிறந்தநாள்", "trip": "பயணம்", "concert": "இசைநிகழ்ச்சி", "market": "மார்க்கெட்",
    },
    "te": {
        "festival": "పండుగ", "wedding": "పెళ్లి", "church": "చర్చి", "temple": "దేవాలయం", "beach": "సముద్రతీరం",
        "city": "నగరం", "nature": "ప్రకృతి", "home": "ఇల్లు", "school": "పాఠశాల", "office": "కార్యాలయం",
        "birthday": "పుట్టినరోజు", "trip": "ప్రయాణం", "concert": "సంగీత కచేరీ", "market": "మార్కెట్",
    },
    "kn": {
        "festival": "ಹಬ್ಬ", "wedding": "ಮದುವೆ", "church": "ಚರ್ಚ್", "temple": "ದೇವಾಲಯ", "beach": "ಸಮುದ್ರ ತೀರ",
        "city": "ನಗರ", "nature": "ಪ್ರಕೃತಿ", "home": "ಮನೆ", "school": "ಶಾಲೆ", "office": "ಕಾರ್ಯಾಲಯ",
        "birthday": "ಹುಟ್ಟುಹಬ್ಬ", "trip": "ಪ್ರಯಾಣ", "concert": "ಸಂಗೀತ ಕಚೇರಿ", "market": "ಮಾರುಕಟ್ಟೆ",
    },
    "bn": {
        "festival": "উৎসব", "wedding": "বিয়ে", "church": "চার্চ", "temple": "মন্দির", "beach": "সমুদ্রতট",
        "city": "শহর", "nature": "প্রকৃতি", "home": "বাড়ি", "school": "স্কুল", "office": "অফিস",
        "birthday": "জন্মদিন", "trip": "ভ্রমণ", "concert": "সঙ্গীতানুষ্ঠান", "market": "বাজার",
    },
}

TIME_LOCALIZED: Dict[str, Dict[str, str]] = {
    "ml": {"dawn": "പുലരിയുടെ", "morning": "രാവിലെ", "noon": "ഉച്ച", "afternoon": "വൈകുന്നേരം",
           "golden_hour": "സുവർണവേള", "sunset": "സന്ധ്യ", "dusk": "സന്ധ്യാവേള", "blue_hour": "നീലവേള",
           "night": "രാത്രി", "indoor": "അകത്ത്", "rainy": "മഴയത്ത്"},
    "hi": {"dawn": "भोर", "morning": "सुबह", "noon": "दो पहर", "afternoon": "दोपहर",
           "golden_hour": "सुनहरी बेला", "sunset": "सूर्यास्त", "dusk": "संध्या", "blue_hour": "नीली बेला",
           "night": "रात", "indoor": "भीतर", "rainy": "बरसात"},
    "ta": {"dawn": "வைகறை", "morning": "காலை", "noon": "மதியம்", "afternoon": "மதியப் பொழுது",
           "golden_hour": "தங்க நேரம்", "sunset": "மாலை", "dusk": "சாயங்காலம்", "blue_hour": "நீல நேரம்",
           "night": "இரவு", "indoor": "உள்", "rainy": "மழைக்காலம்"},
    "te": {"dawn": "పొద్దున", "morning": "ఉదయం", "noon": "మధ్యాహ్నం", "afternoon": "మధ్యాహ్నబెల్లం",
           "golden_hour": "బంగారు సమయం", "sunset": "సూర్యాస్తమయం", "dusk": "సంధ్యావేళ", "blue_hour": "నీలి సమయం",
           "night": "రాత్రి", "indoor": "లోపల", "rainy": "వర్షకాలం"},
    "kn": {"dawn": "ಬೆಳಗಿನ್ನಲೆ", "morning": "ಬೆಳಗ್ಗೆ", "noon": "ಮಧ್ಯಾಹ್ನ", "afternoon": "ಮಧ್ಯಾಹ್ನದ ಸಮಯ",
           "golden_hour": "ಸುವರ್ಣ ಸಮಯ", "sunset": "ಸೂರ್ಯಾಸ್ತ", "dusk": "ಸಂಜೆ", "blue_hour": "ನೀಲಿ ಸಮಯ",
           "night": "ರಾತ್ರಿ", "indoor": "ಒಳಗೆ", "rainy": "ಮಳೆಗಾಲ"},
    "bn": {"dawn": "ভোর", "morning": "সকাল", "noon": "দুপুর", "afternoon": "বিকেল",
           "golden_hour": "সোনালি সময়", "sunset": "সূর্যাস্ত", "dusk": "সাঁঝ", "blue_hour": "নীল সময়",
           "night": "রাত", "indoor": "ঘরের ভিতর", "rainy": "বর্ষা"},
}

PALETTE_LOCALIZED: Dict[str, Dict[str, str]] = {
    "ml": {"warm": "ചൂടൻ", "cool": "തണുപ്പ്", "vibrant": "ചൂടുപിടിച്ച", "pastel": "മൃദു", "neutral": "നിഷ്പക്ഷ",
           "earthy": "ഭൂമിയുടെ", "neon": "നിയോൺ", "monochrome": "ഏകവર્ણ", "high_contrast": "ഉയർന്ന കോൺട്രാസ്റ്റ്", "muted": "മങ്ങിയ"},
    "hi": {"warm": "गर्माहट", "cool": "शीतल", "vibrant": "चमकीला", "pastel": "हल्का", "neutral": "तटस्थ",
           "earthy": "पृथ्वी-सा", "neon": "नियोन", "monochrome": "एक-रंगी", "high_contrast": "उच्च-विपरीत", "muted": "मंद"},
    "ta": {"warm": "சூடான", "cool": "தணிந்த", "vibrant": "துடிப்பான", "pastel": "மென்மையான", "neutral": "நடுநிலை",
           "earthy": "மண்ணின்", "neon": "நியான்", "monochrome": "ஒரேநிற", "high_contrast": "உயர் மாறுபாடு", "muted": "மங்கலான"},
    "te": {"warm": "వేడిమి", "cool": "చల్లని", "vibrant": "కాంతిమంతమైన", "pastel": "మృదువైన", "neutral": "తటస్థ",
           "earthy": "భూమివంటి", "neon": "నియాన్", "monochrome": "ఏకవర్ణ", "high_contrast": "అధిక వ్యత్యాస", "muted": "మందమైన"},
    "kn": {"warm": "ಸೇದ", "cool": "ತಂಪು", "vibrant": "ಚೈತನ್ಯಮಯ", "pastel": "ಮೃದುವಾದ", "neutral": "ತಟಸ್ಥ",
           "earthy": "ಮಣ್ಣಿನ", "neon": "ನಿಯೋನ್", "monochrome": "ಏಕರಂಗ", "high_contrast": "ಹೆಚ್ಚಿನ ವ್ಯತ್ಯಾಸ", "muted": "ಮಂದ"},
    "bn": {"warm": "উষ্ণ", "cool": "শীতল", "vibrant": "উজ্জ্বল", "pastel": "হালকা", "neutral": "নিরপেক্ষ",
           "earthy": "মাটির রং", "neon": "নিয়ন", "monochrome": "একরঙা", "high_contrast": "উচ্চ কন্ট্রাস্ট", "muted": "মৃদু"},
}

MOOD_LOCALIZED: Dict[str, Dict[str, str]] = {
    "ml": {"happy": "സന്തോഷം", "energetic": "ഉത്സാഹം", "party": "പാർട്ടി", "romantic": "പ്രണയം", "peaceful": "ശാന്തം",
           "nostalgic": "ഓർമ്മ", "melancholic": "വ്യസനം", "motivational": "പ്രചോദനം", "festive": "ഉത്സവ", "spiritual": "ആത്മീയ",
           "serene": "ശാന്തമായ", "cozy": "സൗകര്യമുള്ള", "cinematic": "സിനിമാറ്റിക്", "adventurous": "സാഹസിക", "playful": "കളിയുള്ള",
           "aesthetic": "ഏസ്തേറ്റിക്", "dreamy": "സ്വപ്നില", "uplifting": "ഉയർത്തുന്ന", "chill": "ചിൽ", "intense": "തീവ്ര",
           "dramatic": "ഡ്രാമാറ്റിക്", "celebratory": "ആഘോഷപരമായ", "reflective": "ചിന്താശീല"},
    "hi": {"happy": "खुश", "energetic": "ऊर्जावान", "party": "पार्टी", "romantic": "रोमांटिक", "peaceful": "शांत",
           "nostalgic": "स्मृतिमय", "melancholic": "विषादपूर्ण", "motivational": "प्रेरणादायक", "festive": "उत्सवी", "spiritual": "आध्यात्मिक",
           "serene": "निष्कलंक", "cozy": "आरामदायक", "cinematic": "सिनेमाई", "adventurous": "साहसिक", "playful": "चुलबुला",
           "aesthetic": "सौंदर्यपूर्ण", "dreamy": "स्वप्निल", "uplifting": "उत्साहवर्धक", "chill": "सुकूनभरा", "intense": "गंभीर",
           "dramatic": "नाटकीय", "celebratory": "उत्सवमय", "reflective": "मननशील"},
    "ta": {"happy": "மகிழ்ச்சி", "energetic": "உற்சாகம்", "party": "பார்ட்டி", "romantic": "காதல்", "peaceful": "அமைதி",
           "nostalgic": "நினைவூட்டும்", "melancholic": "துக்கம்", "motivational": "உத்தேசமளிக்கும்", "festive": "விழாக்கால", "spiritual": "ஆன்மீக",
           "serene": "சாந்தமான", "cozy": "சௌகரியமான", "cinematic": "சினிமாபாணி", "adventurous": "சாகச", "playful": "விளையாட்டுத்தனமான",
           "aesthetic": "அழகிய", "dreamy": "கனவான", "uplifting": "முன்னேற்ற", "chill": "அமைதியான", "intense": "தீவிர",
           "dramatic": "நாடக", "celebratory": "கொண்டாட்ட", "reflective": "பரிசீலனையான"},
    "te": {"happy": "ఆనందం", "energetic": "శక్తివంతమైన", "party": "పార్టీ", "romantic": "ప్రేమభరిత", "peaceful": "శాంతి",
           "nostalgic": "జ్ఞాపకాల", "melancholic": "విషాద", "motivational": "ప్రేరణాత్మక", "festive": "పండుగ", "spiritual": "ఆధ్యాత్మిక",
           "serene": "నిర్మల", "cozy": "ఆప్యాయమైన", "cinematic": "సినిమాటిక్", "adventurous": "సాహస", "playful": "చలాకీ",
           "aesthetic": "సౌందర్యభరిత", "dreamy": "కలలలాంటి", "uplifting": "ఉత్సాహప్రద", "chill": "శాంతిమయ", "intense": "తీవ్ర",
           "dramatic": "నాటకీయ", "celebratory": "సంభరభరిత", "reflective": "చింతనాత్మక"},
    "kn": {"happy": "ಸಂತೋಷ", "energetic": "ಉತ್ಸಾಹಭರಿತ", "party": "ಪಾರ್ಟಿ", "romantic": "ಪ್ರೇಮಮಯ", "peaceful": "ಶಾಂತ",
           "nostalgic": "ಸ್ಮರಣೀಯ", "melancholic": "ವಿಷಣ್ಣ", "motivational": "ಪ್ರೇರಣಾದಾಯಕ", "festive": "ಹಬ್ಬದ", "spiritual": "ಆಧ್ಯಾತ್ಮಿಕ",
           "serene": "ನಿರ್ಮಲ", "cozy": "ಆತ್ಮೀಯ", "cinematic": "ಸಿನಿಮಾಟಿಕ್", "adventurous": "ಸಾಹಸಮಯ", "playful": "ಹುಚ್ಚಾಟ",
           "aesthetic": "ಸೌಂದರ್ಯಮಯ", "dreamy": "ಕನಸಿನ", "uplifting": "ಉದ್ಬೋಧಕ", "chill": "ಸೌಮ್ಯ", "intense": "ತೀವ್ರ",
           "dramatic": "ನಾಟಕೀಯ", "celebratory": "ಸಂಭ್ರಮದ", "reflective": "ಚಿಂತನಾ"},
    "bn": {"happy": "আনন্দ", "energetic": "উদ্যমী", "party": "পার্টি", "romantic": "রোমান্টিক", "peaceful": "শান্ত",
           "nostalgic": "স্মৃতিমেদুর", "melancholic": "বিষণ্ণ", "motivational": "অনুপ্রেরণামূলক", "festive": "উৎসবমুখর", "spiritual": "আধ্যাত্মিক",
           "serene": "নির্মল", "cozy": "আরামদায়ক", "cinematic": "সিনেমাটিক", "adventurous": "রোমাঞ্চকর", "playful": "খেলাচ্ছলে",
           "aesthetic": "নান্দনিক", "dreamy": "স্বপ্নিল", "uplifting": "মনোবলদায়ক", "chill": "স্বস্তিদায়ক", "intense": "তীব্র",
           "dramatic": "নাটকীয়", "celebratory": "উৎসবমুখর", "reflective": "মননশীল"},
}

# Optional distributions (with language weights for sampling)
@dataclass
class Distributions:
    scene_weights: Optional[List[float]] = None
    mood_weights: Optional[List[float]] = None
    language_weights: Optional[Dict[str, float]] = None  # e.g., {"en":0.5, "ml":0.3, ...}

DEFAULT_LANGUAGE_WEIGHTS: Dict[str, float] = {
    "en": 0.40, "ml": 0.25, "hi": 0.15, "ta": 0.08, "te": 0.05, "kn": 0.04, "bn": 0.03
}

DEFAULT_DISTS = Distributions(
    scene_weights=None,
    mood_weights=None,
    language_weights=DEFAULT_LANGUAGE_WEIGHTS
)

# Utility helpers
def get_localized(mapping: Dict[str, Dict[str, str]], lang: str, key: str) -> str:
    return mapping.get(lang, {}).get(key, key)

def available_languages() -> List[str]:
    return list(LANGUAGES)

def random_caption_bit(lang: str) -> str:
    from random import choice
    return choice(CAPTION_BITS.get(lang, CAPTION_BITS["en"]))

def random_entity(lang: str) -> str:
    from random import choice
    return choice(ENTITIES.get(lang, ENGLISH_ENTITIES))