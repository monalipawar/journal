"""
OrbitJournal — Cosmic-themed Online Journal
Standalone Streamlit app. Part of the App Universe.

Entries persist locally to JSON. Includes mood tagging, search, and
a simple streak tracker.
"""

import streamlit as st
import json
import os
from datetime import datetime, date

st.set_page_config(page_title="OrbitJournal", page_icon="📓", layout="wide", initial_sidebar_state="expanded")

ENTRIES_FILE = "orbit_journal_entries.json"

THEMES = {
    "Nebula Purple": {"primary": "#a78bfa", "secondary": "#f472b6", "accent": "#818cf8"},
    "Aurora Green":  {"primary": "#34d399", "secondary": "#a3e635", "accent": "#22d3ee"},
    "Solar Flare":   {"primary": "#fb923c", "secondary": "#f87171", "accent": "#fbbf24"},
    "Deep Space":    {"primary": "#60a5fa", "secondary": "#818cf8", "accent": "#38bdf8"},
    "Rose Comet":    {"primary": "#fb7185", "secondary": "#f472b6", "accent": "#e879f9"},
}

MOODS = {"😊 Happy": "#fbbf24", "😌 Calm": "#34d399", "😔 Sad": "#60a5fa",
         "😤 Frustrated": "#f87171", "🤩 Excited": "#f472b6", "😐 Neutral": "#94a3b8",
         "😰 Anxious": "#a78bfa", "🙏 Grateful": "#22d3ee"}

PROMPTS = [
    "What made you smile today?",
    "What's one thing you're grateful for right now?",
    "What's been on your mind lately?",
    "Describe a small win from today.",
    "What do you need more of in your life right now?",
    "Write a letter to your future self.",
    "What's something you're looking forward to?",
]

