# AI Research & Automation Assistant

## Day 1 — Step 1: Backend scaffold

This is just the skeleton: a FastAPI server that starts up, loads your API
keys from `.env`, and exposes a `/health` endpoint so we can confirm
everything is wired correctly before adding any actual chat or tool logic.

### Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env and paste in your real GROQ_API_KEY and TAVILY_API_KEY

uvicorn main:app --reload
```

### Verify it's working

Open http://127.0.0.1:8000/health in your browser (or `curl` it). You
should see:

```json
{
  "status": "ok",
  "service": "ai-research-assistant-backend",
  "groq_key_loaded": true,
  "tavily_key_loaded": true
}
```

If `groq_key_loaded` or `tavily_key_loaded` show `false`, double-check
your `.env` file is in the `backend/` folder and the variable names match
`.env.example` exactly.

Once this is confirmed working, we move to Step 2: a real Groq chat call
(no tools yet).
