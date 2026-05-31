# Requirements Refiner

Local MVP that turns messy requirements text into refined software features and user stories, rendered as an Agile backlog board (Rally-inspired layout).

**Stack:** Python, FastAPI, Google ADK, Gemini — runs locally only. No deployment or cloud infrastructure included.

## Prerequisites

- Python 3.11+
- A [Gemini API key](https://aistudio.google.com/apikey) from Google AI Studio

## Setup

```powershell
cd requirements-refiner
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example requirements_refiner_agent\.env
```

Edit `requirements_refiner_agent\.env` and set your `GOOGLE_API_KEY`.

## Run locally

```powershell
.venv\Scripts\uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000), paste requirements text, and submit.

### API

- `GET /health` — health check
- `POST /refine` — form field `requirements` → HTML backlog board
- `POST /api/refine` — form field `requirements` → JSON (`RefinedBacklog` schema)

Interactive docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## How it works

1. FastAPI receives plain-text requirements.
2. A single Google ADK agent (`requirements_refiner_agent/agent.py`) calls Gemini with a structured output schema.
3. The app renders feature columns and user story cards in HTML/CSS (no external UI libraries).

Each story card includes: Story ID, title, As a / I want / So that, status (Defined), priority, estimate, and acceptance notes.

## Planned later

- File upload support for PDF, DOCX, and TXT

## Project layout

```
app/
  main.py              # FastAPI routes
  agent_runner.py      # ADK InMemoryRunner integration
  html_renderer.py     # Backlog board HTML/CSS
  schemas.py           # Structured output models
requirements_refiner_agent/
  agent.py             # Google ADK root_agent
requirements.txt
.env.example
```
