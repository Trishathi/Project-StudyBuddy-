#sb_single_final.py
"""
AI Study Buddy: All-in-One Application
This is the final, complete Python script. It integrates all
features including a modular structure, enhanced UI/UX with a
new color palette and font size adjustment, and a full learning history log.
"""

import os
import json
import requests
import time
import hashlib
from typing import Optional, Dict, Any, List
import uuid
import streamlit as st
from datetime import datetime

# -------------------------
# Config & Schemas (Centralized)
# -------------------------
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    st.warning("GEMINI_API_KEY is not set. Set the GEMINI_API_KEY environment variable before using AI features.")

MODEL_TEXT = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-preview-05-20")
BASE_URL = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/models/")

MCQ_SCHEMA = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "question": {"type": "STRING"},
            "topic": {"type": "STRING"},
            "options": {"type": "ARRAY", "items": {"type": "STRING"}},
            "correct_index": {"type": "NUMBER"},
            "explanation": {"type": "STRING"}
        },
        "required": ["question", "topic", "options", "correct_index", "explanation"]
    }
}

FLASHCARD_SCHEMA = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "type": {"type": "STRING", "default": "flashcard"},
            "topic": {"type": "STRING"},
            "content": {"type": "STRING"},
            "reveal": {"type": "STRING"}
        },
        "required": ["topic", "content", "reveal"]
    }
}

# -------------------------
# Helper: Safe API Call
# -------------------------
def fetch_with_backoff(model: str, payload: Dict[str, Any], max_retries: int = 3) -> Optional[Dict[str, Any]]:
    if not API_KEY:
        st.error("No API key configured. Set GEMINI_API_KEY in environment.")
        return None

    url = f"{BASE_URL}{model}:generateContent?key={API_KEY}"
    for attempt in range(max_retries):
        try:
            headers = {'Content-Type': 'application/json'}
            response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=20)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            st.error(f"HTTP Error: {getattr(e.response, 'status_code', 'unknown')}. Details: {getattr(e.response, 'text', str(e))}")
            return None
        except requests.exceptions.RequestException as e:
            if attempt < max_retries - 1:
                delay = (2 ** attempt) + (time.time() % 1)
                time.sleep(delay)
            else:
                st.error(f"Failed to contact AI service after {max_retries} attempts. Last error: {e}")
                return None
    return None

