# BhashaSathi — upgraded starter

This version keeps the original green-and-cream dashboard direction and adds:
- Responsive, accessible service cards and chat interface
- Text chat plus browser speech recognition / speech synthesis
- English, Hindi and Bengali interface translations
- Optional state and district context
- FastAPI backend with Gemini integration
- Short conversation context and basic input limits
- Friendly errors and a health-check endpoint
- Clear privacy and verification warnings

## Project files

- `index.html` — frontend
- `main.py` — FastAPI backend and Gemini call
- `requirements.txt` — Python dependencies
- `.env.example` — environment variable template

## Run on Windows PowerShell

1. Extract the ZIP and open the extracted folder in VS Code.
2. Open the VS Code terminal.
3. Create and activate a virtual environment:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once for the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

4. Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

5. Create your private `.env` file by copying `.env.example`:

```powershell
Copy-Item .env.example .env
```

6. Open `.env` and replace `your_gemini_api_key_here` with your own Gemini API key. Never paste the key into `index.html`, GitHub, or a public chat.

7. Start the server:

```powershell
uvicorn main:app --reload
```

8. Open:

- App: http://127.0.0.1:8000
- Health check: http://127.0.0.1:8000/api/health
- API docs: http://127.0.0.1:8000/docs

## Important limitations

This is an AI-connected prototype, not yet a verified government-services platform.
- The model does not automatically search official portals or a government knowledge base.
- State and district are context only; they do not prove the exact authority or current rules.
- Do not rely on generated answers as final legal, eligibility, fee, deadline, or document advice.
- No government application is submitted or tracked.
- Conversation history is held in browser memory for the current page session; only the last question is saved locally. Avoid storing sensitive information.

## Before publishing

- Add `.env` to `.gitignore`.
- Restrict CORS to your real frontend domain.
- Add rate limiting, authentication if needed, abuse protection, and monitoring.
- Add a curated, regularly updated official-source knowledge base and retrieval (RAG). Cite source title, URL, and last-checked date in responses.
- Add tests for API errors, unsupported speech recognition, and all supported languages.
- Review privacy, consent, retention, and accessibility requirements.

## API request shape

`POST /api/chat`

```json
{
  "message": "How do I apply for an income certificate?",
  "language": "en-IN",
  "state": "Jharkhand",
  "district": "Hazaribagh",
  "history": []
}
```
