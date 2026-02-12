import streamlit as st
from core.pdf_loader import extract_text
from core.chunker import process_document
from core.vectordb import VectorDB
from core.rag import RAG

# ATS imports (IMPORTANT: job_loader, not jobdescrp)
from core.job_loader import JobDescription
from core.matcher import ResumeMatcher
from core.eligibility import check_eligibility
from core.justification import justify

st.set_page_config(page_title="RAG Resume Evaluator", layout="wide")
st.title("📄 Resume RAG + Job Matching System")

# ---------------- Session State ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []

if "rag" not in st.session_state:
    st.session_state.rag = None

if "resume_text" not in st.session_state:
    st.session_state.resume_text = None

if "matcher" not in st.session_state:
    st.session_state.matcher = None

# ---------------- Sidebar (Job Description) ----------------
st.sidebar.title("Job Description")
jd_file = st.sidebar.file_uploader(
    "Upload Job Description (JSON or PDF)",
    type=["json", "pdf"]
)

if jd_file:
    jd = JobDescription(jd_file)
    st.session_state.matcher = ResumeMatcher(jd)
    st.sidebar.success("Job description loaded")

# ---------------- Resume Upload ----------------
uploaded_file = st.file_uploader(
    "Upload Resume (PDF or TXT)",
    type=["pdf", "txt"]
)

if uploaded_file:
    if (
        "last_uploaded" not in st.session_state
        or st.session_state.last_uploaded != uploaded_file.name
    ):
        with st.spinner("Processing resume..."):
            text = extract_text(uploaded_file)
            st.session_state.resume_text = text

            chunks = process_document(text)

            db = VectorDB()
            db.reset()
            db.add_chunks(chunks)

            st.session_state.rag = RAG()
            st.session_state.last_uploaded = uploaded_file.name

            st.session_state.messages.append((
                "system",
                f"📂 New resume loaded: {uploaded_file.name}"
            ))

            st.success(f"Loaded {len(chunks)} chunks")

# ---------------- Chat + Routing ----------------
st.subheader("💬 Chat with Resume")

for role, msg in st.session_state.messages:
    if role == "system":
        st.markdown(
            f"<hr><div style='text-align:right;color:#aaa'>{msg}</div>",
            unsafe_allow_html=True
        )
    else:
        with st.chat_message(role):
            st.write(msg)

if st.session_state.rag:
    user_input = st.chat_input("Ask something about the resume or job")

    if user_input:
        st.session_state.messages.append(("user", user_input))

        with st.chat_message("assistant"):

            # ---------- ROUTER ----------
            if (
                st.session_state.matcher
                and any(k in user_input.lower()
                        for k in [
                            "fit", "eligible", "job", "suitable",
                            "why", "hire", "select", "reject"
                        ])
            ):
                scores = st.session_state.matcher.final_score(
                    st.session_state.resume_text
                )

                answer = justify(
                    st.session_state.matcher.jd,
                    st.session_state.resume_text,
                    scores
                )
            else:
                answer = st.session_state.rag.answer(
                    user_input,
                    st.session_state.messages
                )
            # ----------------------------

            st.write(answer)

        st.session_state.messages.append(("assistant", answer))
else:
    st.info("Upload a resume to start.")