def call_gemini(user_query: str, system_prompt: str, use_grounding: bool, generation_config: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    contents = [{"parts": [{"text": user_query}]}]
    payload = {
        "contents": contents,
        "systemInstruction": {"parts": [{"text": system_prompt}]},
    }
    if use_grounding:
        payload["tools"] = [{"google_search": {}}]
    if generation_config:
        payload["generationConfig"] = generation_config

    result = fetch_with_backoff(MODEL_TEXT, payload)
    if not result:
        return None

    try:
        candidates = result.get("candidates") or []
        if not candidates:
            return {"text": json.dumps(result)}
        candidate = candidates[0]
        text = candidate["content"].get("parts", [{}])[0].get("text", "")
        sources = []
        g = candidate.get("groundingMetadata", {}) or {}
        for attr in g.get("groundingAttributions", []) or []:
            web = attr.get("web", {}) or {}
            if web.get("uri") and web.get("title"):
                sources.append({"uri": web["uri"], "title": web["title"]})
        return {"text": text, "sources": sources}
    except Exception as e:
        st.error(f"Error processing AI response: {e}. Raw data: {json.dumps(result)}")
        return {"text": json.dumps(result)}

# -------------------------
# Session State Management
# -------------------------
def initialize_session_state():
    """Initializes all necessary session state variables."""
    if 'difficulty_level' not in st.session_state:
        st.session_state.difficulty_level = 'Intermediate (Textbook Style)'
    if 'flashcard_review_data' not in st.session_state:
        st.session_state.flashcard_review_data = {}
    if 'mcq_quiz_data' not in st.session_state:
        st.session_state.mcq_quiz_data = None
    if 'mcq_user_answers' not in st.session_state:
        st.session_state.mcq_user_answers = {}
    if 'flashcard_data' not in st.session_state:
        st.session_state.flashcard_data = []
    if 'notes_history' not in st.session_state:
        st.session_state.notes_history = []
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'current_chat_session' not in st.session_state:
        st.session_state.current_chat_session = []
    if 'font_size' not in st.session_state:
        st.session_state.font_size = 16
    if 'quiz_input_key' not in st.session_state:
        st.session_state.quiz_input_key = 0

def update_review_data(item_id: str, performance: str):
    """Server-side recording of flashcard review."""
    st.session_state.flashcard_review_data[item_id] = {
        "performance": performance,
        "timestamp": time.time()
    }
    st.toast(f"Flashcard marked as '{performance}'!", icon="👍")

def get_flashcards_for_review():
    """Returns a list of flashcards that need to be reviewed (marked as 'Hard' or new)."""
    if not st.session_state.flashcard_data:
        return []
    
    review_list = []
    for card in st.session_state.flashcard_data:
        card_id = f"card_{str(uuid.uuid5(uuid.NAMESPACE_URL, card['content']))[:8]}"
        performance = st.session_state.flashcard_review_data.get(card_id, {}).get("performance")
        if performance == "Hard" or performance is None:
            review_list.append(card)
    
    return review_list

# -------------------------
# UI Components
# -------------------------
def apply_custom_styles():
    font_size = st.session_state.font_size
    st.markdown(f"""
    <style>
        html, body, [class*="st-emotion"] {{
            font-size: {font_size}px;
        }}
        .stApp {{
            background-color: #0d1117;
            color: #c9d1d9;
        }}
        .stApp h1, .stApp h2, .stApp h3 {{
            color: #58a6ff;
        }}
        .stApp a {{
            color: #58a6ff;
        }}
        /* Specificity for widgets to ensure font size changes */
        .stButton button, .stTextInput > div > div > input, .stTextArea > div > div > textarea, .stSelectbox > div > label, .stRadio > div > label, .st-bh {{
            font-size: {font_size}px !important;
        }}
        .quiz-feedback-correct {{
            border-color: #10b981;
            background-color: #d1fae5;
            padding: 1rem;
            border-radius: 0.5rem;
            text-align: center;
            color: black;
        }}
        .quiz-feedback-incorrect {{
            border-color: #ef4444;
            background-color: #fee2e2;
            padding: 1rem;
            border-radius: 0.5rem;
            text-align: center;
            color: black;
        }}
    </style>
    """, unsafe_allow_html=True)


def render_mcq_quiz(quiz_data: List[Dict[str, Any]]):
    """Renders the MCQ quiz and handles answer submission."""
    st.subheader("Quiz Questions")
    
    with st.form(key="mcq_quiz_form"):
        for i, item in enumerate(quiz_data):
            st.markdown(f"**Question {i+1}:** {item['question']}")
            selected_option = st.radio(
                "Choose one:",
                options=item['options'],
                key=f"mcq_{i}",
                label_visibility="collapsed"
            )
            st.session_state.mcq_user_answers[i] = item['options'].index(selected_option)
            st.markdown("---")
        
        submit_button = st.form_submit_button("Submit Quiz")
        
    if submit_button:
        total_correct = 0
        total_questions = len(quiz_data)
        st.subheader("Quiz Results")
        
        for i, item in enumerate(quiz_data):
            selected_index = st.session_state.mcq_user_answers.get(i)
            correct_index = item['correct_index']
            
            if selected_index == correct_index:
                total_correct += 1
                st.markdown(f"<div class='quiz-feedback-correct'>✅ Correct<br>_{item.get('explanation', '')}_</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='quiz-feedback-incorrect'>❌ Incorrect<br>The correct answer was: {item['options'][correct_index]}<br>_{item.get('explanation', '')}_</div>", unsafe_allow_html=True)
            st.markdown("---")
        
        st.subheader("Quiz Complete!")
        st.success(f"You scored **{total_correct} / {total_questions}**.")

def render_flip_flashcards(flashcards: List[Dict[str, Any]]):
    """Renders a set of flip flashcards with performance tracking buttons."""
    st.markdown("""
<style>
/* --- Flashcard grid layout --- */
.flip-container {
  display: flex;
  flex-wrap: wrap;             /* allow multiple per row */
  justify-content: center;     /* center cards in each row */
  gap: 20px;                   /* space between cards */
  margin-top: 10px;
}

/* --- Each flip card box --- */
.flip-card {
  background-color: transparent;
  width: 280px;                /* card width (2–3 per row depending on screen) */
  height: 200px;               /* fixed height */
  perspective: 1000px;         /* enable 3D flip */
}

/* --- Inner rotating layer --- */
.flip-card-inner {
  position: relative;
  width: 100%;
  height: 100%;
  text-align: center;
  transition: transform 0.8s;
  transform-style: preserve-3d;
  border-radius: 15px;
  box-shadow: 0 4px 10px rgba(0,0,0,0.1);
}

.flip-card:hover .flip-card-inner {
  transform: rotateY(180deg);
}

/* --- Front and back faces --- */
.flip-card-front, .flip-card-back {
  position: absolute;
  width: 100%;
  height: 100%;
  backface-visibility: hidden;
  border-radius: 15px;
  padding: 16px;
  box-sizing: border-box;
  overflow-y: auto;            /* ✅ scroll if text too long */
}

.flip-card-front {
  background-color: ##010409;
  color: ##c9d1d9;
  box-shadow: 0 0 10px rgba(88, 166, 255, 0.5);
  font-weight: bold;
}

.flip-card-back {
  background-color: ##010409;
  color: ##c9d1d9;
  box-shadow: 0 0 10px rgba(88, 166, 255, 0.5);
  transform: rotateY(180deg);
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
""", unsafe_allow_html=True)

    st.markdown("<div style='display:flex;flex-wrap:wrap;justify-content:center;'>", unsafe_allow_html=True)
    for card in flashcards:
        card_id = f"card_{str(uuid.uuid5(uuid.NAMESPACE_URL, card['content']))[:8]}"
        
        st.markdown(f"""
        <div class="flip-card">
          <div class="flip-card-inner">
            <div class="flip-card-front">
              <div><b>{card.get('topic', 'General')}</b><br><br>{card.get('content', 'No question')}</div>
            </div>
            <div class="flip-card-back">
              <div>{card.get('reveal', 'No answer')}</div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
    


# -------------------------
# Main App (Centralized)
# -------------------------
def main():
    st.set_page_config(page_title="AI Study Buddy", layout="wide")
    initialize_session_state()
    apply_custom_styles()

    st.title("🧠 AI Study Buddy: Personalized Learning")
    st.markdown("---")

    with st.sidebar:
        st.header("⚙️ Settings")
        st.session_state.font_size = st.select_slider("Adjust Font Size", options=[14, 16, 18, 20], value=st.session_state.font_size, key="font_size_slider")
        st.session_state.difficulty_level = st.selectbox(
            "Learning Level", options=['Beginner (Simple Terms)', 'Intermediate (Textbook Style)', 'Advanced (Critical Thinking)'],
            index=1, key="diff_level_select")
        st.markdown("---")
        st.subheader("Progress Summary")
        review_count = len(get_flashcards_for_review())
        if review_count > 0:
            st.warning(f"You have {review_count} flashcards to review!")
        else:
            st.success("You are all caught up on your flashcard reviews!")
        st.markdown("---")
        if st.button("Clear All Data", help="This will clear all notes, quizzes, and flashcard data."):
            st.session_state.clear()
            initialize_session_state()
            st.experimental_rerun()

    tab_titles = ["1. Quick Notes 📝", "2. Explain & Summarize 💡", "3. Adaptive Quiz ❓", "4. Flashcards 🃏", "5. Chat with AI Buddy 🤖", "6. Learning Log 📚"]
    tabs = st.tabs(tab_titles)
    tab_notes, tab_explain, tab_quiz, tab_flashcards, tab_chat, tab_history = tabs

    # Tab 1: Quick Notes
    with tab_notes:
        st.header("Generate Quick Notes")
        topic_input = st.text_input("Enter topic:", key="notes_topic_input", placeholder="Photosynthesis, Neural Networks...")
        if st.button("Generate Short Notes"):
            if not topic_input:
                st.error("Please enter a topic.")
            else:
                with st.spinner("Generating notes..."):
                    system_prompt = f"You are an excellent teacher. Generate 5-7 concise, informative bullet points that summarize the key information for: {topic_input}. Level: {st.session_state.difficulty_level}. Use clear and simple language, suitable for quick study notes. Respond only with the notes in a markdown list format, using headings where appropriate."
                    resp = call_gemini(f"Generate short study notes on the topic: {topic_input}", system_prompt, use_grounding=True)
                    if resp and resp.get("text"):
                        st.session_state.last_notes = resp['text']
                        st.session_state.notes_history.append({
                            "topic": topic_input,
                            "content": resp['text'],
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        })
                        st.subheader("Generated Notes")
                        st.markdown(resp['text'])
                        if resp.get("sources"):
                            st.caption("Sources:")
                            for s in resp['sources']:
                                st.markdown(f"[{s['title']}]({s['uri']})")
                    else:
                        st.error("Notes generation failed. Please check the API key.")

    # Tab 2: Explain & Summarize
    with tab_explain:
        st.header("Explain & Summarize")
        study_input_text = st.text_area("Paste material:", height=200, key="explain_study_input")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Explain Simply"):
                if not study_input_text:
                    st.error("Paste study material first.")
                else:
                    with st.spinner("Generating explanation..."):
                        system_prompt = f"You are a friendly, patient, and knowledgeable study buddy. Explain the user's provided topic or notes in simple, clear terms suitable  for a {st.session_state.difficulty_level} student.. Use analogies if helpful. Respond directly with the explanation in markdown format."
                        resp = call_gemini(f"Explain: {study_input_text}", system_prompt, use_grounding=True)
                        if resp and resp.get("text"):
                            st.subheader("Simple Explanation")
                            st.markdown(resp['text'])
        with col2:
            if st.button("Summarize Notes"):
                if not study_input_text:
                    st.error("Paste study material first.")
                else:
                    with st.spinner("Generating summary..."):
                        system_prompt = "You are a meticulous study assistant. Summarize the user's provided notes into a maximum of 4 concise bullet points. Focus only on the main ideas. Respond only with the summary in markdown list format."
                        resp = call_gemini(f"Summarize: {study_input_text}", system_prompt, use_grounding=False)
                        if resp and resp.get("text"):
                            st.subheader("Summary")
                            st.markdown(resp['text'])

    # Tab 3: Adaptive Quiz
    with tab_quiz:
        st.header("Adaptive Quiz Generator (5 MCQs)")
        quiz_study_input = st.text_area("Paste chapter/content:", height=200, key="quiz_study_input")
        if st.button("Generate Adaptive Quiz"):
            if not quiz_study_input:
                st.error("Paste content first.")
            else:
                with st.spinner("Generating quiz..."):
                    system_prompt = (
                        f"Create exactly 5 MCQs for level {st.session_state.difficulty_level}. "
                        f"Include 4 options each and a one-sentence explanation. Return JSON per schema."
                    )
                    generation_config = {"responseMimeType": "application/json", "responseSchema": MCQ_SCHEMA}
                    resp = call_gemini(f"Generate 5 MCQs from: {quiz_study_input}", system_prompt, use_grounding=False, generation_config=generation_config)
                    if resp and resp.get("text"):
                        try:
                            st.session_state.mcq_quiz_data = json.loads(resp['text'])
                            st.session_state.mcq_user_answers = {}
                        except json.JSONDecodeError:
                            st.error("Failed to parse quiz JSON. Please try again.")
                            st.code(resp['text'])
                    else:
                        st.error("Quiz generation failed.")
        
        if st.session_state.mcq_quiz_data:
            render_mcq_quiz(st.session_state.mcq_quiz_data)


    # Tab 4: Flashcards
    with tab_flashcards:
        st.header("Flashcards")
        flashcard_input = st.text_area("Paste material to convert to flashcards:", height=150, key="flashcard_input")
        if st.button("Generate Flashcards from Notes"):
            if not flashcard_input:
                st.error("Please provide some notes or text.")
            else:
                with st.spinner("Generating flashcards..."):
                    system_prompt = "Convert the input into a set of 5 flashcards. Return JSON matching the schema."
                    generation_config = {"responseMimeType": "application/json", "responseSchema": FLASHCARD_SCHEMA}
                    resp = call_gemini(f"Generate flashcards from: {flashcard_input}", system_prompt, use_grounding=False, generation_config=generation_config)
                    if resp and resp.get("text"):
                        try:
                            st.session_state.flashcard_data = json.loads(resp['text'])
                            st.success("Flashcards generated!")
                        except json.JSONDecodeError:
                            st.error("Failed to parse flashcard JSON.")
        
        if st.session_state.flashcard_data:
            st.subheader("Review Session")
            review_cards = get_flashcards_for_review()
            if not review_cards:
                st.info("You are all caught up on your flashcard reviews! All cards are marked 'Easy' or 'Medium'.")
            else:
                render_flip_flashcards(review_cards)

    # Tab 5: Chat with AI Buddy
    with tab_chat:
        st.header("Chat with your AI Buddy")
        
        for message in st.session_state.current_chat_session:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        if prompt := st.chat_input("Ask a question about your study material..."):
            st.session_state.current_chat_session.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    system_prompt = f"You are a helpful study buddy. Answer questions clearly and concisely. The student's learning level is: {st.session_state.difficulty_level}."
                    ai_response = call_gemini(prompt, system_prompt, use_grounding=True)
                    if ai_response and ai_response.get("text"):
                        st.markdown(ai_response['text'])
                        st.session_state.current_chat_session.append({"role": "assistant", "content": ai_response['text']})
                    else:
                        st.error("Failed to get a response.")
        
        if st.session_state.current_chat_session:
            if st.button("Save Chat Session"):
                st.session_state.chat_history.append({
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "session": st.session_state.current_chat_session
                })
                st.session_state.current_chat_session = []
                st.success("Chat session saved to Learning Log!")

    # Tab 6: Learning Log
    with tab_history:
        st.header("Your Learning Log")
        
        st.subheader("Quick Notes History")
        if st.session_state.notes_history:
            for note in st.session_state.notes_history:
                with st.expander(f"Notes on: {note['topic']} ({note['timestamp']})"):
                    st.markdown(note['content'])
        else:
            st.info("No notes saved yet. Generate some in the 'Quick Notes' tab!")
        
        st.markdown("---")
        
        st.subheader("Chat History")
        if st.session_state.chat_history:
            for i, chat_session in enumerate(st.session_state.chat_history):
                session_start = chat_session['session'][0]['content'][:50] + "..."
                with st.expander(f"Chat Session {i+1} ({chat_session['timestamp']})"):
                    for message in chat_session['session']:
                        with st.chat_message(message["role"]):
                            st.markdown(message["content"])
        else:
            st.info("No chat sessions saved yet. Start a conversation in the 'Chat with AI Buddy' tab and save it!")

if __name__ == "__main__":
    main()


