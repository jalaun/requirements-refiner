"""Requirements Refiner — local FastAPI app."""

from __future__ import annotations

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, JSONResponse

from app.agent_runner import (
    AgentConfigurationError,
    AgentResponseError,
    refine_requirements,
)
from app.env_config import get_auth_diagnostics, load_environment
from app.html_renderer import render_backlog_board, render_input_page
from app.schemas import RefinedBacklog

load_environment()

app = FastAPI(
    title="Requirements Refiner",
    description=(
        "Local MVP that refines messy requirements into Agile features and user stories "
        "using Google ADK and Gemini."
    ),
    version="0.1.0",
)


@app.get("/", response_class=HTMLResponse)
async def home() -> HTMLResponse:
    return HTMLResponse(render_input_page())


@app.get("/debug-auth")
async def debug_auth() -> dict[str, object]:
    """Temporary diagnostics: which .env loaded, key prefix/length, client init."""
    return get_auth_diagnostics()


@app.post("/refine", response_class=HTMLResponse)
async def refine_form(requirements: str = Form(...)) -> HTMLResponse:
    try:
        backlog = await refine_requirements(requirements)
        return HTMLResponse(render_backlog_board(backlog))
    except AgentConfigurationError as exc:
        return HTMLResponse(render_input_page(str(exc)), status_code=500)
    except ValueError as exc:
        return HTMLResponse(render_input_page(str(exc)), status_code=400)
    except AgentResponseError as exc:
        return HTMLResponse(render_input_page(str(exc)), status_code=502)
    except Exception as exc:  # noqa: BLE001 - surface unexpected agent/API failures
        return HTMLResponse(
            render_input_page(f"Unexpected error: {exc}"),
            status_code=500,
        )


@app.post("/api/refine", response_model=RefinedBacklog)
async def refine_api(requirements: str = Form(...)) -> RefinedBacklog | JSONResponse:
    try:
        return await refine_requirements(requirements)
    except AgentConfigurationError as exc:
        return JSONResponse(status_code=500, content={"detail": str(exc)})
    except ValueError as exc:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
    except AgentResponseError as exc:
        return JSONResponse(status_code=502, content={"detail": str(exc)})


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
