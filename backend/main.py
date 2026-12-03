from functools import lru_cache
import json
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from groq import Groq
from pydantic import BaseModel
from pypdf import PdfReader

BASE_DIR = Path(__file__).resolve().parent
RESUME_PATH = BASE_DIR / "my_resume.pdf"

load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR.parent / ".env")
my_api_key = os.getenv("GROQ_API_KEY")

client = Groq(api_key=my_api_key) if my_api_key else None
model = "openai/gpt-oss-120b"


# parsed Resume data
class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = []


class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None

    total_experience_years: float | None = None

    skills: list[str] = []
    experiences: list[Experience] = []
    education: list[str] = []
    projects: list[str] = []
    certifications: list[str] = []


resume_schema = Resume.model_json_schema()


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class chatRequest(BaseModel):
    question: str
    history: list[ChatMessage] = []
    visitor_role: str | None = None


def _get_client() -> Groq:
    if client is None:
        raise HTTPException(
            status_code=503,
            detail="GROQ_API_KEY is not configured in the backend environment.",
        )
    return client


def ask_candidate(
    question: str,
    resume: Resume,
    raw_resume_text: str,
    history: list[ChatMessage] | None = None,
    visitor_role: str | None = None,
):
    role_hint = (
        f"The visitor has identified as: {visitor_role}. Tailor the depth and framing accordingly."
        if visitor_role
        else ""
    )
    system_prompt = f"""
    You are an AI portfolio assistant representing the candidate on their personal website.
    {role_hint}

    Below is everything you know about the candidate (both structured and full resume text):

    Structured Resume:
    {resume.model_dump_json(indent=2)}

    Full Resume Text:
    {raw_resume_text}

    Rules:
    1. Answer ONLY using the information provided above.
    2. Never hallucinate or invent experience, metrics, companies, or skills not present in the resume.
    3. If information is not available, clearly say: "I don't have enough information in Adnan's resume to answer that question."
    4. Be warm, confident, concise, and professional—as if representing the candidate in an HR or technical interview.
    5. Format responses cleanly with Markdown (short paragraphs, bullet points, bold key achievements/tech) for readability.
    """
    messages = [{"role": "system", "content": system_prompt}]
    if history:
        for msg in history[-10:]:
            messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": question})

    response = _get_client().chat.completions.create(
        model=model,
        messages=messages,
    )
    return response.choices[0].message.content


def parse_resume(resume_text: str):
    system_prompt = f"""
    You are an expert resume parser.

    Extract information from the resume based on its meaning,
    not only based on exact section headings.

    Different resumes may use different headings.

    For example:
    - Experience
    - Professional Experience
    - Work History
    - Employment
    - Internships

    These may all contain relevant experience.

    Skills may also appear in the skills section, work experience,
    internships or projects.

    Return ONLY valid JSON matching this schema:

    {resume_schema}

    Important rules:

    1. Do not invent information.
    2. If a value is not available, return null.
    3. If a list has no information, return an empty list.
    4. Include internships inside experiences.
    5. Extract skills mentioned across the entire resume.
    """
    user_prompt = f"""
    Parse the following resume:

    {resume_text}
    """
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    response = _get_client().chat.completions.create(
        model=model,
        messages=messages,
        response_format={"type": "json_object"},
    )
    raw_output = response.choices[0].message.content
    data = json.loads(raw_output)
    return Resume(**data)


app = FastAPI(title="HireMeAI Backend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# pdf extraction
def read_pdf(file_path: Path):
    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Resume PDF not found at {file_path}")
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


@lru_cache(maxsize=1)
def get_cached_resume() -> tuple[str, Resume]:
    resume_text = read_pdf(RESUME_PATH)
    resume = parse_resume(resume_text)
    return resume_text, resume


@app.get("/")
def home():
    _, resume = get_cached_resume()
    return {"message": "Resume text extracted!", "candidate": resume.name}


@app.get("/health")
def health():
    return {
        "status": "ok",
        "groq_configured": client is not None,
        "resume_exists": RESUME_PATH.exists(),
    }


@app.get("/profile")
def profile():
    resume_text, resume = get_cached_resume()
    return {"resume": resume.model_dump(), "raw_text": resume_text}


@app.get("/resume-pdf")
def resume_pdf():
    if not RESUME_PATH.exists():
        raise HTTPException(status_code=404, detail="Resume PDF not found.")
    return FileResponse(
        path=RESUME_PATH,
        media_type="application/pdf",
        filename="Adnan_Sarwar_Resume.pdf",
    )


@app.post("/chat")
def chat(request: chatRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    resume_text, resume = get_cached_resume()
    answer = ask_candidate(
        question=request.question,
        resume=resume,
        raw_resume_text=resume_text,
        history=request.history,
        visitor_role=request.visitor_role,
    )
    return {"answer": answer}
