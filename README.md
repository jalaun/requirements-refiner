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

## Cost overview

### Building this MVP (Cursor / AI assistant)

There is **no separate charge from this project** beyond whatever you already pay for Cursor (or your chosen AI coding tool). I did not deploy anything or provision cloud resources.

### Running locally

| Item | Cost |
|------|------|
| Python, FastAPI, Google ADK | **Free** (open source) |
| Local server (`uvicorn`) | **Free** on your machine |
| Cloud Run / hosting | **Not used** — $0 |

### Gemini API (the only variable cost)

When you refine requirements, the app calls **Gemini 2.5 Flash** through Google ADK. Pricing depends on whether you use the **free tier** or **paid tier** from [Google AI Studio](https://ai.google.dev/gemini-api/docs/pricing):

| Tier | Typical limits | Input | Output |
|------|----------------|-------|--------|
| **Free** | ~1,500 requests/day, rate limits apply; data may be used to improve Google products | $0 | $0 |
| **Paid** | Higher limits; data not used for product improvement | ~$0.30 / 1M tokens | ~$2.50 / 1M tokens |

**Rough per-request estimate (paid tier):** a few pages of requirements might use ~2,000–8,000 input tokens and ~1,500–4,000 output tokens → about **$0.001–$0.02 per refinement** (well under a cent to a couple of cents). On the free tier, typical MVP usage is usually **$0** within daily limits.

No Vertex AI, Cloud Run, or other GCP billable services are required for this local setup.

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
