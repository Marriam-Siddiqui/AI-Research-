# AI Research Assistant

A web-based research assistant prototype with a React chat interface and a FastAPI agent backend. The backend can use Groq for language-model responses, Tavily for web research, and optional notification integrations.

## Features

- Chat interface with conversation persistence.
- Agent workflows and web research tools.
- Optional Slack and email notification integrations.
- FastAPI endpoints and an asynchronous SQLAlchemy database layer.
- Docker Compose configuration for the backend, frontend, PostgreSQL, and Redis.

This repository is an evolving prototype. Tool integrations and workflows may require additional configuration and should be validated before production use.

## Technology

- Frontend: React, TypeScript, Vite
- Backend: Python, FastAPI, SQLAlchemy, Pydantic
- Services: Groq, Tavily, PostgreSQL, Redis
- Optional notifications: Slack and SMTP email
- Deployment: Docker Compose

## Requirements

- Docker Desktop with Docker Compose, or Python 3.10+ and Node.js
- Groq and Tavily API keys for research workflows
- Optional Slack and SMTP credentials for notifications

## Setup and run with Docker

Create the backend environment file:

```powershell
Copy-Item backend/.env.example backend/.env
```

Add your API keys to `backend/.env`. Add notification settings only if you intend to use those integrations. Do not commit this file.

Start the services from the repository root:

```powershell
docker compose up --build
```

Open the frontend at `http://localhost:5173`. The API is available at `http://localhost:8000`; its health endpoint is `/health`.

## Run without Docker

Start the backend in one terminal:

```powershell
Set-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn main:app --reload
```

Set the required API keys in `backend/.env` before using research tools. In another terminal, start the frontend:

```powershell
Set-Location frontend
npm ci
npm run dev
```

## API and checks

- `GET /health` reports service status and whether required model/search keys are configured; it does not return the key values.
- Chat and workflow endpoints are under `/api`.
- Backend test files are in `backend/tests/`; run them with `python -m pytest` after installing the backend dependencies and pytest.

## Security

The Compose file is intended for local development. Replace development database credentials and configure production secrets, network exposure, authentication, and CORS before deploying publicly. Keep all API and notification credentials in ignored environment files or a secret manager.
