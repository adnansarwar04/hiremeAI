# HireMeAI — 100% Python AI Portfolio Website

An interactive Generative AI portfolio & recruiter chat website for **Adnan Sarwar**, built completely in Python using **FastAPI + Groq** (backend) and **Streamlit** (frontend).

## Project Structure

- `backend/main.py` — FastAPI server (`/health`, `/profile`, `/resume-pdf`, `/chat`) powered by Groq + PyPDF
- `backend/my_resume.pdf` — Source resume PDF
- `frontend/app.py` — Streamlit AI chat & interactive portfolio UI
- `frontend/portfolio_data.py` — Structured portfolio data & curated recruiter prompts
- `run.py` — Launches both FastAPI and Streamlit together

## Setup & Run Step by Step

### 1. Configure your Groq API Key

Create a `.env` file in the project root (or `backend/.env`):

```env
GROQ_API_KEY=your_groq_api_key_here
```

### 2. Run Everything Together (Recommended)

```powershell
.venv\Scripts\python.exe run.py
```

Or run them in two separate terminals:

```powershell
# Terminal 1: FastAPI Backend
.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000

# Terminal 2: Streamlit Website
.venv\Scripts\python.exe -m streamlit run frontend/app.py --server.port 8501
```

Then open **http://localhost:8501** in your browser.
