"""Pure-Python AI Portfolio Website built with Streamlit + FastAPI."""

import os
from pathlib import Path
import time

import httpx
import streamlit as st

from portfolio_data import (
    CANDIDATE,
    FOLLOW_UP_SUGGESTIONS,
    SAMPLE_JDS,
    STARTER_PROMPTS,
    VISITOR_ROLES,
)

API_BASE = os.getenv("HIREMEAI_API_URL", "http://127.0.0.1:8000").rstrip("/")
RESUME_PDF_PATH = Path(__file__).resolve().parent.parent / "backend" / "my_resume.pdf"

st.set_page_config(
    page_title="Adnan Sarwar — AI Portfolio Assistant",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)


def check_backend_health() -> dict:
    """Check whether FastAPI and Groq API key are available."""
    try:
        resp = httpx.get(f"{API_BASE}/health", timeout=2.5)
        if resp.status_code == 200:
            data = resp.json()
            return {
                "ok": data.get("status") == "ok",
                "groq_configured": bool(data.get("groq_configured")),
            }
    except Exception:
        pass
    return {"ok": False, "groq_configured": False}


def ask_backend(question: str, history: list[dict], visitor_role: str) -> str:
    """Send a question and conversation history to the FastAPI /chat endpoint."""
    payload = {
        "question": question,
        "history": history,
        "visitor_role": visitor_role,
    }
    resp = httpx.post(f"{API_BASE}/chat", json=payload, timeout=45.0)
    if resp.status_code != 200:
        detail = f"Backend returned status {resp.status_code}"
        try:
            err = resp.json()
            if isinstance(err, dict) and err.get("detail"):
                detail = err["detail"]
        except Exception:
            pass
        raise RuntimeError(detail)
    data = resp.json()
    return data.get("answer", "No response received from the AI assistant.")


def stream_text(text: str):
    """Yield words smoothly to give a responsive generative-AI typing feel."""
    for word in text.split(" "):
        yield word + " "
        time.sleep(0.012)


def queue_question(question: str):
    """Queue a question from buttons/cards so it is processed on rerun."""
    st.session_state.pending_question = question


@st.dialog("Job Description Fit Analyzer")
def open_jd_match_dialog():
    st.caption("Paste a role description to get an honest, resume-backed fit evaluation.")

    sample_cols = st.columns(len(SAMPLE_JDS))
    for idx, (label, text) in enumerate(SAMPLE_JDS.items()):
        if sample_cols[idx].button(f"Try: {label}", use_container_width=True):
            st.session_state.jd_draft = text

    jd_text = st.text_area(
        "Job Description",
        value=st.session_state.get("jd_draft", ""),
        height=170,
        placeholder="Paste job requirements, tech stack, or role description here...",
    )
    st.session_state.jd_draft = jd_text

    if st.button("Analyze Candidate Fit", type="primary", use_container_width=True, disabled=not jd_text.strip()):
        prompt = (
            "Evaluate how well Adnan Sarwar matches the following Job Description using ONLY "
            "facts from his resume. Structure the answer with: 1) Overall Match Summary, "
            "2) Matching Skills & Projects, and 3) Honest Gaps / Things Not Listed on Resume."
            f"\n\nJob Description:\n{jd_text.strip()}"
        )
        st.session_state.jd_draft = ""
        queue_question(prompt)
        st.rerun()


def init_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "visitor_role" not in st.session_state:
        st.session_state.visitor_role = VISITOR_ROLES[0]
    if "pending_question" not in st.session_state:
        st.session_state.pending_question = None


