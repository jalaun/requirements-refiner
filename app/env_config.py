"""Environment loading and Gemini auth diagnostics."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

from dotenv import dotenv_values, load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ROOT_ENV = PROJECT_ROOT / ".env"
AGENT_ENV = PROJECT_ROOT / "requirements_refiner_agent" / ".env"
ENV_EXAMPLE = PROJECT_ROOT / ".env.example"

API_KEY_VARS = ("GOOGLE_API_KEY", "GEMINI_API_KEY")

PLACEHOLDER_VALUES = frozenset(
    {
        "",
        "your-gemini-api-key-here",
        "your-api-key-here",
        "changeme",
        "replace-me",
    }
)

_load_state: EnvLoadState | None = None


@dataclass(frozen=True)
class EnvLoadState:
    loaded_files: tuple[str, ...]
    system_had_api_key_before_load: bool
    system_api_key_var: str | None


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip().strip('"').strip("'")
    return cleaned or None


def _first_set_api_key_var(env_keys: frozenset[str]) -> str | None:
    for name in API_KEY_VARS:
        if name in env_keys and _clean(os.environ.get(name)):
            return name
    return None


def _read_key_from_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    values = dotenv_values(path)
    for name in API_KEY_VARS:
        value = _clean(values.get(name))
        if value:
            return value
    return None


def _migrate_key_from_example_if_needed() -> bool:
    """Copy a real key from .env.example when agent .env still has a placeholder."""
    current = _read_key_from_file(AGENT_ENV)
    if current and not is_placeholder_key(current):
        return False

    example_key = _read_key_from_file(ENV_EXAMPLE)
    if not example_key or is_placeholder_key(example_key):
        return False

    AGENT_ENV.parent.mkdir(parents=True, exist_ok=True)
    AGENT_ENV.write_text(f"GOOGLE_API_KEY={example_key}\n", encoding="utf-8")
    return True


def load_environment() -> EnvLoadState:
    """Load .env files using ADK-style precedence.

    Order:
    1. Snapshot OS/session variables (these win over .env files).
    2. Project root `.env` (if present).
    3. `requirements_refiner_agent/.env` (overrides root values).
    4. Restore OS/session snapshot so stale shell exports are not masked.
    """
    global _load_state
    if _load_state is not None:
        return _load_state

    _migrate_key_from_example_if_needed()

    explicit_keys = frozenset(os.environ)
    explicit_env = {key: os.environ[key] for key in explicit_keys if key in os.environ}
    system_api_key_var = _first_set_api_key_var(explicit_keys)

    loaded: list[str] = []
    if ROOT_ENV.is_file():
        load_dotenv(ROOT_ENV, override=True)
        loaded.append(str(ROOT_ENV))
    if AGENT_ENV.is_file():
        load_dotenv(AGENT_ENV, override=True)
        loaded.append(str(AGENT_ENV))

    os.environ.update(explicit_env)
    _normalize_gemini_alias()

    _load_state = EnvLoadState(
        loaded_files=tuple(loaded),
        system_had_api_key_before_load=system_api_key_var is not None,
        system_api_key_var=system_api_key_var,
    )
    return _load_state


def _normalize_gemini_alias() -> None:
    google = _clean(os.getenv("GOOGLE_API_KEY"))
    gemini = _clean(os.getenv("GEMINI_API_KEY"))
    if gemini and not google:
        os.environ["GOOGLE_API_KEY"] = gemini


def is_placeholder_key(value: str | None) -> bool:
    if not value:
        return True
    lowered = value.lower()
    if lowered in PLACEHOLDER_VALUES or lowered.startswith("your-"):
        return True
    return bool(re.fullmatch(r"x+", lowered))


def resolved_api_key() -> str | None:
    load_environment()
    for name in API_KEY_VARS:
        value = _clean(os.getenv(name))
        if value:
            return value
    return None


def active_api_key_var() -> str | None:
    load_environment()
    for name in API_KEY_VARS:
        if _clean(os.getenv(name)):
            return name
    return None


def validate_api_key_config() -> None:
    """Raise a helpful error when auth is missing or still a placeholder."""
    state = load_environment()
    key = resolved_api_key()

    if state.system_had_api_key_before_load and is_placeholder_key(key):
        raise RuntimeError(
            f"A stale {state.system_api_key_var} is set in your shell/session and "
            "is overriding your .env file. Run "
            f'Remove-Item Env:{state.system_api_key_var} (PowerShell) or open a new '
            "terminal, then restart the server."
        )

    if not key or is_placeholder_key(key):
        agent_hint = (
            f"Edit {AGENT_ENV} and set GOOGLE_API_KEY to your Gemini key from "
            "[Google AI Studio](https://aistudio.google.com/apikey)."
        )
        if _read_key_from_file(ENV_EXAMPLE) and not is_placeholder_key(
            _read_key_from_file(ENV_EXAMPLE)
        ):
            agent_hint = (
                "Your key appears to be in `.env.example`, which is not loaded. "
                f"Move it to `{AGENT_ENV}` instead (the app auto-migrated once if "
                "you restart after this update)."
            )
        raise RuntimeError(
            "GOOGLE_API_KEY is missing or still set to the placeholder value. "
            + agent_hint
        )


def get_auth_diagnostics() -> dict[str, object]:
    state = load_environment()
    key = resolved_api_key()
    key_found = key is not None and not is_placeholder_key(key)
    prefix = key[:5] if key and len(key) >= 5 else (key or "")
    length = len(key) if key else 0

    client_initialized = False
    if key_found and key is not None:
        try:
            from google.genai import Client

            Client(api_key=key)
            client_initialized = True
        except Exception:
            client_initialized = False

    return {
        "env_loaded": bool(state.loaded_files),
        "env_files": list(state.loaded_files),
        "key_found": key_found,
        "key_prefix": prefix,
        "key_length": length,
        "client_initialized": client_initialized,
        "active_env_var": active_api_key_var(),
        "system_env_override": state.system_had_api_key_before_load,
        "system_env_var": state.system_api_key_var,
        "placeholder_detected": is_placeholder_key(key),
        "expected_env_vars": {
            "GOOGLE_API_KEY": "Primary key for google-genai and ADK (Developer API)",
            "GEMINI_API_KEY": "Optional alias; ignored when GOOGLE_API_KEY is set",
            "GOOGLE_GENAI_USE_VERTEXAI": "Use 1 for Vertex AI + ADC, not Developer API key",
            "GOOGLE_APPLICATION_CREDENTIALS": "Path to service-account JSON (Vertex ADC)",
        },
    }
