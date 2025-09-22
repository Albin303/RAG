import os
import sys
import json
import tempfile
import traceback
import warnings
from pathlib import Path
from PIL import Image
from datetime import datetime
from dotenv import load_dotenv

# Suppress warnings
warnings.filterwarnings("ignore", message=".*pkg_resources.*")
warnings.filterwarnings("ignore", message=".*use_fast.*")

load_dotenv()

import streamlit as st

# Ensure repo and src in path
CURRENT_FILE = Path(__file__).resolve()
REPO_ROOT = CURRENT_FILE.parent
SRC_DIR = REPO_ROOT / "src"
for p in (REPO_ROOT, SRC_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from main_rag import MultilingualMusicRAG

# Lightweight image captioner fallback
class FallbackImageCaptioner:
    def caption(self, image_path):
        """Simple fallback when main captioner fails"""
        return "A photo capturing a moment in time"

# Try to import the advanced image captioner
try:
    from src.multimodal_rag.image_processor import ImageCaptioner
    ADVANCED_CAPTIONER_AVAILABLE = True
except Exception as e:
    ImageCaptioner = None
    ADVANCED_CAPTIONER_AVAILABLE = False

# App configuration
st.set_page_config(
    page_title="Cultural Music Finder", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 2.5rem;
        font-weight: bold;
        margin-bottom: 2rem;
    }
    
    .status-success {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 0.75rem;
        border-radius: 0.25rem;
        margin: 0.5rem 0;
    }
    
    .status-error {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 0.75rem;
        border-radius: 0.25rem;
        margin: 0.5rem 0;
    }
    
    .status-warning {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        color: #856404;
        padding: 0.75rem;
        border-radius: 0.25rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Title with custom styling
st.markdown('<h1 class="main-header">🎉 Cultural Music Finder</h1>', unsafe_allow_html=True)
st.markdown("*Discover music that resonates with your visual moments*")

# Sidebar configuration
st.sidebar.header("⚙️ Configuration")

languages = {
    'en': 'English', 
    'ml': 'Malayalam', 
    'hi': 'Hindi', 
    'ta': 'Tamil',
    'te': 'Telugu', 
    'kn': 'Kannada', 
    'bn': 'Bengali'
}
lang = st.sidebar.selectbox("Select Language", list(languages.keys()), index=0, format_func=lambda x: languages[x])

# Fixed model options with correct Groq model names
model_options = [
    "llama3-8b-8192",      # Fast and efficient
    "llama3-70b-8192",     # More powerful but slower
    "mixtral-8x7b-32768",  # Alternative model
]
model_choice = st.sidebar.selectbox("Groq Model", model_options, index=0)

# Paths configuration
chromadb_path = "./data/processed/embeddings/chromadb"
dataset_path = "./data/processed/dataset.jsonl"

# Check if data directories exist
data_status = {
    "chromadb": Path(chromadb_path).exists(),
    "dataset": Path(dataset_path).exists()
}

# Initialize captioner with fallback
captioner = None
captioner_status = "❌ Not Available"

if ADVANCED_CAPTIONER_AVAILABLE:
    try:
        captioner = ImageCaptioner()
        captioner_status = "✅ Advanced Captioner Ready"
    except Exception as e:
        captioner = FallbackImageCaptioner()
        captioner_status = f"⚠️ Using Fallback ({str(e)[:30]}...)"
else:
    captioner = FallbackImageCaptioner()
    captioner_status = "⚠️ Using Basic Captioner"

st.sidebar.markdown("---")
st.sidebar.markdown("**System Status:**")
st.sidebar.markdown(f"**Image Captioner:** {captioner_status}")

# Initialize RAG with better error handling
rag = None
rag_status = "❌ Not Initialized"
rag_error = None

try:
    rag = MultilingualMusicRAG(
        preferred_lang=lang,
        chroma_path=chromadb_path,
        groq_model=model_choice,
        dataset_jsonl=dataset_path
    )
    rag_status = "✅ RAG System Ready"
    st.sidebar.markdown(f"**RAG System:** {rag_status}")
    
except Exception as e:
    rag_error = str(e)
    rag_status = f"❌ Failed to Initialize"
    st.sidebar.markdown(f"**RAG System:** {rag_status}")
    st.sidebar.markdown(f"*Error: {rag_error[:50]}...*")

# Data status
st.sidebar.markdown("**Data Status:**")
st.sidebar.markdown(f"**ChromaDB:** {'✅' if data_status['chromadb'] else '❌'}")
st.sidebar.markdown(f"**Dataset:** {'✅' if data_status['dataset'] else '❌'}")

def save_tmp_file(uploaded_file):
    """Save uploaded file to temporary location"""
    try:
        tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg")
        tmp_file.write(uploaded_file.read())
        tmp_file.flush()
        tmp_file.close()
        return Path(tmp_file.name)
    except Exception as e:
        st.error(f"Failed to save file: {e}")
        return None

def display_system_requirements():
    """Display system requirements and setup instructions"""
    st.markdown("## 🔧 System Setup Required")
    
    st.markdown("""
    To use this application, you need to set up the following:
    
    ### 1. Data Directories
    Create these directories in your project root:
    ```bash
    mkdir -p data/processed/embeddings/chromadb
    mkdir -p data/processed
    ```
    
    ### 2. Dataset File
    You need a dataset file at: `./data/processed/dataset.jsonl`
    
    ### 3. Populate ChromaDB
    Run a data ingestion script to populate the ChromaDB collections with:
    - Images collection (with embeddings and metadata)
    - Tracks collection (with music metadata and embeddings)
    
    ### 4. Test RAG System
    Test the system from command line:
    ```bash
    python main_rag.py --caption "a beautiful sunset"
    ```
    """)

# Main interface
if not rag:
    display_system_requirements()
    st.stop()

# Main application interface
st.markdown("### Upload an image or enter a caption to find culturally relevant music")

# Create columns for better layout
col1, col2 = st.columns([1, 1])

with col1:
    uploaded_file = st.file_uploader(
        "Upload Image (JPG/PNG)", 
        type=["jpg", "jpeg", "png"],
        help="Upload an image to automatically generate a caption"
    )

with col2:
    user_caption = st.text_area(
        "Or enter caption manually:", 
        placeholder="e.g., A peaceful sunset over mountains with golden light",
        height=100,
        help="Enter a descriptive caption of the scene you want music for"
    )

# Generate button
if st.button("🎵 Generate Caption & Music", type="primary", use_container_width=True):
    
    if not uploaded_file and not user_caption.strip():
        st.warning("📸 Please upload an image or enter a caption")
        st.stop()
    
    # Processing section
    with st.spinner("🔄 Processing your request..."):
        try:
            caption = None
            
            # Handle image upload
            if uploaded_file:
                img_path = save_tmp_file(uploaded_file)
                if img_path:
                    # Display image
                    img_col1, img_col2 = st.columns([1, 2])
                    
                    with img_col1:
                        st.image(Image.open(img_path), caption="Uploaded Photo", use_container_width=True)
                    
                    with img_col2:
                        # Generate caption if not provided
                        if not user_caption.strip() and captioner:
                            with st.spinner("🤖 Generating caption..."):
                                try:
                                    caption = captioner.caption(str(img_path))
                                    st.info(f"🤖 Auto-generated caption: *{caption}*")
                                except Exception as e:
                                    st.warning(f"Auto-captioning failed: {e}")
                                    caption = "A moment captured in an image"
                                    st.info(f"🔄 Using fallback caption: *{caption}*")
                        else:
                            caption = user_caption.strip()
                            st.success(f"📝 Using your caption: *{caption}*")
                    
                    # Clean up temp file
                    try:
                        img_path.unlink()
                    except:
                        pass
                        
                else:
                    st.error("Failed to process uploaded image")
                    st.stop()
            else:
                caption = user_caption.strip()
                st.success(f"📝 Processing caption: *{caption}*")

            # Process with RAG
            if caption:
                st.markdown("---")
                
                with st.spinner("🎯 Finding relevant music and enhancing caption..."):
                    result = rag.run(caption=caption)

                if result and not result.get("error"):
                    # Create tabs for organized display
                    tab1, tab2, tab3, tab4 = st.tabs(["✨ Enhanced Caption", "🎵 Music", "💡 Explanation", "🔧 Details"])
                    
                    with tab1:
                        st.subheader("Enhanced Caption")
                        enhanced = result.get('enhanced_caption', caption)
                        basic = result.get('basic_caption', caption)
                        
                        if enhanced != basic:
                            st.markdown(f"**Original:** {basic}")
                            st.markdown(f"**Enhanced:** *{enhanced}*")
                        else:
                            st.markdown(f"**Caption:** *{enhanced}*")
                        
                        # Show candidate captions if available
                        candidates = result.get("candidate_captions", [])
                        if candidates:
                            with st.expander(f"📚 Found {len(candidates)} related captions"):
                                for i, c in enumerate(candidates[:6], 1):
                                    lang_name = languages.get(c.get('lang', 'en'), c.get('lang', 'Unknown'))
                                    st.write(f"{i}. **[{lang_name}]** {c.get('text', '')}")

                    with tab2:
                        st.subheader("Music Recommendations")
                        tracks = result.get("recommended_music", [])
                        
                        if tracks:
                            # Display top tracks
                            for i, track in enumerate(tracks[:8], 1):
                                artists = ", ".join(track.get("artists", ["Unknown Artist"]))
                                genres = track.get("genres", [])
                                moods = track.get("moods", [])
                                lang_code = track.get("language", "unknown")
                                similarity = track.get("similarity", 0)
                                
                                # Create expandable track info
                                with st.expander(f"🎼 {i}. **{track.get('title', 'Unknown')}** - {artists}", expanded=(i <= 3)):
                                    track_col1, track_col2 = st.columns([2, 1])
                                    
                                    with track_col1:
                                        if genres:
                                            st.write(f"**Genres:** {', '.join(genres[:3])}")
                                        if moods:
                                            st.write(f"**Moods:** {', '.join(moods[:3])}")
                                        st.write(f"**Language:** {languages.get(lang_code, lang_code.title())}")
                                    
                                    with track_col2:
                                        st.metric("Similarity Score", f"{similarity:.3f}")
                                        
                        else:
                            st.warning("No music recommendations found. The database might be empty.")

                    with tab3:
                        st.subheader("Why This Music?")
                        explanation = result.get("natural_explanation", "")
                        if explanation and "Unable to generate" not in explanation:
                            st.markdown(explanation)
                        else:
                            # Fallback explanation
                            context_info = result.get("context_info", {})
                            scenes = context_info.get("scenes", [])
                            moods = context_info.get("moods", [])
                            
                            fallback_explanation = "The selected music complements "
                            if moods:
                                fallback_explanation += f"the {', '.join(moods[:2])} mood "
                            if scenes:
                                fallback_explanation += f"and {', '.join(scenes[:2])} atmosphere "
                            fallback_explanation += "of your image, creating a culturally resonant audio-visual experience."
                            
                            st.markdown(fallback_explanation)

                    with tab4:
                        st.subheader("Technical Details")
                        
                        # Context information
                        context_info = result.get("context_info", {})
                        if context_info:
                            st.write("**Detected Context:**")
                            if context_info.get("scenes"):
                                st.write(f"- **Scenes:** {', '.join(context_info['scenes'])}")
                            if context_info.get("moods"):
                                st.write(f"- **Moods:** {', '.join(context_info['moods'])}")
                            if context_info.get("languages"):
                                st.write(f"- **Languages Found:** {', '.join(context_info['languages'])}")
                        
                        # System info
                        st.write("**Processing Results:**")
                        st.write(f"- **Search Successful:** {'Yes' if result.get('search_successful') else 'No'}")
                        st.write(f"- **Total Tracks Found:** {result.get('total_found', 0)}")
                        st.write(f"- **Candidate Captions:** {len(result.get('candidate_captions', []))}")
                        
                        # Raw result (collapsible)
                        with st.expander("🔍 Raw Response Data"):
                            st.json(result)

                elif result and result.get("error"):
                    st.error(f"⚠️ Processing Error: {result['error']}")
                    st.info("The system encountered an issue but attempted to provide a basic response.")
                    
                    # Show basic response if available
                    if result.get("enhanced_caption"):
                        st.write(f"**Caption:** {result['enhanced_caption']}")
                    
                else:
                    st.error("❌ Failed to generate recommendations")
                    st.info("Please check the system logs and ensure all components are properly initialized.")

        except Exception as e:
            st.error(f"💥 Unexpected Error: {e}")
            
            with st.expander("🐛 Technical Details"):
                st.code(traceback.format_exc())
            
            st.info("""
            **Troubleshooting Tips:**
            1. Check if your data files exist and are properly formatted
            2. Verify your Groq API key is valid
            3. Ensure ChromaDB collections are populated
            4. Try with a simpler caption first
            """)

# Footer and additional info
st.markdown("---")

# Help section
with st.expander("ℹ️ How to Use This App"):
    st.markdown("""
    **This application helps you find music that matches your images or descriptions.**
    
    **Steps:**
    1. **Upload an image** OR **enter a caption** describing a scene
    2. Click **"Generate Caption & Music"**
    3. View the **enhanced caption** and **music recommendations**
    4. Read the **explanation** of why these songs were chosen
    
    **Features:**
    - Multi-language support (English, Hindi, Malayalam, Tamil, Telugu, Kannada, Bengali)
    - AI-powered caption enhancement
    - Culturally relevant music matching
    - Detailed explanations of recommendations
    
    **Requirements:**
    - Populated ChromaDB with image and music data
    - Valid Groq API key
    - Dataset file with image metadata
    """)

# Sidebar footer
st.sidebar.markdown("---")
st.sidebar.markdown("**Powered by:**")
st.sidebar.markdown("• Groq LLM API")
st.sidebar.markdown("• ChromaDB Vector Store")
st.sidebar.markdown("• Sentence Transformers")
st.sidebar.markdown("• Streamlit UI")

# Main footer
st.markdown("""
---
<div style='text-align: center; color: #666; font-size: 0.9em;'>
    <p>Cultural Music Finder - Discover music that matches your moments</p>
    <p>Built with ❤️ using AI and Vector Search</p>
</div>
""", unsafe_allow_html=True)