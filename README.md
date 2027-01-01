# AI Chatbot

React + FastAPI + Gemini chatbot, built in stages. Current: Stage 1 (setup) with a simple test page.

## Run the backend (Windows PowerShell)

    cd backend
    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    copy .env.example .env      # then add your API key
    python check_gemini.py
    uvicorn app.main:app --reload

Then open http://127.0.0.1:8000
