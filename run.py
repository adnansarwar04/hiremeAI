"""Single-command Python launcher for HireMeAI (FastAPI backend + Streamlit frontend)."""

import os
from pathlib import Path
import subprocess
import sys
import time

ROOT_DIR = Path(__file__).resolve().parent


def main():
    python_exe = sys.executable

    backend_cmd = [
        python_exe,
        "-m",
        "uvicorn",
        "backend.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        "8000",
    ]
    frontend_cmd = [
        python_exe,
        "-m",
        "streamlit",
        "run",
        str(ROOT_DIR / "frontend" / "app.py"),
        "--server.port",
        "8501",
    ]

    print("Starting FastAPI backend on http://127.0.0.1:8000 ...")
    backend_proc = subprocess.Popen(backend_cmd, cwd=ROOT_DIR)

    time.sleep(1.5)
    print("Starting Streamlit website on http://localhost:8501 ...")
    env = os.environ.copy()
    env.setdefault("HIREMEAI_API_URL", "http://127.0.0.1:8000")
    frontend_proc = subprocess.Popen(frontend_cmd, cwd=ROOT_DIR, env=env)

    try:
        frontend_proc.wait()
    except KeyboardInterrupt:
        print("\nShutting down HireMeAI...")
    finally:
        for proc in (frontend_proc, backend_proc):
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()


if __name__ == "__main__":
    main()
