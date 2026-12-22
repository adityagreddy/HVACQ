"""
Queriosity - Voice-First HVAC Socratic Training Engine
A complete overhaul focused on Cognitive Identity and Voice-First Training.
"""

import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import sys
import json
import base64
import hashlib
import time
from datetime import datetime
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env", override=True)

from backend import RAGEngine

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="Queriosity · HVAC Training Lab",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==================== HISTORY STORAGE ====================
HISTORY_FILE = PROJECT_ROOT / "user_history.json"

def load_history():
    """Load saved profiles without overwriting an invalid file."""
    if not HISTORY_FILE.exists():
        return {"users": {}, "sessions": []}
    with HISTORY_FILE.open("r", encoding="utf-8") as history_file:
        history = json.load(history_file)
    if not isinstance(history, dict) or not isinstance(history.get("users"), dict):
        raise ValueError("The history file does not contain a users object.")
    return history


def save_history(data):
    """Replace the history file after the new contents are written."""
    import tempfile

    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=HISTORY_FILE.parent, delete=False
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            json.dump(data, temporary_file, indent=2, ensure_ascii=False)
            temporary_file.write("\n")
        os.replace(temporary_path, HISTORY_FILE)
    finally:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()


def update_user_history():
    history = load_history()
    profile = st.session_state.profile
    user = history["users"].setdefault(st.session_state.username, {})
    if not isinstance(user, dict):
        raise ValueError("The saved profile is invalid.")
    user.setdefault("first_session", datetime.now().isoformat())
    user.update({
        "total_reflections": profile["reflections"],
        "level": profile["level"],
        "identity": profile["identity"],
        "reflection_history": profile["reflection_history"],
        "milestones": profile["milestones"],
        "last_session": datetime.now().isoformat(),
    })
    save_history(history)

# ==================== BACKGROUND ====================
@st.cache_data
def get_base64_image(image_path):
    try:
        with open(image_path, 'rb') as f:
            return base64.b64encode(f.read()).decode()
    except:
        return None

def set_background():
    bg_path = PROJECT_ROOT / "ai_bg.png"
    if bg_path.exists():
        b64_img = get_base64_image(str(bg_path))
        if b64_img:
            st.markdown(f'''
            <style>
            .stApp {{
                background-image: linear-gradient(rgba(5, 10, 21, 0.7), rgba(5, 10, 21, 0.7)), url("data:image/png;base64,{b64_img}");
                background-size: cover;
                background-attachment: fixed;
                background-position: center;
            }}
            </style>
            ''', unsafe_allow_html=True)

set_background()