def render_sidebar():
    with st.sidebar:
        st.markdown(f"### ✨ {CANDIDATE['name']}")
        st.caption(f"**{CANDIDATE['headline']}**  \n{CANDIDATE['location']}")
        st.success(CANDIDATE["availability"], icon="🟢")

        # Quick Metrics Grid
        col1, col2 = st.columns(2)
        col1.metric("DSA Solved", CANDIDATE["highlights"][0]["value"])
        col2.metric("B.Tech CGPA", CANDIDATE["highlights"][1]["value"])
        col3, col4 = st.columns(2)
        col3.metric("API Latency", CANDIDATE["highlights"][2]["value"])
        col4.metric("Time Saved", CANDIDATE["highlights"][3]["value"])

        # Top Action Buttons
        btn_col1, btn_col2 = st.columns(2)
        if btn_col1.button("➕ New Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.pending_question = None
            st.rerun()
        if btn_col2.button("🎯 Match JD", use_container_width=True, type="primary"):
            open_jd_match_dialog()

        if RESUME_PDF_PATH.exists():
            pdf_bytes = RESUME_PDF_PATH.read_bytes()
            st.download_button(
                label="📄 Download Resume PDF",
                data=pdf_bytes,
                file_name="Adnan_Sarwar_Resume.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

        st.divider()

        # Visitor Perspective Switcher
        st.session_state.visitor_role = st.radio(
            "Tailor AI Answers For:",
            options=VISITOR_ROLES,
            index=VISITOR_ROLES.index(st.session_state.visitor_role),
            horizontal=False,
        )

        st.divider()

        # Interactive Portfolio Explorer
        tab_projects, tab_skills, tab_bg = st.tabs(["Projects", "Skills", "Edu & Certs"])

        with tab_projects:
            for proj in CANDIDATE["projects"]:
                with st.container(border=True):
                    st.markdown(f"**{proj['title']}**")
                    st.caption(f"{proj['badge']} • {proj['period']}")
                    st.write(proj["impact"])
                    st.caption("Stack: " + ", ".join(proj["stack"]))
                    if st.button(f"Ask AI about {proj['title']}", key=f"proj_{proj['id']}", use_container_width=True):
                        queue_question(proj["prompt"])
                        st.rerun()

        with tab_skills:
            for group in CANDIDATE["skills"]:
                with st.container(border=True):
                    st.markdown(f"**{group['category']}**")
                    st.write(", ".join(group["items"]))
                    if st.button(
                        f"Ask about {group['category']}",
                        key=f"skill_{group['category']}",
                        use_container_width=True,
                    ):
                        queue_question(
                            f"What is Adnan's hands-on experience with {group['category']} "
                            f"({', '.join(group['items'])})?"
                        )
                        st.rerun()

        with tab_bg:
            st.markdown("**Education**")
            for edu in CANDIDATE["education"]:
                with st.container(border=True):
                    st.markdown(f"**{edu['degree']}**")
                    st.caption(edu["institution"])
                    st.write(f"{edu['score']} • {edu['period']}")

            st.markdown("**Certifications**")
            for cert in CANDIDATE["certifications"]:
                st.markdown(f"- **{cert['title']}** — {cert['issuer']} ({cert['date']})")

        st.divider()
        st.markdown(
            f"📧 [{CANDIDATE['email']}](mailto:{CANDIDATE['email']})  \n"
            f"🐙 [GitHub]({CANDIDATE['github']}) • 💼 [LinkedIn]({CANDIDATE['linkedin']})"
        )


def render_welcome():
    st.markdown(f"## Meet {CANDIDATE['name']} — AI Portfolio Assistant")
    st.write(
        f"Currently viewing in **{st.session_state.visitor_role}** mode. "
        "Ask anything about Adnan's projects, full-stack engineering skills, CS fundamentals, "
        "or role fit—every reply is grounded strictly in his resume."
    )

    # 3 Spotlight Cards
    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.markdown("#### 🧠 AI SEO Analyser")
            st.write("MERN + Gemini AI + Browserbase automation for real-time SEO insights.")
            if st.button("Explore Project", key="spot_seo", use_container_width=True):
                queue_question(CANDIDATE["projects"][0]["prompt"])
                st.rerun()
    with c2:
        with st.container(border=True):
            st.markdown("#### 📄 AI Resume Builder")
            st.write("Cut resume creation time by 70% with sub-300ms APIs & PDF export.")
            if st.button("Explore Project", key="spot_resume", use_container_width=True):
                queue_question(CANDIDATE["projects"][1]["prompt"])
                st.rerun()
    with c3:
        with st.container(border=True):
            st.markdown("#### 🎯 Paste a Job Description")
            st.write("Instant AI fit evaluation mapping your role requirements to Adnan's resume.")
            if st.button("Analyze Fit", key="spot_jd", type="primary", use_container_width=True):
                open_jd_match_dialog()

    st.markdown("#### Popular recruiter questions")
    q_cols = st.columns(2)
    for idx, item in enumerate(STARTER_PROMPTS):
        with q_cols[idx % 2]:
            with st.container(border=True):
                st.markdown(f"**{item['title']}**")
                st.caption(item["subtitle"])
                if st.button("Ask AI →", key=f"starter_{idx}", use_container_width=True):
                    queue_question(item["prompt"])
                    st.rerun()


def process_user_question(question: str):
    """Append user message, call FastAPI backend, and store assistant reply."""
    history_payload = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages
        if not m.get("is_error")
    ]

    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Reviewing Adnan's resume..."):
            try:
                answer = ask_backend(
                    question=question,
                    history=history_payload,
                    visitor_role=st.session_state.visitor_role,
                )
                st.write_stream(stream_text(answer))
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "visitor_role": st.session_state.visitor_role,
                    }
                )
            except Exception as exc:
                err_msg = (
                    f"Could not get a live AI reply: **{exc}**\n\n"
                    "Make sure the FastAPI backend is running on port `8000` with `GROQ_API_KEY` set:\n"
                    "```bash\nuvicorn backend.main:app --reload --port 8000\n```"
                )
                st.error(err_msg)
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": err_msg,
                        "is_error": True,
                    }
                )


