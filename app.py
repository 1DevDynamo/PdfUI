import streamlit as st
from core.pdf_loader import extract_text
from core.chunker import process_document
from core.vectordb import VectorDB
from core.rag import RAG
from core.job_loader import JobDescription
from core.matcher import ResumeMatcher
from core.justification import justify

# --- UI CONFIG ---
st.set_page_config(page_title="TalentMatch AI", layout="wide", page_icon="🚀")

# --- CUSTOM CSS ---
st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"] { overflow: hidden; }
.chat-row { display: flex; margin: 10px 0; width: 100%; }
.user-row { justify-content: flex-end; }
.bot-row { justify-content: flex-start; }
.chat-bubble { padding: 12px 18px; border-radius: 18px; max-width: 75%; font-family: 'Segoe UI', sans-serif; position: relative; }
.user-bubble { background-color: #0066FF; color: white; border-bottom-right-radius: 2px; }
.bot-bubble { background-color: #1c2128; color: #e6edf3; border: 1px solid #30363d; border-bottom-left-radius: 2px; }
.sys-bubble { background-color: #262730; color: #808495; font-size: 0.85em; border-radius: 10px; padding: 5px 15px; margin: 5px auto; width: fit-content; }
[data-testid="stChatInput"] textarea:focus { border-color: #A020F0 !important; box-shadow: 0 0 0 2px rgba(160, 32, 240, 0.5) !important; }
[data-testid="stChatMessage"] { background-color: transparent !important; border: none !important; }
[data-testid="stChatMessageAvatarUser"], [data-testid="stChatMessageAvatarAssistant"] { display: none !important; }
.metric-box { background-color: #0e1117; padding: 8px 15px; border-radius: 10px; border: 1px solid #0066FF; margin-bottom: 10px; display: inline-block; }
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE ---
for key, default in {
    "messages": [],
    "rag": None,
    "resume_text": None,
    "matcher": None,
    "last_uploaded": None
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# --- SIDEBAR ---
with st.sidebar:
    st.title("🛠️ Tools")
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.last_uploaded = None
        st.rerun()
    st.markdown("---")
    with st.expander("📌 Usage Tips", expanded=True):
        st.info(
            "Ensure your JD (JSON) has 'required_skills' and 'job_title' keys to avoid 0% scores."
        )

# --- HEADER ---
st.title("🚀 TalentMatch AI")
st.caption("Advanced RAG Resume Analyzer | Tech & Innovation Suite")

# --- CHAT AREA ---
chat_area = st.container(height=450, border=False)
with chat_area:
    for role, msg in st.session_state.messages:
        if role == "user":
            st.markdown(
                f'<div class="chat-row user-row"><div class="chat-bubble user-bubble">{msg}</div></div>',
                unsafe_allow_html=True
            )
        elif role == "system":
            st.markdown(f'<div class="sys-bubble">{msg}</div>', unsafe_allow_html=True)
        else:
            if isinstance(msg, dict):
                # FIXED HTML: Removed stray closing tags and cleaned up string formatting
                html_content = f'''
                <div class="chat-row bot-row">
                    <div class="chat-bubble bot-bubble">
                        <div class="metric-box">
                            <span style="color:#0066FF; font-size: 0.8em; font-weight: bold;">MATCH SCORE</span><br>
                            <span style="font-size: 1.5em; font-weight: bold; color: white;">{msg["score"]}%</span>
                        </div>
                        <div style="margin-top: 5px;">{msg["text"]}</div>
                    </div>
                </div>'''
                st.markdown(html_content, unsafe_allow_html=True)
            else:
                st.markdown(
                    f'<div class="chat-row bot-row"><div class="chat-bubble bot-bubble">{msg}</div></div>',
                    unsafe_allow_html=True
                )

# --- FIXED FOOTER DOCK ---
st.markdown("---")
dock_col, jd_col, res_col = st.columns([5, 1, 1])
with jd_col:
    with st.popover("💼 JD", use_container_width=True):
        jd_file = st.file_uploader("Upload JD", type=["pdf", "json"])
        if jd_file:
            jd_obj = JobDescription(jd_file)
            st.session_state.matcher = ResumeMatcher(jd_obj)
            # Debug Toast to see if JD is empty
            if not getattr(jd_obj, 'required_skills', None):
                st.warning("JD parsed but 'required_skills' is empty!")
            st.toast("Job Description Synced", icon="🎯")
with res_col:
    with st.popover("📄 CV", use_container_width=True):
        res_file = st.file_uploader("Upload CV", type=["pdf", "txt"])
        if res_file and res_file.name != st.session_state.last_uploaded:
            with st.spinner("Processing..."):
                text = extract_text(res_file)
                st.session_state.resume_text = text
                db = VectorDB()
                db.reset()
                db.add_chunks(process_document(text))
                st.session_state.rag = RAG()
                st.session_state.last_uploaded = res_file.name
                st.session_state.messages.append(
                    ("system", f"📂 New resume loaded: {res_file.name}")
                )
                st.toast("CV Processed", icon="✅")
                st.rerun()

# --- USER INPUT ---
user_input = st.chat_input("Ask about the resume...")
if user_input:
    st.session_state.messages.append(("user", user_input))

    # Matching Logic
    if any(k in user_input.lower() for k in ["fit", "match", "score", "eligible"]) and st.session_state.matcher:
        if st.session_state.resume_text:
            scores = st.session_state.matcher.final_score(st.session_state.resume_text)
            ans = justify(st.session_state.matcher.jd, st.session_state.resume_text, scores)
            # Ensure score is a number and not 0 due to missing JD data
            score_val = scores.get('total', 0) if isinstance(scores, dict) else 0
            st.session_state.messages.append(("assistant", {"score": score_val, "text": ans}))
        else:
            st.session_state.messages.append(("assistant", "Please upload a resume first!"))
    # Fallback to RAG
    elif st.session_state.rag:
        ans = st.session_state.rag.answer(user_input, st.session_state.messages)
        st.session_state.messages.append(("assistant", ans))

    st.rerun()