# ==================== PREMIUM GLASS UI STYLING ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Rajdhani:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Rajdhani', sans-serif;
    }

    #MainMenu, footer, header, .stDeployButton, [data-testid="stHeader"] {
        visibility: hidden; display: none; height: 0;
    }

    .main .block-container {
        padding-top: 1rem; padding-bottom: 2rem; max-width: 1200px;
    }

    /* GLASS PANEL CONCEPT */
    .st-emotion-cache-12w0y1l {
        background: rgba(10, 20, 35, 0.6) !important;
        backdrop-filter: blur(15px) !important;
        border: 1px solid rgba(0, 212, 255, 0.1) !important;
        border-radius: 20px !important;
        padding: 20px !important;
    }

    /* BRANDING */
    .brand-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid rgba(0, 212, 255, 0.15);
        padding-bottom: 15px;
        margin-bottom: 20px;
    }

    .brand-logo {
        font-size: 2.2rem;
        font-weight: 700;
        color: #00d4ff;
        letter-spacing: 2px;
        text-shadow: 0 0 20px rgba(0, 212, 255, 0.5);
    }

    /* MENTOR MSG */
    .mentor-box {
        background: rgba(0, 212, 255, 0.08);
        border-left: 4px solid #00d4ff;
        border-radius: 4px 20px 20px 4px;
        padding: 22px;
        margin: 10px 0;
        animation: fadeIn 0.5s ease-out;
    }

    .mentor-label {
        font-size: 0.75rem;
        color: #00d4ff;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-bottom: 8px;
    }

    .user-box {
        background: rgba(124, 58, 237, 0.1);
        border-right: 4px solid #7c3aed;
        border-radius: 20px 4px 4px 20px;
        padding: 18px;
        margin: 10px 0;
        text-align: right;
        animation: fadeIn 0.5s ease-out;
    }

    /* BUTTONS */
    .stButton > button {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.2), rgba(124, 58, 237, 0.2)) !important;
        border: 1px solid rgba(0, 212, 255, 0.3) !important;
        color: white !important;
        border-radius: 12px !important;
        padding: 10px 20px !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        transition: 0.3s !important;
    }
    .stButton > button:hover {
        background: rgba(0, 212, 255, 0.3) !important;
        box-shadow: 0 0 20px rgba(0, 212, 255, 0.4) !important;
        transform: translateY(-2px);
    }

    /* INFO SIDEBAR */
    .info-row {
        display: flex;
        justify-content: space-between;
        padding: 10px 0;
        border-bottom: 1px solid rgba(255,255,255,0.05);
        font-size: 0.9rem;
    }
    .info-label { color: rgba(255,255,255,0.5); }
    .info-val { color: #00d4ff; font-weight: 600; }

    /* MILESTONES */
    .milestone-badge {
        background: rgba(255, 215, 0, 0.1);
        border: 1px solid rgba(255, 215, 0, 0.3);
        padding: 12px;
        border-radius: 12px;
        margin-top: 12px;
        font-size: 0.85rem;
        color: #ffd700;
        animation: slideIn 0.5s ease-out;
    }

    @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
    @keyframes slideIn { from { transform: translateX(20px); opacity: 0; } to { transform: translateX(0); opacity: 1; } }
</style>
""", unsafe_allow_html=True)

# ==================== VOICE ENGINES ====================
def speak_browser(text):
    """Client-side TTS via Web Speech API"""
    if not text: return
    safe_text = text.replace('"', '\\"').replace('\n', ' ')
    rate = 1.0
    personality = st.session_state.get("voice_personality", "Mentor (Professional)")
    if "Calm" in personality: rate = 0.85
    elif "Coach" in personality: rate = 1.15
    
    unique_id = hashlib.md5(text.encode()).hexdigest()[:8] + str(int(time.time()))
    st.components.v1.html(f"""
        <!-- {unique_id} -->
        <script>
        function speak() {{
            if ('speechSynthesis' in window) {{
                window.speechSynthesis.cancel();
                var msg = new SpeechSynthesisUtterance("{safe_text}");
                msg.lang = 'en-US';
                msg.rate = {rate};
                window.speechSynthesis.speak(msg);
            }}
        }}
        if (window.speechSynthesis.getVoices().length === 0) {{
            window.speechSynthesis.onvoiceschanged = speak;
        }} else {{
            speak();
        }}
        </script>
    """, height=0)

def listen(timeout=5, phrase_limit=20):
    """Server-side STT via SpeechRecognition"""
    try:
        from backend.voice_engine import listen_now
        result = listen_now(timeout=timeout, phrase_limit=phrase_limit)
        return result if result else ""
    except KeyboardInterrupt:
        return ""
    except Exception as e:
        print(f"Listen error: {e}")
        return ""

# ==================== CACHED RAG ====================
@st.cache_resource
def get_rag():
    """Lazy-load RAG with persistent storage"""
    rag_engine = RAGEngine(
        docs_path=str(PROJECT_ROOT / "hvac_docs"),
        persist_directory=str(PROJECT_ROOT / "data" / "chromadb")
    )
    # Don't initialize here - do it on first use
    return rag_engine

def ensure_rag_initialized():
    """Initialize RAG only when needed"""
    if rag_engine and not rag_engine.is_initialized:
        with st.spinner("Loading knowledge base..."):
            rag_engine.initialize()

# ==================== SESSION STATE ====================
if "onboarded" not in st.session_state:
    st.session_state.onboarded = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "profile" not in st.session_state:
    st.session_state.profile = {
        "reflections": 0,
        "level": "Developing",
        "identity": "HVAC Technician in Training",
        "reflection_history": [0],
        "milestones": [],
        "cross_module_identities": ["HVAC Technician in Training"],  # NEW
        "composite_identity": "HVAC Technician in Training"  # NEW
    }
if "conversation" not in st.session_state:
    st.session_state.conversation = []
if "last_mentor_msg" not in st.session_state:
    st.session_state.last_mentor_msg = ""
if "spoke_last" not in st.session_state:
    st.session_state.spoke_last = False
if "voice_personality" not in st.session_state:
    st.session_state.voice_personality = "Mentor (Professional)"
if "live_listening" not in st.session_state:
    st.session_state.live_listening = False

# Load RAG engine (but don't initialize yet)
try:
    rag_engine = get_rag()
except Exception as e:
    print(f"RAG setup error: {e}")
    rag_engine = None

# ==================== SOCRATIC LOGIC ====================
def get_response(user_input):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key: return "Connect API Key."
    
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    
    context = ""
    if rag_engine:
        ensure_rag_initialized()  # Initialize only on first use
        context = rag_engine.search(user_input, k=3)
    
    system_prompt = f"""
    You are Queriosity, an expert HVAC Socratic mentor.
    ROLE: Guide the learner through HVAC concepts using questions.
    CONTEXT: Use this HVAC domain knowledge: {context}
    METHOD: Socratic. Ask ONE question that helps the user reason.
    CONSTRAINT: Be concise (2-4 sentences). Stay technical.
    USER: {st.session_state.username} | TIER: {st.session_state.profile['level']}
    """
    
    messages = [{"role": "system", "content": system_prompt}]
    for msg in st.session_state.conversation[-7:-1]:
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": user_input})
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.4
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Transmission Error: {e}"

def process_reflection(text):
    if not text or not text.strip(): return
    st.session_state.conversation.append({"role": "user", "content": text})
    st.session_state.profile["reflections"] += 1
    
    ref = st.session_state.profile["reflections"]
    st.session_state.profile["reflection_history"].append(ref)
    
    # Levels
    if ref >= 25: 
        st.session_state.profile["level"] = "Expert"
        st.session_state.profile["identity"] = "Master Technician"
    elif ref >= 10: 
        st.session_state.profile["level"] = "Intermediate"
        st.session_state.profile["identity"] = "Certified Tech"
    
    # Update cross-module identities (can integrate with other modules)
    current_identity = st.session_state.profile["identity"]
    if current_identity not in st.session_state.profile["cross_module_identities"]:
        st.session_state.profile["cross_module_identities"].append(current_identity)
        
    # Milestones
    if ref == 5: st.session_state.profile["milestones"].append("🎯 5 Reflections: Journeyman Start")
    if ref == 15: st.session_state.profile["milestones"].append("🚀 15 Reflections: Professional Grade")
    
    with st.spinner("AI Mentor is analyzing..."):
        ai_resp = get_response(text)
        
    st.session_state.conversation.append({"role": "assistant", "content": ai_resp})
    st.session_state.last_mentor_msg = ai_resp
    st.session_state.spoke_last = False
    try:
        update_user_history()
        st.session_state.pop("history_warning", None)
    except (OSError, ValueError) as error:
        st.session_state.history_warning = f"Could not save progress: {error}"
    st.session_state.input_revision = st.session_state.get("input_revision", 0) + 1
    st.rerun()

# ==================== MAIN UI ====================
def start_session(name):
    """Restore saved progress for a learner when available."""
    name = name.strip().title()
    if not name:
        return
    st.session_state.username = name
    try:
        saved = load_history()["users"].get(name, {})
        if not isinstance(saved, dict):
            raise ValueError("The saved profile is invalid.")
        count = saved.get("total_reflections", 0)
        if not isinstance(count, int) or count < 0:
            raise ValueError("The saved reflection count is invalid.")
        profile = st.session_state.profile
        profile["reflections"] = count
        if count >= 25:
            profile["level"], profile["identity"] = "Expert", "Master Technician"
        elif count >= 10:
            profile["level"], profile["identity"] = "Intermediate", "Certified Tech"
        history = saved.get("reflection_history", [])
        milestones = saved.get("milestones", [])
        profile["reflection_history"] = (
            history if isinstance(history, list) and all(isinstance(n, int) for n in history)
            else list(range(count + 1))
        )
        profile["milestones"] = (
            milestones if isinstance(milestones, list) and all(isinstance(m, str) for m in milestones)
            else []
        )
        profile["cross_module_identities"] = list(dict.fromkeys([
            "HVAC Technician in Training", profile["identity"]
        ]))
    except (OSError, ValueError) as error:
        st.session_state.history_warning = f"Could not load saved progress: {error}"
    st.session_state.onboarded = True
    st.session_state.last_mentor_msg = (
        f"Awaiting your next reflection, {name}. What HVAC topic are we exploring?"
    )
    st.rerun()


def onboarding():
    st.markdown('<div class="brand-logo" style="text-align:center; margin-top:50px;">QUERIOSITY</div>', unsafe_allow_html=True)
    st.markdown('<h3 style="text-align:center; color:rgba(255,255,255,0.7);">HVAC TRAINING LAB</h3>', unsafe_allow_html=True)
    welcome = "Welcome to the Lab. I am your Socratic Mentor. Before we begin, what is your name?"
    st.markdown(f'<div class="mentor-box"><div class="mentor-label">Initializing...</div><p>{welcome}</p></div>', unsafe_allow_html=True)
    if not st.session_state.get("spoke_onboard", False):
        st.session_state.spoke_onboard = True
        speak_browser(welcome)
    name = st.text_input("NAME", placeholder="Enter your name...", label_visibility="collapsed", key="onboard_name")
    col_enter, col_speak = st.columns(2)
    with col_enter:
        if st.button("ENTER LAB", use_container_width=True, key="enter_lab"):
            if name.strip():
                start_session(name)
            else:
                st.info("Enter your name to continue.")
    with col_speak:
        if st.button("SPEAK NAME", use_container_width=True, key="speak_name"):
            with st.spinner("Listening on the server microphone..."):
                spoken = listen()
            if spoken:
                start_session(spoken)
            else:
                st.info("No speech was recognized. Try again or enter your name.")

@st.fragment(run_every=1)
def listen_live():
    st.caption("Live listening is on.")
    spoken = listen(timeout=1)
    if spoken:
        process_reflection(spoken)

def lab():
    p = st.session_state.profile
    if st.session_state.get("history_warning"):
        st.warning(st.session_state.history_warning)
    
    # Layout with sidebar
    col_main, col_stats = st.columns([2.5, 1], gap="medium")
    
    with col_main:
        st.markdown('<div class="brand-header"><div class="brand-logo">QUERIOSITY</div><div style="color:#00d4ff">LIVE</div></div>', unsafe_allow_html=True)
        
        # Personalized Greeting with Time
        from datetime import datetime
        current_time = datetime.now().strftime("%I:%M %p")
        current_date = datetime.now().strftime("%B %d, %Y")
        st.markdown(f'''
        <div style="background: linear-gradient(135deg, rgba(0, 212, 255, 0.1), rgba(124, 58, 237, 0.1)); border-radius: 15px; padding: 20px; margin: 15px 0; text-align: center;">
            <div style="font-size: 1.8rem; font-weight: 700; color: #00d4ff; margin-bottom: 5px;">Hello, {st.session_state.username}! 👋</div>
            <div style="font-size: 0.9rem; color: rgba(255,255,255,0.6);">{current_date} · {current_time}</div>
        </div>
        ''', unsafe_allow_html=True)
        
        # Daily Training Prompt
        daily_prompt = "What HVAC concept, troubleshooting step, or insight did you practice or notice today?"
        st.markdown(f'''
        <div style="background: rgba(0, 212, 255, 0.05); border: 1px solid rgba(0, 212, 255, 0.2); border-radius: 12px; padding: 15px; margin: 15px 0;">
            <div style="font-size: 0.75rem; color: #00d4ff; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 5px;">📋 DAILY TRAINING PROMPT</div>
            <div style="font-size: 0.9rem; color: rgba(255,255,255,0.8);">{daily_prompt}</div>
        </div>
        ''', unsafe_allow_html=True)
        
        if st.button("🔊 HEAR PROMPT", key="hear_prompt", use_container_width=False):
            speak_browser(daily_prompt)
        
        # Mentor Box
        msg = st.session_state.last_mentor_msg
        st.markdown(f'<div class="mentor-box"><div class="mentor-label">🛰️ MENTOR</div><p>{msg}</p></div>', unsafe_allow_html=True)
        
        if not st.session_state.spoke_last:
            st.session_state.spoke_last = True
            speak_browser(msg)
            
        # User Input Area
        user_in = st.text_input("YOUR REFLECTION", placeholder="Type here...", label_visibility="collapsed", key=f"user_reflection_{st.session_state.get('input_revision', 0)}")
        
        bc1, bc2 = st.columns(2)
        with bc1:
            button_label = "LIVE OFF" if st.session_state.live_listening else "LIVE ON"
            if st.button(button_label, use_container_width=True, key="live_toggle"):
                st.session_state.live_listening = not st.session_state.live_listening
                st.rerun()
        with bc2:
            if st.button("⚡ PROCESS", use_container_width=True, key="process_btn") and user_in:
                process_reflection(user_in)

        if st.session_state.live_listening:
            listen_live()

        if st.session_state.conversation:
            with st.expander("Session history"):
                for turn in st.session_state.conversation:
                    speaker = "You" if turn["role"] == "user" else "Mentor"
                    st.write(f"{speaker}: {turn['content']}")

    with col_stats:
        st.markdown('<div class="info-sidebar">', unsafe_allow_html=True)
        st.markdown('<h4>🧬 IDENTITY</h4>', unsafe_allow_html=True)
        st.markdown(f'<p style="color:#00d4ff; font-weight:bold; font-size:1.2rem;">{p["identity"]}</p>', unsafe_allow_html=True)
        
        st.markdown(f'<div class="info-row"><span class="info-label">User</span><span class="info-val">{st.session_state.username}</span></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="info-row"><span class="info-label">Rank</span><span class="info-val">{p["level"]}</span></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="info-row"><span class="info-label">XP</span><span class="info-val">{p["reflections"]*10}</span></div>', unsafe_allow_html=True)
        
        # Cross-Module Composite Identity
        st.markdown('<br><h4>🧩 COMPOSITE IDENTITY</h4>', unsafe_allow_html=True)
        composite = " & ".join(p.get("cross_module_identities", [p["identity"]]))
        st.session_state.profile["composite_identity"] = composite
        st.markdown(f'<p style="color:#7c3aed; font-size:0.85rem;">{composite}</p>', unsafe_allow_html=True)
        
        # Progress Chart
        st.markdown('<br><h4>📊 GROWTH TRACKER</h4>', unsafe_allow_html=True)
        if len(p["reflection_history"]) > 1:
            st.line_chart(p["reflection_history"], height=100)
        
        # Milestones
        if p["milestones"]:
            st.markdown('<br><h4>🏆 MILESTONES</h4>', unsafe_allow_html=True)
            for m in p["milestones"][-3:]:
                st.markdown(f'<div class="milestone-badge">{m}</div>', unsafe_allow_html=True)
        
        # Settings
        st.markdown('<br><h4>⚙️ SETTINGS</h4>', unsafe_allow_html=True)
        st.session_state.voice_personality = st.selectbox("Voice Tone", ["Mentor (Professional)", "Calm (Zen)", "Coach (Energetic)"], key="voice_tone")
        
        # Parent/Mentor Briefing
        st.markdown('<br><h4>👨‍👩‍👧 MENTOR BRIEFING</h4>', unsafe_allow_html=True)
        briefing = f"{st.session_state.username} is developing HVAC reasoning and troubleshooting skills. Current identity: {composite}. Completed {p['reflections']} reflections. Level: {p['level']}. Progress shows consistent growth in hands-on thinking and safety awareness."
        st.markdown(f'<p style="font-size:0.75rem; color:rgba(255,255,255,0.6);">{briefing[:150]}...</p>', unsafe_allow_html=True)
        if st.button("🔊 PLAY BRIEFING", use_container_width=True, key="play_briefing"):
            speak_browser(briefing)
        
        st.markdown('</div>', unsafe_allow_html=True)

if not st.session_state.onboarded:
    onboarding()
else:
    lab()
