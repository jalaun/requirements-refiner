"""Run the Google ADK requirements refiner agent."""

from __future__ import annotations

import uuid

from google.adk.runners import InMemoryRunner
from google.genai import types

from app.env_config import load_environment, validate_api_key_config
from app.schemas import RefinedBacklog
from requirements_refiner_agent.agent import root_agent

# Load .env before any Gemini/ADK client reads os.environ.
load_environment()


class AgentConfigurationError(RuntimeError):
    """Raised when the Gemini API is not configured."""


class AgentResponseError(RuntimeError):
    """Raised when the agent returns no usable structured output."""


def _final_response_text(event: types.Content | None) -> str | None:
    if not event or not event.parts:
        return None

    chunks: list[str] = []
    for part in event.parts:
        if part.text and not part.thought:
            chunks.append(part.text)
    combined = "".join(chunks).strip()
    return combined or None


async def refine_requirements(raw_text: str) -> RefinedBacklog:
    """Send raw requirements to the ADK agent and return structured backlog data."""
    cleaned = raw_text.strip()
    if not cleaned:
        raise ValueError("Requirements text cannot be empty.")

    try:
        validate_api_key_config()
    except RuntimeError as exc:
        raise AgentConfigurationError(str(exc)) from exc

    runner = InMemoryRunner(agent=root_agent, app_name="requirements_refiner")
    runner.auto_create_session = True

    message = types.Content(
        role="user",
        parts=[types.Part(text=cleaned)],
    )

    final_text: str | None = None
    try:
        async for event in runner.run_async(
            user_id="local_user",
            session_id=str(uuid.uuid4()),
            new_message=message,
        ):
            if event.is_final_response() and event.content:
                final_text = _final_response_text(event.content)
    except Exception as exc:
        message = str(exc)
        if "API_KEY_INVALID" in message or "API key not valid" in message:
            raise AgentConfigurationError(
                "Gemini rejected the API key at runtime. Visit GET /debug-auth "
                "to confirm which key is loaded (prefix + length only). "
                "Create a fresh key at https://aistudio.google.com/apikey and "
                f"set it in requirements_refiner_agent/.env — not .env.example."
            ) from exc
        raise

    if not final_text:
        raise AgentResponseError(
            "The agent did not return structured backlog data. Check your API key "
            "and try again with clearer requirements text."
        )

    return RefinedBacklog.model_validate_json(final_text)