def main():
    init_state()
    render_sidebar()

    # Header Status Bar
    health = check_backend_health()
    header_left, header_right = st.columns([3, 1])
    with header_left:
        st.caption(f"**{CANDIDATE['name']}** • Interactive AI Resume ({st.session_state.visitor_role})")
    with header_right:
        if health["ok"] and health["groq_configured"]:
            st.success("AI Online", icon="✅")
        elif health["ok"]:
            st.warning("GROQ_API_KEY Needed", icon="🔑")
        else:
            st.error("FastAPI Offline", icon="⚠️")

    if not health["ok"]:
        st.info(
            "Start the FastAPI backend first (`uvicorn backend.main:app --reload --port 8000`) "
            "or launch everything together with `python run.py`."
        )
    elif not health["groq_configured"]:
        st.warning(
            "FastAPI is running, but `GROQ_API_KEY` is missing in `.env` or your environment variables."
        )

    # Render either Welcome View or Conversation History
    if not st.session_state.messages and not st.session_state.pending_question:
        render_welcome()
    else:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                if msg.get("visitor_role"):
                    st.caption(f"{msg['visitor_role']} view")
                if msg.get("is_error"):
                    st.error(msg["content"])
                else:
                    st.markdown(msg["content"])

        # Follow-up suggestion pills below the latest valid assistant reply
        if (
            st.session_state.messages
            and st.session_state.messages[-1]["role"] == "assistant"
            and not st.session_state.messages[-1].get("is_error")
            and not st.session_state.pending_question
        ):
            st.caption("Suggested follow-ups:")
            f_cols = st.columns(len(FOLLOW_UP_SUGGESTIONS))
            for idx, q in enumerate(FOLLOW_UP_SUGGESTIONS):
                if f_cols[idx].button(q, key=f"followup_{len(st.session_state.messages)}_{idx}", use_container_width=True):
                    queue_question(q)
                    st.rerun()

    # Handle queued question from buttons or JD modal
    if st.session_state.pending_question:
        queued = st.session_state.pending_question
        st.session_state.pending_question = None
        process_user_question(queued)
        st.rerun()

    # Pinned chat input
    prompt = st.chat_input(
        f"Ask anything about {CANDIDATE['name']} (skills, projects, education, availability)..."
    )
    if prompt:
        process_user_question(prompt.strip())
        st.rerun()


if __name__ == "__main__":
    main()