def load_entries():
    if os.path.exists(ENTRIES_FILE):
        try:
            with open(ENTRIES_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_entries(entries):
    with open(ENTRIES_FILE, "w") as f:
        json.dump(entries, f)

if "entries" not in st.session_state:
    st.session_state.entries = load_entries()
if "theme" not in st.session_state:
    st.session_state.theme = "Nebula Purple"
if "prompt_idx" not in st.session_state:
    st.session_state.prompt_idx = 0

t = THEMES[st.session_state.theme]

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
html, body, [class*="css"] {{ font-family: 'Outfit', sans-serif; }}
.stApp {{ background: radial-gradient(ellipse at top, #1a1333 0%, #0a0715 50%, #050308 100%); background-attachment: fixed; }}
.stApp::before {{
    content: ""; position: fixed; top:0; left:0; width:100%; height:100%;
    background-image: radial-gradient(2px 2px at 20% 30%, white, transparent),
        radial-gradient(2px 2px at 60% 70%, white, transparent),
        radial-gradient(1px 1px at 80% 10%, white, transparent),
        radial-gradient(1px 1px at 40% 90%, white, transparent),
        radial-gradient(1px 1px at 90% 50%, white, transparent);
    background-size: 300px 300px; opacity: 0.4; pointer-events: none; z-index: 0;
}}
h1, h2, h3 {{ color: white !important; font-weight: 700 !important; }}
.hero {{ text-align: center; padding: 1rem 0 0.5rem; }}
.hero h1 {{ font-size: 2.4rem; background: linear-gradient(135deg, {t['primary']}, {t['secondary']});
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; margin-bottom: 0.2rem; }}
.hero p {{ color: rgba(255,255,255,0.6); font-size: 0.95rem; }}
.glass-card {{ background: rgba(255,255,255,0.05); backdrop-filter: blur(12px); border: 1px solid rgba(255,255,255,0.1);
    border-radius: 18px; padding: 1.2rem 1.4rem; margin-bottom: 1rem; }}
.glass-card:hover {{ border-color: {t['primary']}66; }}
.entry-date {{ font-size: 0.8rem; color: {t['primary']}; font-weight: 600; }}
.entry-mood {{ font-size: 0.85rem; margin-bottom: 0.4rem; }}
.entry-text {{ color: rgba(255,255,255,0.85); font-size: 0.92rem; line-height: 1.5; white-space: pre-wrap; }}
.prompt-box {{ background: linear-gradient(135deg, {t['primary']}22, {t['secondary']}18);
    border: 1px solid {t['primary']}44; border-radius: 14px; padding: 0.8rem 1rem; margin-bottom: 1rem;
    color: rgba(255,255,255,0.85); font-style: italic; }}
section[data-testid="stSidebar"] {{ background: rgba(10,7,21,0.9); backdrop-filter: blur(10px); }}
.stTextArea textarea, .stTextInput input, .stSelectbox div[data-baseweb="select"] {{
    background: rgba(255,255,255,0.07) !important; color: white !important; border-radius: 10px !important;
    -webkit-text-fill-color: white !important; }}
.stButton button {{ background: linear-gradient(135deg, {t['primary']}, {t['secondary']}) !important; color: white !important;
    border: none !important; border-radius: 10px !important; font-weight: 600 !important; }}
div[data-testid="stMetricValue"] {{ color: {t['primary']} !important; }}
</style>
""", unsafe_allow_html=True)

def compute_streak(entries):
    if not entries:
        return 0
    dates = sorted(set(datetime.fromisoformat(e["date"]).date() for e in entries), reverse=True)
    streak = 0
    expected = date.today()
    for d in dates:
        if d == expected:
            streak += 1
            expected = date.fromordinal(expected.toordinal() - 1)
        elif d < expected:
            break
    return streak

with st.sidebar:
    st.markdown("### 🎨 Theme")
    st.session_state.theme = st.selectbox("Color theme", list(THEMES.keys()),
                                           index=list(THEMES.keys()).index(st.session_state.theme))
    st.markdown("---")
    streak = compute_streak(st.session_state.entries)
    col_a, col_b = st.columns(2)
    with col_a:
        st.metric("Total entries", len(st.session_state.entries))
    with col_b:
        st.metric("Day streak", streak)
    st.markdown("---")
    st.markdown("### 🔍 Search entries")
    search = st.text_input("Search", placeholder="Search your entries...", label_visibility="collapsed")
    mood_filter = st.multiselect("Filter by mood", list(MOODS.keys()))

st.markdown("""
<div class="hero"><h1>📓 OrbitJournal</h1><p>A quiet space to write, reflect, and track how you're really doing.</p></div>
""", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["✍️ New Entry", "📚 Past Entries"])

with tab1:
    st.markdown(f'<div class="prompt-box">💭 Prompt: {PROMPTS[st.session_state.prompt_idx]}</div>', unsafe_allow_html=True)
    if st.button("🔄 New prompt"):
        st.session_state.prompt_idx = (st.session_state.prompt_idx + 1) % len(PROMPTS)
        st.rerun()

    mood = st.selectbox("How are you feeling?", list(MOODS.keys()))
    entry_text = st.text_area("Your entry", height=250, placeholder="Start writing...", label_visibility="collapsed")

    if st.button("💾 Save Entry", use_container_width=True):
        if entry_text.strip():
            new_entry = {
                "date": datetime.now().isoformat(),
                "mood": mood,
                "text": entry_text.strip(),
            }
            st.session_state.entries.insert(0, new_entry)
            save_entries(st.session_state.entries)
            st.success("Entry saved! 🌌")
            st.rerun()
        else:
            st.warning("Write something before saving.")

with tab2:
    filtered = st.session_state.entries
    if search:
        filtered = [e for e in filtered if search.lower() in e["text"].lower()]
    if mood_filter:
        filtered = [e for e in filtered if e["mood"] in mood_filter]

    if not filtered:
        st.info("No entries yet — write your first one in the 'New Entry' tab!")
    else:
        for i, e in enumerate(filtered):
            try:
                d = datetime.fromisoformat(e["date"]).strftime("%B %d, %Y · %-I:%M %p")
            except Exception:
                d = e["date"]
            st.markdown(f"""
            <div class="glass-card">
                <div class="entry-date">{d}</div>
                <div class="entry-mood">{e['mood']}</div>
                <div class="entry-text">{e['text']}</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("🗑️ Delete", key=f"del_{i}_{e['date']}"):
                st.session_state.entries.remove(e)
                save_entries(st.session_state.entries)
                st.rerun()

st.markdown("---")
st.caption("OrbitJournal · Part of the App Universe · Entries are stored locally in this app's environment.")
